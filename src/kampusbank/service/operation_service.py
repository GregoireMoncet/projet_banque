from collections.abc import Callable
from datetime import datetime
from decimal import Decimal

from kampusbank.domaine import iban as ibans
from kampusbank.domaine import validation
from kampusbank.domaine.compte_bancaire import CompteBancaire
from kampusbank.domaine.enums import TypeTransaction
from kampusbank.domaine.exceptions import (
    CompteBloqueError,
    CompteIntrouvableError,
    MontantMinimumError,
    PlafondDepasseError,
    SoldeInsuffisantError,
    VirementInvalideError,
)
from kampusbank.domaine.transaction import Transaction
from kampusbank.persistance.depot import Depot
from kampusbank.service.acces import compte_du_client
from kampusbank.service.session import Session


class OperationService:
    """Dépôts, retraits et virements du client connecté (RG7 à RG12)."""

    def __init__(
        self,
        depot: Depot,
        session: Session,
        montant_minimum: Decimal,
        plafond_retrait: Decimal,
        horloge: Callable[[], datetime] = datetime.now,
    ) -> None:
        self._depot = depot
        self._session = session
        self._montant_minimum = montant_minimum
        self._plafond_retrait = plafond_retrait
        self._horloge = horloge

    def deposer(self, compte_id: int, montant: Decimal, libelle: str = "") -> Transaction:
        """Dépôt sur un compte actif, d'au moins 1,00 € (RG8)."""
        client = self._session.exiger_connexion()
        self._verifier_minimum(montant)
        compte = compte_du_client(self._depot, client, compte_id)

        compte.crediter(montant)  # RG7 : refusé si le compte est bloqué
        transaction = Transaction(
            type=TypeTransaction.DEPOT,
            montant=montant,
            date=self._horloge(),
            compte_destinataire_id=compte.id,
            libelle=libelle.strip(),
        )
        return self._depot.enregistrer_operation([compte], [transaction])[0]  # RG12

    def retirer(self, compte_id: int, montant: Decimal, libelle: str = "") -> Transaction:
        """Retrait entre 1,00 € et 1 000,00 €, sans rendre le solde négatif (RG9)."""
        client = self._session.exiger_connexion()
        self._verifier_minimum(montant)
        if montant > self._plafond_retrait:
            raise PlafondDepasseError(
                f"Le retrait est limité à {self._plafond_retrait} € par opération"
            )
        compte = compte_du_client(self._depot, client, compte_id)

        compte.debiter(montant)  # RG7 et solde jamais négatif
        transaction = Transaction(
            type=TypeTransaction.RETRAIT,
            montant=montant,
            date=self._horloge(),
            compte_source_id=compte.id,
            libelle=libelle.strip(),
        )
        return self._depot.enregistrer_operation([compte], [transaction])[0]  # RG12

    def virer(
        self, compte_source_id: int, iban_destinataire: str, montant: Decimal, libelle: str = ""
    ) -> list[Transaction]:
        """Virement vers n'importe quel compte, désigné par son IBAN (RG10, RG11).

        Renvoie les deux transactions créées : VIREMENT_EMIS puis VIREMENT_RECU.
        """
        client = self._session.exiger_connexion()
        self._verifier_minimum(montant)
        source = compte_du_client(self._depot, client, compte_source_id)

        iban = ibans.normaliser_iban(iban_destinataire)
        ibans.valider_iban(iban)
        destinataire = self._depot.trouver_compte_par_iban(iban)
        if destinataire is None:
            raise CompteIntrouvableError(f"Aucun compte ne correspond à l'IBAN {iban}")
        if destinataire.id == source.id:
            raise VirementInvalideError("Impossible de faire un virement vers le même compte")

        return self._executer_virement(source, destinataire, montant, libelle.strip())

    def virer_entre_mes_comptes(
        self, compte_source_id: int, compte_destinataire_id: int, montant: Decimal,
        libelle: str = "",
    ) -> list[Transaction]:
        """Virement entre deux comptes du client connecté."""
        client = self._session.exiger_connexion()
        destinataire = compte_du_client(self._depot, client, compte_destinataire_id)
        return self.virer(compte_source_id, destinataire.iban, montant, libelle)

    def _executer_virement(
        self, source: CompteBancaire, destinataire: CompteBancaire, montant: Decimal,
        libelle: str,
    ) -> list[Transaction]:
        """RG11 : le débit et le crédit réussissent ensemble ou échouent ensemble.

        1. On vérifie tout avant de toucher aux soldes (messages d'erreur clairs).
        2. On modifie les deux comptes : ce sont des copies, rien n'est encore enregistré.
        3. Un seul appel au dépôt enregistre les deux comptes et les deux transactions.
        Si une étape échoue, l'exception part avant l'étape 3 : rien n'est enregistré.
        """
        if not source.est_actif:
            raise CompteBloqueError(f"Le compte émetteur {source.iban} est bloqué")
        if not destinataire.est_actif:
            raise CompteBloqueError(f"Le compte destinataire {destinataire.iban} est bloqué")
        if montant > source.solde:
            raise SoldeInsuffisantError(
                f"Solde insuffisant : {source.solde} € disponibles, {montant} € demandés"
            )

        source.debiter(montant)
        destinataire.crediter(montant)

        maintenant = self._horloge()
        emis = Transaction(
            type=TypeTransaction.VIREMENT_EMIS,
            montant=montant,
            date=maintenant,
            compte_source_id=source.id,
            compte_destinataire_id=destinataire.id,
            libelle=libelle,
        )
        recu = Transaction(
            type=TypeTransaction.VIREMENT_RECU,
            montant=montant,
            date=maintenant,
            compte_source_id=source.id,
            compte_destinataire_id=destinataire.id,
            libelle=libelle,
        )
        return self._depot.enregistrer_operation([source, destinataire], [emis, recu])

    def _verifier_minimum(self, montant: Decimal) -> None:
        validation.valider_montant(montant)  # RG17
        if montant < self._montant_minimum:
            raise MontantMinimumError(
                f"Le montant minimum est de {self._montant_minimum} €"
            )
