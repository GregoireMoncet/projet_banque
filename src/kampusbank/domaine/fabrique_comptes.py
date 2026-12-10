"""Registre des types de compte (EC2).

Ajouter un type de compte = écrire une sous-classe de CompteBancaire
et l'ajouter à TYPES_COMPTE. Aucun « if type == ... » ailleurs dans le code.
"""

from datetime import datetime
from decimal import Decimal

from kampusbank.domaine.compte_bancaire import ZERO, CompteBancaire
from kampusbank.domaine.compte_courant import CompteCourant
from kampusbank.domaine.enums import StatutCompte
from kampusbank.domaine.exceptions import TypeCompteInconnuError
from kampusbank.domaine.livret_a import LivretA
from kampusbank.domaine.pel import PEL

TYPES_COMPTE: dict[str, type[CompteBancaire]] = {
    classe.code(): classe for classe in (CompteCourant, LivretA, PEL)
}


def types_disponibles() -> dict[str, str]:
    """Codes des types de compte et leur libellé, ex. {"PEL": "Plan Épargne Logement"}."""
    return {code: classe.libelle() for code, classe in TYPES_COMPTE.items()}


def creer_compte(
    code: str,
    *,
    proprietaire_id: int,
    iban: str,
    date_creation: datetime,
    solde: Decimal = ZERO,
    statut: StatutCompte = StatutCompte.ACTIF,
    id: int = 0,
) -> CompteBancaire:
    """Instancie la bonne sous-classe à partir du code du type de compte."""
    classe = TYPES_COMPTE.get(code)
    if classe is None:
        raise TypeCompteInconnuError(f"Type de compte inconnu : « {code} »")
    return classe(
        proprietaire_id=proprietaire_id,
        iban=iban,
        date_creation=date_creation,
        solde=solde,
        statut=statut,
        id=id,
    )
