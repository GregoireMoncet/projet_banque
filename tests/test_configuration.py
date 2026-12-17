from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path

import pytest

from kampusbank.config.configuration import ParametresMysql, charger_configuration
from kampusbank.domaine import exceptions

TOML_VALIDE = """
[persistance]
type = "memoire"
[persistance.json]
fichier = "donnees.json"
[persistance.mysql]
hote = "localhost"
port = 3306
utilisateur = "root"
mot_de_passe = ""
base = "banque"
[admin_initial]
nom = "Admin"
prenom = "Test"
email = "admin@test.fr"
telephone = "0100000000"
adresse = "Ici"
date_naissance = 1990-01-01
mot_de_passe = "Admin1234"
[securite]
max_echecs_connexion = 3
duree_blocage_minutes = 10
[operations]
montant_minimum = "2.00"
plafond_retrait = "500.00"
"""


def test_charge_les_valeurs(tmp_path: Path) -> None:
    fichier = tmp_path / "kampusbank.toml"
    fichier.write_text(TOML_VALIDE, encoding="utf-8")
    config = charger_configuration(fichier)
    assert config.type_persistance == "memoire"
    assert config.fichier_donnees == Path("donnees.json")
    assert config.mysql == ParametresMysql("localhost", 3306, "root", "", "banque")
    assert config.max_echecs_connexion == 3
    assert config.duree_blocage == timedelta(minutes=10)
    assert config.montant_minimum == Decimal("2.00")
    assert config.plafond_retrait == Decimal("500.00")
    assert config.admin_initial.email == "admin@test.fr"
    assert config.admin_initial.date_naissance == date(1990, 1, 1)


def test_fichier_du_projet_est_valide() -> None:
    config = charger_configuration(Path(__file__).parent.parent / "kampusbank.toml")
    assert config.max_echecs_connexion == 5
    assert config.duree_blocage == timedelta(minutes=15)


def test_fichier_absent(tmp_path: Path) -> None:
    with pytest.raises(exceptions.ConfigurationError):
        charger_configuration(tmp_path / "absent.toml")


def test_parametre_manquant(tmp_path: Path) -> None:
    fichier = tmp_path / "kampusbank.toml"
    fichier.write_text(TOML_VALIDE.replace("max_echecs_connexion = 3", ""), encoding="utf-8")
    with pytest.raises(exceptions.ConfigurationError):
        charger_configuration(fichier)


def test_toml_mal_forme(tmp_path: Path) -> None:
    fichier = tmp_path / "kampusbank.toml"
    fichier.write_text("[securite\nmax = ", encoding="utf-8")
    with pytest.raises(exceptions.ConfigurationError):
        charger_configuration(fichier)


@pytest.mark.parametrize(
    ("valide", "invalide", "cle"),
    [
        ('"500.00"', '"beaucoup"', "plafond_retrait"),
        ('"500.00"', "500.00", "plafond_retrait"),  # float interdit
        ('"500.00"', '"1.00"', "plafond_retrait"),  # inférieur au minimum
        ('"2.00"', '"NaN"', "montant_minimum"),
        ("max_echecs_connexion = 3", "max_echecs_connexion = 0", "max_echecs_connexion"),
        ("max_echecs_connexion = 3", 'max_echecs_connexion = "3"', "max_echecs_connexion"),
        ("duree_blocage_minutes = 10", "duree_blocage_minutes = -1", "duree_blocage_minutes"),
        ("1990-01-01", '"1990"', "date_naissance"),
        ('"donnees.json"', "3", "fichier"),
        ('"memoire"', '""', "type"),
        ("port = 3306", "port = 0", "port"),
        ('mot_de_passe = ""', "mot_de_passe = 1234", "mot_de_passe"),
    ],
)
def test_valeur_invalide(tmp_path: Path, valide: str, invalide: str, cle: str) -> None:
    """Le message nomme le paramètre à corriger."""
    assert valide in TOML_VALIDE
    fichier = tmp_path / "kampusbank.toml"
    fichier.write_text(TOML_VALIDE.replace(valide, invalide), encoding="utf-8")
    with pytest.raises(exceptions.ConfigurationError, match=cle):
        charger_configuration(fichier)
