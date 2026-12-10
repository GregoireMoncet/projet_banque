"""Tests du domaine des comptes : hiérarchie (EC2), encapsulation (EC3), IBAN (RG4), RG7."""

import random
from datetime import datetime
from decimal import Decimal

import pytest

from kampusbank.domaine import exceptions
from kampusbank.domaine.compte_bancaire import CompteBancaire
from kampusbank.domaine.compte_courant import CompteCourant
from kampusbank.domaine.enums import StatutCompte
from kampusbank.domaine.fabrique_comptes import (
    TYPES_COMPTE,
    creer_compte,
    types_disponibles,
)
from kampusbank.domaine.iban import MOTIF_IBAN, generer_iban, valider_iban
from kampusbank.domaine.livret_a import LivretA
from kampusbank.domaine.pel import PEL

DATE = datetime(2026, 1, 1, 12, 0)
IBAN = "FR76-KPBK-1234-5678-9012-3456-789"


def nouveau_compte(solde: str = "0") -> CompteBancaire:
    return CompteCourant(proprietaire_id=1, iban=IBAN, date_creation=DATE, solde=Decimal(solde))


# ---------- EC2 : hiérarchie ----------


def test_compte_bancaire_est_abstrait() -> None:
    with pytest.raises(TypeError):
        CompteBancaire(proprietaire_id=1, iban=IBAN, date_creation=DATE)  # type: ignore[abstract]


@pytest.mark.parametrize(
    ("code", "classe"), [("COURANT", CompteCourant), ("LIVRET_A", LivretA), ("PEL", PEL)]
)
def test_fabrique_cree_la_bonne_sous_classe(code: str, classe: type[CompteBancaire]) -> None:
    compte = creer_compte(code, proprietaire_id=1, iban=IBAN, date_creation=DATE)
    assert isinstance(compte, classe)
    assert compte.code_type == code


def test_types_disponibles() -> None:
    assert types_disponibles() == {
        "COURANT": "Compte courant",
        "LIVRET_A": "Livret A",
        "PEL": "Plan Épargne Logement",
    }


def test_type_inconnu() -> None:
    with pytest.raises(exceptions.TypeCompteInconnuError):
        creer_compte("COMPTE_TITRES", proprietaire_id=1, iban=IBAN, date_creation=DATE)


def test_ajouter_un_type_de_compte_sans_toucher_au_reste(monkeypatch: pytest.MonkeyPatch) -> None:
    """EC2 : un nouveau type = une sous-classe + une entrée dans le registre."""

    class CompteJeune(CompteBancaire):
        @classmethod
        def code(cls) -> str:
            return "JEUNE"

        @classmethod
        def libelle(cls) -> str:
            return "Compte jeune"

    monkeypatch.setitem(TYPES_COMPTE, "JEUNE", CompteJeune)
    compte = creer_compte("JEUNE", proprietaire_id=1, iban=IBAN, date_creation=DATE)
    compte.crediter(Decimal("10.00"))
    assert compte.solde == Decimal("10.00")
    assert types_disponibles()["JEUNE"] == "Compte jeune"


# ---------- Ouverture ----------


def test_nouveau_compte_solde_nul_et_actif() -> None:
    compte = nouveau_compte()
    assert compte.solde == Decimal("0.00")
    assert compte.statut is StatutCompte.ACTIF
    assert compte.date_creation == DATE


def test_solde_initial_negatif_refuse() -> None:
    with pytest.raises(exceptions.SoldeInsuffisantError):
        nouveau_compte("-1")


def test_identifiant_attribue_une_seule_fois() -> None:
    compte = nouveau_compte()
    compte.attribuer_id(7)
    assert compte.id == 7
    with pytest.raises(ValueError):
        compte.attribuer_id(8)


# ---------- EC3 : encapsulation ----------


def test_solde_non_modifiable_directement() -> None:
    compte = nouveau_compte()
    with pytest.raises(AttributeError):
        compte.solde = Decimal(1000)  # type: ignore[misc]


def test_crediter_et_debiter() -> None:
    compte = nouveau_compte()
    compte.crediter(Decimal("100.00"))
    compte.debiter(Decimal("30.50"))
    assert compte.solde == Decimal("69.50")


def test_debit_ne_rend_jamais_le_solde_negatif() -> None:
    compte = nouveau_compte("50")
    with pytest.raises(exceptions.SoldeInsuffisantError):
        compte.debiter(Decimal("50.01"))
    assert compte.solde == Decimal("50.00")


def test_debit_de_tout_le_solde_autorise() -> None:
    compte = nouveau_compte("50")
    compte.debiter(Decimal(50))
    assert compte.solde == Decimal("0.00")


@pytest.mark.parametrize("montant", ["0", "-5", "10.555"])
def test_montant_invalide_refuse(montant: str) -> None:
    compte = nouveau_compte("100")
    with pytest.raises(exceptions.MontantInvalideError):
        compte.crediter(Decimal(montant))
    with pytest.raises(exceptions.MontantInvalideError):
        compte.debiter(Decimal(montant))
    assert compte.solde == Decimal("100.00")


# ---------- RG7 : compte bloqué ----------


def test_rg7_compte_bloque_refuse_credit_et_debit() -> None:
    compte = nouveau_compte("100")
    compte.bloquer()
    assert not compte.est_actif
    with pytest.raises(exceptions.CompteBloqueError):
        compte.crediter(Decimal(10))
    with pytest.raises(exceptions.CompteBloqueError):
        compte.debiter(Decimal(10))
    assert compte.solde == Decimal("100.00")


def test_rg7_compte_debloque_fonctionne_a_nouveau() -> None:
    compte = nouveau_compte()
    compte.bloquer()
    compte.debloquer()
    compte.crediter(Decimal(10))
    assert compte.solde == Decimal("10.00")


# ---------- RG4 : IBAN ----------


def test_rg4_format_iban() -> None:
    iban = generer_iban(lambda _iban: False)
    assert MOTIF_IBAN.fullmatch(iban)
    valider_iban(iban)


def test_rg4_iban_uniques() -> None:
    deja_attribues: set[str] = set()
    for _ in range(1000):
        iban = generer_iban(lambda i: i in deja_attribues)
        assert iban not in deja_attribues
        deja_attribues.add(iban)


def test_rg4_iban_deja_pris_regenere() -> None:
    premier = generer_iban(lambda _i: False, random.Random(42))
    second = generer_iban(lambda i: i == premier, random.Random(42))
    assert second != premier


@pytest.mark.parametrize(
    "iban", ["", "FR76-KPBK-1234", "FR76-XXXX-1234-5678-9012-3456-789", "FR76KPBK12345678901234567"]
)
def test_rg4_iban_mal_forme(iban: str) -> None:
    with pytest.raises(exceptions.IbanInvalideError):
        valider_iban(iban)
