import tomllib
from dataclasses import dataclass
from datetime import date, timedelta
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any

from kampusbank.domaine.exceptions import ConfigurationError

FICHIER_PAR_DEFAUT = Path("kampusbank.toml")


@dataclass(frozen=True)
class AdminInitial:
    """Administrateur créé au premier lancement s'il n'existe pas encore."""

    nom: str
    prenom: str
    email: str
    telephone: str
    adresse: str
    date_naissance: date
    mot_de_passe: str


@dataclass(frozen=True)
class Configuration:
    """Paramètres de l'application lus dans kampusbank.toml (EC7)."""

    type_persistance: str
    fichier_donnees: Path
    max_echecs_connexion: int
    duree_blocage: timedelta
    montant_minimum: Decimal
    plafond_retrait: Decimal
    admin_initial: AdminInitial


def charger_configuration(chemin: Path = FICHIER_PAR_DEFAUT) -> Configuration:
    """Lit le fichier TOML et renvoie la configuration.

    Lève ConfigurationError si le fichier est absent, mal formé ou incomplet.
    """
    try:
        with chemin.open("rb") as fichier:
            donnees = tomllib.load(fichier)
    except FileNotFoundError as e:
        raise ConfigurationError(f"Fichier de configuration introuvable : {chemin}") from e
    except tomllib.TOMLDecodeError as e:
        raise ConfigurationError(f"Fichier de configuration invalide : {e}") from e

    try:
        persistance: dict[str, Any] = donnees["persistance"]
        securite: dict[str, Any] = donnees["securite"]
        admin: dict[str, Any] = donnees["admin_initial"]
        operations: dict[str, Any] = donnees["operations"]
        return Configuration(
            type_persistance=persistance["type"],
            fichier_donnees=Path(persistance["json"]["fichier"]),
            max_echecs_connexion=securite["max_echecs_connexion"],
            duree_blocage=timedelta(minutes=securite["duree_blocage_minutes"]),
            montant_minimum=_lire_montant(operations, "montant_minimum"),
            plafond_retrait=_lire_montant(operations, "plafond_retrait"),
            admin_initial=AdminInitial(
                nom=admin["nom"],
                prenom=admin["prenom"],
                email=admin["email"],
                telephone=admin["telephone"],
                adresse=admin["adresse"],
                date_naissance=admin["date_naissance"],
                mot_de_passe=admin["mot_de_passe"],
            ),
        )
    except KeyError as e:
        raise ConfigurationError(f"Paramètre manquant dans {chemin} : {e}") from e


def _lire_montant(section: dict[str, Any], cle: str) -> Decimal:
    """Lit un montant écrit en texte (ex. "1.00") pour éviter les float."""
    try:
        return Decimal(str(section[cle]))
    except InvalidOperation as e:
        raise ConfigurationError(f"Montant invalide pour « {cle} » : {section[cle]!r}") from e
