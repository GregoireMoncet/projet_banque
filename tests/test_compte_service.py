"""Tests du service de comptes (RG2, RG4 à RG6)."""

from decimal import Decimal

import pytest

from kampusbank.domaine import exceptions
from kampusbank.domaine.compte_bancaire import CompteBancaire
from kampusbank.domaine.enums import StatutCompte
from kampusbank.domaine.iban import MOTIF_IBAN
from kampusbank.domaine.livret_a import LivretA
from kampusbank.domaine.user import User
from kampusbank.persistance.depot_memoire import DepotMemoire
from kampusbank.service.compte_service import CompteService
from kampusbank.service.operation_service import OperationService
from kampusbank.service.session import Session
from tests.conftest import FausseHorloge


def test_ouvrir_compte(comptes: CompteService, client_connecte: User,
                       horloge: FausseHorloge) -> None:
    compte = comptes.ouvrir_compte("LIVRET_A")
    assert isinstance(compte, LivretA)
    assert compte.id > 0
    assert compte.proprietaire_id == client_connecte.id
    assert compte.solde == Decimal("0.00")
    assert compte.statut is StatutCompte.ACTIF
    assert compte.date_creation == horloge()


def test_rg4_iban_genere_et_unique(comptes: CompteService, client_connecte: User) -> None:
    ibans = {comptes.ouvrir_compte("COURANT").iban for _ in range(20)}
    assert len(ibans) == 20
    assert all(MOTIF_IBAN.fullmatch(iban) for iban in ibans)


def test_rg5_plusieurs_comptes(comptes: CompteService, client_connecte: User) -> None:
    for code in ("COURANT", "LIVRET_A", "PEL", "COURANT"):
        comptes.ouvrir_compte(code)
    assert [c.code_type for c in comptes.mes_comptes()] == [
        "COURANT", "LIVRET_A", "PEL", "COURANT"
    ]


def test_mes_comptes_ne_montre_pas_ceux_des_autres(comptes: CompteService,
                                                   courant: CompteBancaire,
                                                   compte_de_bob: CompteBancaire) -> None:
    assert [c.id for c in comptes.mes_comptes()] == [courant.id]


def test_type_inconnu(comptes: CompteService, client_connecte: User) -> None:
    with pytest.raises(exceptions.TypeCompteInconnuError):
        comptes.ouvrir_compte("COMPTE_TITRES")


def test_types_disponibles(comptes: CompteService) -> None:
    assert set(comptes.types_disponibles()) == {"COURANT", "LIVRET_A", "PEL"}


def test_detail_compte_d_un_autre_client_refuse(comptes: CompteService,
                                               compte_de_bob: CompteBancaire) -> None:
    with pytest.raises(exceptions.CompteNonAutoriseError):
        comptes.detail_compte(compte_de_bob.id)


def test_detail_compte_inexistant(comptes: CompteService, client_connecte: User) -> None:
    with pytest.raises(exceptions.CompteIntrouvableError):
        comptes.detail_compte(999)


# ---------- RG6 : suppression ----------


def test_rg6_suppression_compte_vide(comptes: CompteService, livret: CompteBancaire) -> None:
    comptes.supprimer_compte(livret.id)
    assert comptes.mes_comptes() == []


def test_rg6_suppression_refusee_si_solde_non_nul(comptes: CompteService,
                                                 operations: OperationService,
                                                 livret: CompteBancaire) -> None:
    operations.deposer(livret.id, Decimal("1.00"))
    operations.retirer(livret.id, Decimal("1.00"))
    operations.deposer(livret.id, Decimal("1.01"))
    operations.retirer(livret.id, Decimal("1.00"))  # il reste 0,01 €
    with pytest.raises(exceptions.SoldeNonNulError):
        comptes.supprimer_compte(livret.id)
    assert len(comptes.mes_comptes()) == 1


def test_rg6_suppression_d_un_compte_d_un_autre_refusee(comptes: CompteService,
                                                       compte_de_bob: CompteBancaire) -> None:
    with pytest.raises(exceptions.CompteNonAutoriseError):
        comptes.supprimer_compte(compte_de_bob.id)


# ---------- RG2 : réservé aux utilisateurs connectés ----------


def test_rg2_fonctions_comptes_sans_connexion(comptes: CompteService) -> None:
    with pytest.raises(exceptions.NonConnecteError):
        comptes.ouvrir_compte("COURANT")
    with pytest.raises(exceptions.NonConnecteError):
        comptes.mes_comptes()


def test_compte_modifie_sans_enregistrement_ne_change_rien(depot: DepotMemoire,
                                                          session: Session,
                                                          courant: CompteBancaire) -> None:
    """Le dépôt renvoie des copies : c'est la base de l'atomicité (RG11)."""
    copie = depot.trouver_compte(courant.id)
    assert copie is not None
    copie.debiter(Decimal(100))
    relu = depot.trouver_compte(courant.id)
    assert relu is not None
    assert relu.solde == Decimal("500.00")
