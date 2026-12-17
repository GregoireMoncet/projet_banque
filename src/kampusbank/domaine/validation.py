"""Règles de validation des données, écrites une seule fois (EC5).

Réutilisées par l'inscription, la modification de profil et les opérations.
"""

import re
from datetime import date, datetime
from decimal import Decimal, InvalidOperation

from kampusbank.domaine.exceptions import (
    ChampObligatoireError,
    DateInvalideError,
    EmailInvalideError,
    MontantInvalideError,
    MotDePasseInvalideError,
    TelephoneInvalideError,
)

FORMAT_DATE = "%d/%m/%Y"
TAILLE_MAX_MOT_DE_PASSE = 72  # en octets : limite de l'algorithme bcrypt


def valider_obligatoire(valeur: str, champ: str) -> None:
    """Vérifie qu'un champ texte n'est pas vide."""
    if not valeur.strip():
        raise ChampObligatoireError(f"Le champ « {champ} » est obligatoire")


def valider_email(email: str) -> None:
    """RG14 : vérifie le format de l'email (l'unicité est vérifiée par le service)."""
    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        raise EmailInvalideError(f"Adresse email invalide : « {email} »")


def valider_telephone(tel: str) -> None:
    """RG15 : le téléphone contient exactement 10 chiffres."""
    if not re.fullmatch(r"\d{10}", tel):
        raise TelephoneInvalideError("Le téléphone doit contenir exactement 10 chiffres")


def valider_mot_de_passe(mdp: str) -> None:
    """RG16 : au moins 8 caractères, dont 1 majuscule et 1 chiffre."""
    if len(mdp.encode()) > TAILLE_MAX_MOT_DE_PASSE:
        raise MotDePasseInvalideError(
            f"Le mot de passe est trop long ({TAILLE_MAX_MOT_DE_PASSE} octets au maximum)"
        )
    if not re.fullmatch(r"(?=.*[A-Z])(?=.*\d).{8,}", mdp):
        raise MotDePasseInvalideError(
            "Le mot de passe doit contenir au moins 8 caractères, "
            "dont une majuscule et un chiffre"
        )


def convertir_date(texte: str) -> date:
    """Convertit une saisie « JJ/MM/AAAA » en date."""
    try:
        return datetime.strptime(texte.strip(), FORMAT_DATE).date()
    except ValueError as e:
        raise DateInvalideError(
            f"Date invalide : « {texte} » (format attendu : JJ/MM/AAAA)"
        ) from e


def valider_date_naissance(date_naissance: date, aujourd_hui: date) -> None:
    """La date de naissance doit être dans le passé."""
    if date_naissance >= aujourd_hui:
        raise DateInvalideError("La date de naissance doit être dans le passé")


def normaliser_email(email: str) -> str:
    """Évite que « Bob@x.fr » et « bob@x.fr » soient deux comptes différents."""
    return email.strip().lower()


def valider_infos_personnelles(
    nom: str,
    prenom: str,
    email: str,
    telephone: str,
    adresse: str,
    date_naissance: date,
    aujourd_hui: date,
) -> None:
    """Toutes les règles sur les informations d'un utilisateur (inscription et profil)."""
    valider_obligatoire(nom, "Nom")
    valider_obligatoire(prenom, "Prénom")
    valider_obligatoire(adresse, "Adresse")
    valider_email(email)
    valider_telephone(telephone)
    valider_date_naissance(date_naissance, aujourd_hui)


CENTIME = Decimal("0.01")
MONTANT_MAX = Decimal("9999999999999.99")  # limite technique : DECIMAL(15, 2) en base


def valider_montant(montant: Decimal) -> None:
    """RG17 : nombre fini, strictement positif, avec 2 décimales au maximum."""
    if not isinstance(montant, Decimal) or not montant.is_finite():
        raise MontantInvalideError("Le montant doit être un nombre")
    if montant <= 0:
        raise MontantInvalideError("Le montant doit être strictement positif")
    if montant > MONTANT_MAX:
        raise MontantInvalideError("Le montant est trop grand")
    if montant != montant.quantize(CENTIME):
        raise MontantInvalideError("Le montant ne peut pas avoir plus de 2 décimales")


def convertir_montant(texte: str) -> Decimal:
    """Convertit une saisie (« 12,50 », « 1 000 », « 12.5 € ») en montant valide (RG17)."""
    nettoye = texte.replace("€", "").replace(" ", "").replace(" ", "").replace(",", ".")
    try:
        montant = Decimal(nettoye)
    except InvalidOperation as e:
        raise MontantInvalideError(f"Montant invalide : « {texte} »") from e
    valider_montant(montant)
    return montant.quantize(CENTIME)
