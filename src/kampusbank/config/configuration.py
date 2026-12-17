import tomllib
from dataclasses import dataclass
from datetime import date, timedelta
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any

from kampusbank.domaine.exceptions import ConfigurationError, MontantInvalideError
from kampusbank.domaine.validation import valider_montant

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
class ParametresMysql:
    """Connexion à la base, utilisée seulement si le type de persistance est « mysql »."""

    hote: str
    port: int
    utilisateur: str
    mot_de_passe: str  # peut être vide (installation locale de XAMPP)
    base: str


@dataclass(frozen=True)
class Configuration:
    """Paramètres de l'application lus dans kampusbank.toml (EC7)."""

    type_persistance: str
    fichier_donnees: Path
    mysql: ParametresMysql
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
        mysql: dict[str, Any] = persistance["mysql"]
        securite: dict[str, Any] = donnees["securite"]
        admin: dict[str, Any] = donnees["admin_initial"]
        operations: dict[str, Any] = donnees["operations"]
        configuration = Configuration(
            type_persistance=_lire_texte(persistance, "type"),
            fichier_donnees=Path(_lire_texte(persistance["json"], "fichier")),
            mysql=ParametresMysql(
                hote=_lire_texte(mysql, "hote"),
                port=_lire_entier_positif(mysql, "port"),
                utilisateur=_lire_texte(mysql, "utilisateur"),
                mot_de_passe=_lire_texte(mysql, "mot_de_passe", vide_accepte=True),
                base=_lire_texte(mysql, "base"),
            ),
            max_echecs_connexion=_lire_entier_positif(securite, "max_echecs_connexion"),
            duree_blocage=timedelta(
                minutes=_lire_entier_positif(securite, "duree_blocage_minutes")
            ),
            montant_minimum=_lire_montant(operations, "montant_minimum"),
            plafond_retrait=_lire_montant(operations, "plafond_retrait"),
            admin_initial=AdminInitial(
                nom=_lire_texte(admin, "nom"),
                prenom=_lire_texte(admin, "prenom"),
                email=_lire_texte(admin, "email"),
                telephone=_lire_texte(admin, "telephone"),
                adresse=_lire_texte(admin, "adresse"),
                date_naissance=_lire_date(admin, "date_naissance"),
                mot_de_passe=_lire_texte(admin, "mot_de_passe"),
            ),
        )
    except KeyError as e:
        raise ConfigurationError(f"Paramètre manquant dans {chemin} : {e}") from e
    if configuration.plafond_retrait < configuration.montant_minimum:
        raise ConfigurationError(
            "« plafond_retrait » doit être au moins égal à « montant_minimum »"
        )
    return configuration


def _lire_texte(section: dict[str, Any], cle: str, vide_accepte: bool = False) -> str:
    valeur = section[cle]
    if not isinstance(valeur, str):
        raise ConfigurationError(f"« {cle} » doit être un texte : {valeur!r}")
    if not valeur.strip() and not vide_accepte:
        raise ConfigurationError(f"« {cle} » ne doit pas être vide")
    return valeur


def _lire_entier_positif(section: dict[str, Any], cle: str) -> int:
    valeur = section[cle]
    if type(valeur) is not int or valeur <= 0:  # type() : refuse aussi true et false
        raise ConfigurationError(f"« {cle} » doit être un entier positif : {valeur!r}")
    return valeur


def _lire_date(section: dict[str, Any], cle: str) -> date:
    valeur = section[cle]
    if type(valeur) is not date:
        raise ConfigurationError(f"« {cle} » doit être une date AAAA-MM-JJ : {valeur!r}")
    return valeur


def _lire_montant(section: dict[str, Any], cle: str) -> Decimal:
    """Lit un montant écrit en texte (ex. "1.00") pour éviter les float."""
    try:
        montant = Decimal(_lire_texte(section, cle))
        valider_montant(montant)
    except (InvalidOperation, MontantInvalideError) as e:
        raise ConfigurationError(f"Montant invalide pour « {cle} » : {section[cle]!r}") from e
    return montant
