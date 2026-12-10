import pytest

from kampusbank.domaine import exceptions
from kampusbank.domaine.validation import (
    valider_email,
    valider_mot_de_passe,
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
    ],
)
def test_rg16_mot_de_passe_invalide(mdp: str) -> None:
    with pytest.raises(exceptions.MotDePasseInvalideError):
        valider_mot_de_passe(mdp)


# ---------- Hiérarchie des exceptions (EC4) ----------


def test_erreurs_de_validation_derivent_de_kampusbank_error() -> None:
    with pytest.raises(exceptions.KampusBankError):
        valider_email("pas-un-email")
