from datetime import date
from decimal import Decimal

import pytest

from kampusbank.domaine import exceptions
from kampusbank.domaine.validation import (
    convertir_date,
    convertir_montant,
    valider_date_naissance,
    valider_email,
    valider_montant,
    valider_mot_de_passe,
    valider_obligatoire,
    valider_telephone,
)

# ---------- RG14 : email ----------


@pytest.mark.parametrize("email", ["alice@exemple.fr", "a.b-c@ece.edu.fr", "x@y.io"])
def test_rg14_email_valide(email: str) -> None:
    valider_email(email)  # ne doit rien lever


@pytest.mark.parametrize(
    "email", ["invalid-email", "", "@exemple.fr", "alice@", "alice@exemple", "a@@b.fr"]
)
def test_rg14_email_invalide(email: str) -> None:
    with pytest.raises(exceptions.EmailInvalideError):
        valider_email(email)


# ---------- RG15 : téléphone ----------


@pytest.mark.parametrize("tel", ["0612345678", "0000000000"])
def test_rg15_telephone_valide(tel: str) -> None:
    valider_telephone(tel)


@pytest.mark.parametrize(
    "tel", ["12345", "", "061234567", "06123456789", "06 12 34 56 78", "06123456ab"]
)
def test_rg15_telephone_invalide(tel: str) -> None:
    with pytest.raises(exceptions.TelephoneInvalideError):
        valider_telephone(tel)


# ---------- RG16 : mot de passe ----------


@pytest.mark.parametrize("mdp", ["Motdepasse1", "ABCDEFG1", "Tr3s-long-mot-de-passe"])
def test_rg16_mot_de_passe_valide(mdp: str) -> None:
    valider_mot_de_passe(mdp)


@pytest.mark.parametrize(
    "mdp",
    [
        "password",  # ni majuscule ni chiffre
        "Court1",  # moins de 8 caractères
        "sansmajuscule1",  # pas de majuscule
        "SansChiffre",  # pas de chiffre
        "",
        "A1" + "é" * 36,  # plus de 72 octets : bcrypt refuse
    ],
)
def test_rg16_mot_de_passe_invalide(mdp: str) -> None:
    with pytest.raises(exceptions.MotDePasseInvalideError):
        valider_mot_de_passe(mdp)


# ---------- Champs obligatoires et dates ----------


@pytest.mark.parametrize("valeur", ["", "   "])
def test_champ_obligatoire_vide(valeur: str) -> None:
    with pytest.raises(exceptions.ChampObligatoireError, match="Nom"):
        valider_obligatoire(valeur, "Nom")


def test_convertir_date_valide() -> None:
    assert convertir_date(" 17/05/2000 ") == date(2000, 5, 17)


@pytest.mark.parametrize("texte", ["", "2000-05-17", "31/02/2000", "17/13/2000", "abc"])
def test_convertir_date_invalide(texte: str) -> None:
    with pytest.raises(exceptions.DateInvalideError):
        convertir_date(texte)


def test_date_naissance_dans_le_futur() -> None:
    with pytest.raises(exceptions.DateInvalideError):
        valider_date_naissance(date(2030, 1, 1), aujourd_hui=date(2026, 1, 1))


# ---------- Hiérarchie des exceptions (EC4) ----------


def test_erreurs_de_validation_derivent_de_kampusbank_error() -> None:
    with pytest.raises(exceptions.KampusBankError):
        valider_email("pas-un-email")


# ---------- RG17 : montants ----------


@pytest.mark.parametrize("montant", ["1", "10.5", "10.50", "0.01", "1000000.00"])
def test_rg17_montant_valide(montant: str) -> None:
    valider_montant(Decimal(montant))


@pytest.mark.parametrize("montant", ["0", "-5", "10.555", "0.001", "NaN", "Infinity", "1e40"])
def test_rg17_montant_invalide(montant: str) -> None:
    with pytest.raises(exceptions.MontantInvalideError):
        valider_montant(Decimal(montant))


@pytest.mark.parametrize(
    ("texte", "attendu"),
    [("12,50", "12.50"), ("12.5", "12.50"), ("1 000", "1000.00"), (" 7 € ", "7.00")],
)
def test_rg17_convertir_montant(texte: str, attendu: str) -> None:
    montant = convertir_montant(texte)
    assert montant == Decimal(attendu)
    assert str(montant) == attendu  # toujours 2 décimales


@pytest.mark.parametrize("texte", ["", "abc", "12,555", "-3", "1.2.3"])
def test_rg17_convertir_montant_invalide(texte: str) -> None:
    with pytest.raises(exceptions.MontantInvalideError):
        convertir_montant(texte)
