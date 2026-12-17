"""Tests du contrôleur d'administration, avec un faux service et un faux navigateur."""

from dataclasses import dataclass, replace
from datetime import date, datetime
from decimal import Decimal

import pytest

from kampusbank.domaine.compte_bancaire import CompteBancaire
from kampusbank.domaine.enums import TypeTransaction
from kampusbank.domaine.exceptions import (
    AccesRefuseError,
    CompteIntrouvableError,
    KampusBankError,
)
from kampusbank.domaine.fabrique_comptes import creer_compte
from kampusbank.domaine.transaction import Transaction
from kampusbank.domaine.user import User
from kampusbank.ihm.controleurs.controleur_admin import ControleurAdmin
from kampusbank.ihm.controleurs.controleur_auth import ControleurAuth
from kampusbank.service.auth_service import AuthService
from tests.conftest import MOT_DE_PASSE, FauxNavigateur

INSTANT = datetime(2026, 1, 1, 12, 0)


@dataclass(frozen=True)
class FaussesStatistiques:
    nb_clients: int
    nb_comptes: int
    total_depots: Decimal


class FauxServiceAdmin:
    """Service minimal : deux clients, deux comptes, et la trace des appels reçus."""

    def __init__(self) -> None:
        self.refuser = False  # True : se comporte comme si l'utilisateur n'était pas admin
        self.recherches: list[tuple[str, str, str]] = []
        self.clients = {
            2: User("Dupont", "Alice", "alice@exemple.fr", "0612345678", "1 rue de Paris",
                    date(2000, 5, 17), "hash", id=2),
            3: User("Martin", "Bob", "bob@exemple.fr", "0698765432", "2 rue de Lyon",
                    date(1999, 1, 1), "hash", id=3),
        }
        self.comptes = {
            10: creer_compte("COURANT", proprietaire_id=2, id=10, solde=Decimal("500.00"),
                             iban="FR76-KPBK-0000-0000-0000-0000-001", date_creation=INSTANT),
            11: creer_compte("PEL", proprietaire_id=3, id=11,
                             iban="FR76-KPBK-0000-0000-0000-0000-002", date_creation=INSTANT),
        }
        self.transactions = [
            Transaction(type=TypeTransaction.DEPOT, montant=Decimal("500.00"), date=INSTANT,
                        compte_destinataire_id=10, libelle="Salaire", id=1),
        ]

    def _acces(self) -> None:
        if self.refuser:
            raise AccesRefuseError()

    def _compte(self, compte_id: int) -> CompteBancaire:
        self._acces()
        if compte_id not in self.comptes:
            raise CompteIntrouvableError()
        return self.comptes[compte_id]

    def _client(self, client_id: int) -> User:
        self._acces()
        if client_id not in self.clients:
            raise KampusBankError("Client introuvable")
        return self.clients[client_id]

    def lister_clients(self) -> list[User]:
        self._acces()
        return list(self.clients.values())

    def detail_client(self, client_id: int) -> tuple[User, list[CompteBancaire]]:
        return self._client(client_id), self.comptes_du_client(client_id)

    def modifier_client(self, client_id: int, nom: str, prenom: str, email: str,
                        telephone: str, adresse: str, date_naissance: date) -> User:
        modifie = replace(self._client(client_id), nom=nom, prenom=prenom, email=email,
                          telephone=telephone, adresse=adresse, date_naissance=date_naissance)
        self.clients[client_id] = modifie
        return modifie

    def supprimer_client(self, client_id: int) -> None:
        self._client(client_id)
        del self.clients[client_id]

    def rechercher_clients(self, nom: str = "", email: str = "",
                           numero_compte: str = "") -> list[User]:
        self._acces()
        self.recherches.append((nom, email, numero_compte))
        return [c for c in self.clients.values() if nom.lower() in c.nom.lower()]

    def lister_comptes(self) -> list[CompteBancaire]:
        self._acces()
        return list(self.comptes.values())

    def comptes_du_client(self, client_id: int) -> list[CompteBancaire]:
        self._acces()
        return [c for c in self.comptes.values() if c.proprietaire_id == client_id]

    def bloquer_compte(self, compte_id: int) -> None:
        self._compte(compte_id).bloquer()

    def debloquer_compte(self, compte_id: int) -> None:
        self._compte(compte_id).debloquer()

    def historique_compte(self, compte_id: int) -> list[Transaction]:
        self._compte(compte_id)
        return [t for t in self.transactions if t.compte_id == compte_id]

    def annuler_derniere_operation(self, compte_id: int) -> list[Transaction]:
        derniere = self.historique_compte(compte_id)[-1]
        self._compte(compte_id).debiter(derniere.montant)
        annulation = Transaction(type=TypeTransaction.ANNULATION, montant=derniere.montant,
                                 date=INSTANT, compte_source_id=compte_id,
                                 transaction_annulee_id=derniere.id, id=2)
        self.transactions.append(annulation)
        return [annulation]

    def statistiques(self) -> FaussesStatistiques:
        self._acces()
        return FaussesStatistiques(len(self.clients), len(self.comptes), Decimal("1500.00"))


@pytest.fixture
def service() -> FauxServiceAdmin:
    return FauxServiceAdmin()


@pytest.fixture
def ctrl(service: FauxServiceAdmin, nav: FauxNavigateur) -> ControleurAdmin:
    return ControleurAdmin(service, nav)


# ---------- Clients ----------


def test_sans_critere_tous_les_clients(ctrl: ControleurAdmin, service: FauxServiceAdmin) -> None:
    assert [c.nom for c in ctrl.rechercher_clients()] == ["Dupont", "Martin"]
    assert [c.nom for c in ctrl.rechercher_clients("  ")] == ["Dupont", "Martin"]
    assert service.recherches == []


def test_recherche_transmet_les_criteres_combines(ctrl: ControleurAdmin,
                                                  service: FauxServiceAdmin) -> None:
    (ligne,) = ctrl.rechercher_clients(" mart ", "bob", "002")
    assert (ligne.id, ligne.prenom) == (3, "Bob")
    assert service.recherches == [("mart", "bob", "002")]


def test_recherche_refusee_affiche_le_message(ctrl: ControleurAdmin, service: FauxServiceAdmin,
                                              nav: FauxNavigateur) -> None:
    service.refuser = True
    assert ctrl.rechercher_clients() == []
    assert nav.erreurs == ["Accès refusé"]


def test_fiche_client(ctrl: ControleurAdmin, nav: FauxNavigateur) -> None:
    fiche = ctrl.fiche_client(2)
    assert fiche is not None
    assert (fiche.nom, fiche.date_naissance) == ("Dupont", "17/05/2000")
    assert ctrl.fiche_client(99) is None
    assert nav.erreurs == ["Client introuvable"]


def modifier(ctrl: ControleurAdmin, client_id: int | None, naissance: str = "17/05/2000") -> bool:
    return ctrl.modifier_client(client_id, "Durand", "Alice", "alice@exemple.fr",
                                " 0612345678 ", "1 rue de Paris", naissance)


def test_modifier_client(ctrl: ControleurAdmin, service: FauxServiceAdmin,
                         nav: FauxNavigateur) -> None:
    assert modifier(ctrl, 2)
    assert service.clients[2].nom == "Durand"
    assert service.clients[2].telephone == "0612345678"
    assert nav.infos == ["Client mis à jour"]


def test_modifier_client_saisie_refusee(ctrl: ControleurAdmin, service: FauxServiceAdmin,
                                        nav: FauxNavigateur) -> None:
    assert not modifier(ctrl, 2, naissance="2000-05-17")
    assert not modifier(ctrl, None)
    assert "JJ/MM/AAAA" in nav.erreurs[0]
    assert nav.erreurs[1] == "Sélectionnez d'abord un client"
    assert service.clients[2].nom == "Dupont"


def test_supprimer_client_apres_confirmation(ctrl: ControleurAdmin, service: FauxServiceAdmin,
                                             nav: FauxNavigateur) -> None:
    nav.reponse = False
    assert not ctrl.supprimer_client(3)
    assert 3 in service.clients
    nav.reponse = True
    assert ctrl.supprimer_client(3)
    assert 3 not in service.clients
    assert "Bob Martin" in nav.questions[0]


def test_supprimer_client_sans_selection_ou_inconnu(ctrl: ControleurAdmin,
                                                    nav: FauxNavigateur) -> None:
    assert not ctrl.supprimer_client(None)
    assert not ctrl.supprimer_client(99)
    assert nav.erreurs == ["Sélectionnez d'abord un client", "Client introuvable"]
    assert nav.questions == []


# ---------- Comptes ----------


def test_lister_comptes_avec_titulaire(ctrl: ControleurAdmin) -> None:
    lignes = ctrl.lister_comptes()
    assert [(c.id, c.titulaire, c.solde) for c in lignes] == [
        (10, "Alice Dupont", "500,00 €"), (11, "Bob Martin", "0,00 €"),
    ]


def test_lister_comptes_d_un_client(ctrl: ControleurAdmin, service: FauxServiceAdmin) -> None:
    assert [c.id for c in ctrl.lister_comptes(3)] == [11]
    del service.clients[3]  # titulaire absent de la liste des clients (ex. administrateur)
    assert ctrl.lister_comptes(3)[0].titulaire == "Utilisateur 3"


def test_lister_comptes_refuse(ctrl: ControleurAdmin, service: FauxServiceAdmin,
                               nav: FauxNavigateur) -> None:
    service.refuser = True
    assert ctrl.lister_comptes() == []
    assert nav.erreurs == ["Accès refusé"]


def test_bloquer_puis_debloquer(ctrl: ControleurAdmin, nav: FauxNavigateur) -> None:
    assert ctrl.bloquer_compte(10)
    assert ctrl.lister_comptes()[0].statut == "Bloqué"
    assert ctrl.debloquer_compte(10)
    assert ctrl.lister_comptes()[0].statut == "Actif"
    assert nav.infos == ["Compte bloqué", "Compte débloqué"]


def test_bloquer_sans_selection_ou_inconnu(ctrl: ControleurAdmin, nav: FauxNavigateur) -> None:
    assert not ctrl.bloquer_compte(None)
    assert not ctrl.debloquer_compte(99)
    assert nav.erreurs == ["Sélectionnez d'abord un compte", "Compte introuvable"]


def test_historique_compte(ctrl: ControleurAdmin, nav: FauxNavigateur) -> None:
    (ligne,) = ctrl.historique_compte(10)
    assert (ligne.type, ligne.montant, ligne.libelle) == ("Dépôt", "+500,00 €", "Salaire")
    assert ctrl.historique_compte(11) == []
    assert nav.erreurs == []
    assert ctrl.historique_compte(99) == []
    assert nav.erreurs == ["Compte introuvable"]


def test_annuler_derniere_operation(ctrl: ControleurAdmin, nav: FauxNavigateur) -> None:
    nav.reponse = False
    assert not ctrl.annuler_derniere_operation(10)
    assert len(ctrl.historique_compte(10)) == 1
    nav.reponse = True
    assert ctrl.annuler_derniere_operation(10)
    assert ctrl.lister_comptes()[0].solde == "0,00 €"
    assert ctrl.historique_compte(10)[0].type == "Annulation"
    assert nav.infos == ["Dernière opération annulée"]


def test_annuler_sans_selection_ou_refuse(ctrl: ControleurAdmin, nav: FauxNavigateur) -> None:
    assert not ctrl.annuler_derniere_operation(None)
    assert not ctrl.annuler_derniere_operation(99)
    assert nav.erreurs == ["Sélectionnez d'abord un compte", "Compte introuvable"]


# ---------- Statistiques ----------


def test_statistiques(ctrl: ControleurAdmin, service: FauxServiceAdmin,
                      nav: FauxNavigateur) -> None:
    fiche = ctrl.statistiques()
    assert fiche is not None
    assert (fiche.nb_clients, fiche.nb_comptes, fiche.total_depots) == ("2", "2", "1 500,00 €")
    service.refuser = True
    assert ctrl.statistiques() is None
    assert nav.erreurs == ["Accès refusé"]


# ---------- Redirection après connexion ----------


class FauxNavigateurAdmin(FauxNavigateur):
    """Faux navigateur qui connaît l'espace administrateur."""

    def afficher_espace_admin(self) -> None:
        self.ecran = "espace_admin"


def test_connexion_redirige_selon_le_role(auth: AuthService, client: User) -> None:
    auth.creer_admin_si_absent("Admin", "Kampus", "admin@exemple.fr", "0100000000",
                               "1 place de la Banque", date(1990, 1, 1), MOT_DE_PASSE)
    nav = FauxNavigateurAdmin()
    controleur = ControleurAuth(auth, nav)
    controleur.connecter("admin@exemple.fr", MOT_DE_PASSE)
    assert nav.ecran == "espace_admin"
    controleur.deconnecter()
    controleur.connecter(client.email, MOT_DE_PASSE)
    assert nav.ecran == "espace_client"
