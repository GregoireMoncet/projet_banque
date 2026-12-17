from collections.abc import Callable
from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal

from kampusbank.domaine.compte_bancaire import ZERO, CompteBancaire
from kampusbank.domaine.enums import TypeTransaction
from kampusbank.domaine.exceptions import (
    AnnulationImpossibleError,
    AucuneOperationError,
    ClientIntrouvableError,
    CompteIntrouvableError,
    SoldeNonNulError,
)
from kampusbank.domaine.transaction import Transaction
from kampusbank.domaine.user import User
from kampusbank.persistance.depot import Depot
from kampusbank.service.profil import enregistrer_profil
from kampusbank.service.session import Session


@dataclass(frozen=True)
class Statistiques:
    """Chiffres clés de la banque."""

    nb_clients: int  # sans les administrateurs
    nb_comptes: int
    total_depots: Decimal  # somme des transactions DEPOT, sans les dépôts annulés


class AdminService:
    """Espace administrateur : clients, comptes, annulation (RG13) et statistiques.

    Chaque méthode publique exige un administrateur connecté (RG2).
    """

    def __init__(
        self,
        depot: Depot,
        session: Session,
        horloge: Callable[[], datetime] = datetime.now,
    ) -> None:
        self._depot = depot
        self._session = session
        self._horloge = horloge

    # ----- Clients -----

    def lister_clients(self) -> list[User]:
        """Tous les clients (les administrateurs n'en font pas partie)."""
        self._session.exiger_admin()
        return self._clients()

    def detail_client(self, client_id: int) -> tuple[User, list[CompteBancaire]]:
        """Un client et ses comptes."""
        self._session.exiger_admin()
        return self._client(client_id), self._depot.comptes_du_client(client_id)

    def modifier_client(
        self,
        client_id: int,
        nom: str,
        prenom: str,
        email: str,
        telephone: str,
        adresse: str,
        date_naissance: date,
    ) -> User:
        """Modifie un client, avec les mêmes règles que pour son propre profil (EC5)."""
        self._session.exiger_admin()
        return enregistrer_profil(
            self._depot, self._client(client_id), nom, prenom, email, telephone, adresse,
            date_naissance, aujourd_hui=self._horloge().date(),
        )

    def supprimer_client(self, client_id: int) -> None:
        """Supprime un client et ses comptes, si tous leurs soldes valent 0,00 € (RG6).

        La confirmation est demandée par l'interface, avant l'appel.
        """
        self._session.exiger_admin()
        client = self._client(client_id)
        non_vides = [c for c in self._depot.comptes_du_client(client.id) if c.solde != ZERO]
        if non_vides:
            raise SoldeNonNulError(
                f"Impossible de supprimer {client.prenom} {client.nom} : "
                f"{len(non_vides)} compte(s) ont un solde non nul"
            )
        self._depot.supprimer_user(client.id)

    def rechercher_clients(
        self, nom: str = "", email: str = "", numero_compte: str = ""
    ) -> list[User]:
        """Clients qui vérifient tous les critères remplis (un critère vide est ignoré).

        Recherche partielle, sans tenir compte des majuscules. `nom` porte aussi sur le
        prénom ; `numero_compte` est tout ou partie d'un IBAN, avec ou sans tirets.
        """
        self._session.exiger_admin()
        nom, email = nom.strip().casefold(), email.strip().casefold()
        numero = _compacter(numero_compte)
        return [
            c
            for c in self._clients()
            if (nom in f"{c.prenom} {c.nom}".casefold() or nom in f"{c.nom} {c.prenom}".casefold())
            and email in c.email.casefold()
            and (
                not numero
                or any(numero in _compacter(compte.iban)
                       for compte in self._depot.comptes_du_client(c.id))
            )
        ]

    # ----- Comptes -----

    def lister_comptes(self) -> list[CompteBancaire]:
        """Tous les comptes de la banque."""
        self._session.exiger_admin()
        return self._depot.lister_comptes()

    def comptes_du_client(self, client_id: int) -> list[CompteBancaire]:
        """Les comptes d'un client donné."""
        return self.detail_client(client_id)[1]

    def bloquer_compte(self, compte_id: int) -> None:
        """Bloque un compte : plus aucune transaction possible (RG7)."""
        self._session.exiger_admin()
        compte = self._compte(compte_id)
        compte.bloquer()
        self._depot.mettre_a_jour_compte(compte)

    def debloquer_compte(self, compte_id: int) -> None:
        """Rend un compte de nouveau actif."""
        self._session.exiger_admin()
        compte = self._compte(compte_id)
        compte.debloquer()
        self._depot.mettre_a_jour_compte(compte)

    def historique_compte(self, compte_id: int) -> list[Transaction]:
        """Transactions d'un compte, de la plus récente à la plus ancienne."""
        self._session.exiger_admin()
        compte = self._compte(compte_id)
        return sorted(
            self._depot.transactions_du_compte(compte.id),
            key=lambda t: (t.date, t.id),
            reverse=True,
        )

    # ----- Annulation (RG13) -----

    def annuler_derniere_operation(self, compte_id: int) -> list[Transaction]:
        """Annule la dernière opération d'un compte et restaure les soldes (RG13).

        Un virement est annulé sur ses deux comptes à la fois. Renvoie les transactions
        ANNULATION créées : une pour un dépôt ou un retrait, deux pour un virement.

        Refusé si la dernière opération est déjà une annulation, si un des comptes est
        bloqué (RG7) ou si un solde devenait négatif : rien n'est alors modifié.
        """
        self._session.exiger_admin()
        compte = self._compte(compte_id)
        operations = self._depot.transactions_du_compte(compte.id)
        if not operations:
            raise AucuneOperationError()
        derniere = max(operations, key=lambda t: t.id)
        if derniere.type is TypeTransaction.ANNULATION:
            raise AnnulationImpossibleError(
                "La dernière opération de ce compte est déjà une annulation"
            )

        a_annuler = [(compte, derniere)]
        if derniere.type in (TypeTransaction.VIREMENT_EMIS, TypeTransaction.VIREMENT_RECU):
            a_annuler.append(self._autre_cote_du_virement(derniere))

        # Les comptes sont des copies : en cas d'erreur ici, rien n'est enregistré
        maintenant = self._horloge()
        annulations: list[Transaction] = []
        for concerne, transaction in a_annuler:
            if transaction.est_credit:
                concerne.debiter(transaction.montant)
            else:
                concerne.crediter(transaction.montant)
            annulations.append(Transaction(
                type=TypeTransaction.ANNULATION,
                montant=transaction.montant,
                date=maintenant,
                compte_source_id=concerne.id if transaction.est_credit else None,
                compte_destinataire_id=None if transaction.est_credit else concerne.id,
                libelle=f"Annulation de l'opération n° {transaction.id}",
                transaction_annulee_id=transaction.id,
            ))
        return self._depot.enregistrer_operation([c for c, _t in a_annuler], annulations)

    def _autre_cote_du_virement(
        self, transaction: Transaction
    ) -> tuple[CompteBancaire, Transaction]:
        """Compte et transaction de l'autre côté d'un virement."""
        autre_id = (
            transaction.compte_source_id
            if transaction.est_credit
            else transaction.compte_destinataire_id
        )
        autre = self._depot.trouver_compte(autre_id) if autre_id is not None else None
        if autre is None:
            raise AnnulationImpossibleError("L'autre compte du virement a été supprimé")
        identiques = [
            t
            for t in self._depot.transactions_du_compte(autre.id)
            if t.type in (TypeTransaction.VIREMENT_EMIS, TypeTransaction.VIREMENT_RECU)
            and (t.compte_source_id, t.compte_destinataire_id, t.montant, t.date)
            == (transaction.compte_source_id, transaction.compte_destinataire_id,
                transaction.montant, transaction.date)
        ]
        # Un virement enregistre la ligne « émis » puis la ligne « reçu » : la ligne associée
        # est donc la première après un « émis », ou la dernière avant un « reçu »
        if transaction.est_credit:
            jumelle = max((t for t in identiques if t.id < transaction.id),
                          key=lambda t: t.id, default=None)
        else:
            jumelle = min((t for t in identiques if t.id > transaction.id),
                          key=lambda t: t.id, default=None)
        if jumelle is None:
            raise AnnulationImpossibleError("L'autre partie du virement est introuvable")
        return autre, jumelle

    # ----- Statistiques -----

    def statistiques(self) -> Statistiques:
        """Nombre de clients, nombre de comptes et somme totale des dépôts."""
        self._session.exiger_admin()
        transactions = self._depot.lister_transactions()
        annulees = {t.transaction_annulee_id for t in transactions}
        return Statistiques(
            nb_clients=len(self._clients()),
            nb_comptes=len(self._depot.lister_comptes()),
            total_depots=sum(
                (t.montant for t in transactions
                 if t.type is TypeTransaction.DEPOT and t.id not in annulees),
                ZERO,
            ),
        )

    # ----- Interne -----

    def _clients(self) -> list[User]:
        return [u for u in self._depot.lister_users() if not u.admin]

    def _client(self, client_id: int) -> User:
        client = self._depot.trouver_user(client_id)
        if client is None or client.admin:
            raise ClientIntrouvableError(f"Client {client_id} introuvable")
        return client

    def _compte(self, compte_id: int) -> CompteBancaire:
        compte = self._depot.trouver_compte(compte_id)
        if compte is None:
            raise CompteIntrouvableError(f"Compte {compte_id} introuvable")
        return compte


def _compacter(iban: str) -> str:
    """Retire tirets et espaces pour comparer des numéros de compte."""
    return iban.replace("-", "").replace(" ", "").casefold()
