"""Tests des contrôleurs de l'espace client, sans fenêtre (EC8)."""

from decimal import Decimal

import pytest

from kampusbank.domaine.compte_bancaire import CompteBancaire
from kampusbank.domaine.user import User
from kampusbank.ihm.controleurs.controleur_client import ControleurClient
from kampusbank.ihm.controleurs.controleur_compte import ControleurCompte
from kampusbank.ihm.controleurs.controleur_historique import ControleurHistorique
from kampusbank.ihm.controleurs.controleur_operation import ControleurOperation
from kampusbank.ihm.controleurs.presentation import formater_montant
from kampusbank.persistance.depot_memoire import DepotMemoire
from kampusbank.service.client_service import ClientService
from kampusbank.service.compte_service import CompteService
from kampusbank.service.historique_service import HistoriqueService
from kampusbank.service.operation_service import OperationService
from tests.conftest import FauxNavigateur


@pytest.fixture
def ctrl_comptes(comptes: CompteService, nav: FauxNavigateur) -> ControleurCompte:
    return ControleurCompte(comptes, nav)


@pytest.fixture
def ctrl_operations(operations: OperationService, nav: FauxNavigateur) -> ControleurOperation:
    return ControleurOperation(operations, nav)


@pytest.fixture
def ctrl_historique(historique: HistoriqueService, comptes: CompteService,
                    nav: FauxNavigateur) -> ControleurHistorique:
    return ControleurHistorique(historique, comptes, nav)


@pytest.fixture
def ctrl_client(clients: ClientService, nav: FauxNavigateur) -> ControleurClient:
    return ControleurClient(clients, nav)


def solde(depot: DepotMemoire, compte: CompteBancaire) -> Decimal:
    relu = depot.trouver_compte(compte.id)
    assert relu is not None
    return relu.solde


# ---------- Mise en forme ----------


@pytest.mark.parametrize(
    ("montant", "signe", "attendu"),
    [
        ("0", False, "0,00 €"),
        ("1234.5", False, "1 234,50 €"),
        ("1234567.89", False, "1 234 567,89 €"),
        ("12.5", True, "+12,50 €"),
        ("-12.5", True, "-12,50 €"),
    ],
)
def test_formater_montant(montant: str, signe: bool, attendu: str) -> None:
    assert formater_montant(Decimal(montant), signe) == attendu


# ---------- Comptes ----------


def test_lister_comptes(ctrl_comptes: ControleurCompte, courant: CompteBancaire) -> None:
    (ligne,) = ctrl_comptes.lister()
    assert ligne.id == courant.id
    assert ligne.type == "Compte courant"
    assert ligne.solde == "500,00 €"
    assert ligne.statut == "Actif"
    assert ligne.date_creation == "01/01/2026 12:00"


def test_solde_total(ctrl_comptes: ControleurCompte, courant: CompteBancaire,
                     livret: CompteBancaire, operations: OperationService) -> None:
    operations.deposer(livret.id, Decimal("20.50"), "")
    assert ctrl_comptes.solde_total() == "520,50 €"


def test_ouvrir_compte(ctrl_comptes: ControleurCompte, nav: FauxNavigateur,
                       client_connecte: User) -> None:
    assert ctrl_comptes.ouvrir("PEL")
    assert [c.type for c in ctrl_comptes.lister()] == ["Plan Épargne Logement"]
    assert nav.infos[0].startswith("Plan Épargne Logement ouvert : FR76-KPBK-")


def test_supprimer_demande_confirmation(ctrl_comptes: ControleurCompte, nav: FauxNavigateur,
                                        livret: CompteBancaire) -> None:
    nav.reponse = False
    assert not ctrl_comptes.supprimer(livret.id)
    assert nav.questions == [f"Supprimer définitivement le compte {livret.iban} ?"]
    assert len(ctrl_comptes.lister()) == 1

    nav.reponse = True
    assert ctrl_comptes.supprimer(livret.id)
    assert ctrl_comptes.lister() == []


def test_supprimer_compte_non_vide_affiche_l_erreur(ctrl_comptes: ControleurCompte,
                                                    nav: FauxNavigateur,
                                                    courant: CompteBancaire) -> None:
    assert not ctrl_comptes.supprimer(courant.id)
    assert "0,00 €" in nav.erreurs[0]


def test_supprimer_sans_selection(ctrl_comptes: ControleurCompte, nav: FauxNavigateur) -> None:
    assert not ctrl_comptes.supprimer(None)
    assert nav.erreurs == ["Sélectionnez d'abord un compte"]


# ---------- Opérations ----------


def test_depot_avec_saisie_a_la_francaise(ctrl_operations: ControleurOperation,
                                          depot: DepotMemoire, nav: FauxNavigateur,
                                          courant: CompteBancaire) -> None:
    assert ctrl_operations.deposer(courant.id, "1 000,50", "Prime")
    assert solde(depot, courant) == Decimal("1500.50")
    assert nav.infos == ["Dépôt de 1 000,50 € effectué"]


@pytest.mark.parametrize("saisie", ["", "abc", "10,555", "0,50"])
def test_depot_saisie_refusee(ctrl_operations: ControleurOperation, depot: DepotMemoire,
                              nav: FauxNavigateur, courant: CompteBancaire,
                              saisie: str) -> None:
    assert not ctrl_operations.deposer(courant.id, saisie, "")
    assert len(nav.erreurs) == 1
    assert solde(depot, courant) == Decimal("500.00")


def test_retrait(ctrl_operations: ControleurOperation, depot: DepotMemoire,
                 courant: CompteBancaire) -> None:
    assert ctrl_operations.retirer(courant.id, "20", "")
    assert solde(depot, courant) == Decimal("480.00")


def test_retrait_trop_eleve(ctrl_operations: ControleurOperation, nav: FauxNavigateur,
                            courant: CompteBancaire) -> None:
    assert not ctrl_operations.retirer(courant.id, "1500", "")
    assert "1000.00" in nav.erreurs[0]


def test_virement(ctrl_operations: ControleurOperation, depot: DepotMemoire,
                  courant: CompteBancaire, compte_de_bob: CompteBancaire) -> None:
    assert ctrl_operations.virer(courant.id, compte_de_bob.iban, "99,99", "Cadeau")
    assert solde(depot, compte_de_bob) == Decimal("99.99")


def test_operation_sans_compte_choisi(ctrl_operations: ControleurOperation,
                                      nav: FauxNavigateur) -> None:
    assert not ctrl_operations.deposer(None, "10", "")
    assert not ctrl_operations.virer(None, "FR76", "10", "")
    assert len(nav.erreurs) == 2


def test_virement_sans_iban(ctrl_operations: ControleurOperation, nav: FauxNavigateur,
                            courant: CompteBancaire) -> None:
    assert not ctrl_operations.virer(courant.id, "  ", "10", "")
    assert nav.erreurs == ["Indiquez l'IBAN du destinataire"]


# ---------- Historique ----------


def test_historique(ctrl_historique: ControleurHistorique, ctrl_operations: ControleurOperation,
                    courant: CompteBancaire) -> None:
    ctrl_operations.retirer(courant.id, "30", "Courses")
    lignes = ctrl_historique.rechercher(None, None, "", "")
    assert [(t.type, t.montant, t.libelle) for t in lignes] == [
        ("Retrait", "-30,00 €", "Courses"),
        ("Dépôt", "+500,00 €", "Approvisionnement"),
    ]
    assert lignes[0].compte == courant.iban


def test_historique_filtre_type_et_dates(ctrl_historique: ControleurHistorique,
                                         ctrl_operations: ControleurOperation,
                                         courant: CompteBancaire) -> None:
    ctrl_operations.retirer(courant.id, "30", "")
    assert len(ctrl_historique.rechercher(courant.id, "RETRAIT", "01/01/2026",
                                          "01/01/2026")) == 1
    assert ctrl_historique.rechercher(None, None, "02/01/2026", "") == []


def test_historique_date_mal_saisie(ctrl_historique: ControleurHistorique,
                                    nav: FauxNavigateur, courant: CompteBancaire) -> None:
    assert ctrl_historique.rechercher(None, None, "2026-01-01", "") == []
    assert "JJ/MM/AAAA" in nav.erreurs[0]


def test_types_de_transaction(ctrl_historique: ControleurHistorique) -> None:
    assert ctrl_historique.types()["VIREMENT_EMIS"] == "Virement émis"


# ---------- Profil ----------


def test_profil(ctrl_client: ControleurClient, client_connecte: User) -> None:
    profil = ctrl_client.profil()
    assert profil is not None
    assert profil.date_naissance == "17/05/2000"
    assert profil.role == "Client"


def test_modifier_profil(ctrl_client: ControleurClient, nav: FauxNavigateur,
                         client_connecte: User) -> None:
    assert ctrl_client.modifier_profil("Durand", "Alice", "alice@exemple.fr", "0611111111",
                                       "9 rue Neuve", "17/05/2000")
    profil = ctrl_client.profil()
    assert profil is not None
    assert profil.nom == "Durand"
    assert nav.infos == ["Profil mis à jour"]


def test_modifier_profil_invalide(ctrl_client: ControleurClient, nav: FauxNavigateur,
                                  client_connecte: User) -> None:
    assert not ctrl_client.modifier_profil("Durand", "Alice", "alice@exemple.fr", "06",
                                           "9 rue Neuve", "17/05/2000")
    assert "10 chiffres" in nav.erreurs[0]


def test_profil_sans_connexion(ctrl_client: ControleurClient, nav: FauxNavigateur) -> None:
    assert ctrl_client.profil() is None
    assert nav.erreurs == ["Non connecté"]
