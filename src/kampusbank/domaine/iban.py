"""Génération et contrôle des IBAN KampusBank (RG4)."""

import random
import re
from collections.abc import Callable

from kampusbank.domaine.exceptions import IbanInvalideError

PREFIXE = "FR76-KPBK"
MOTIF_IBAN = re.compile(r"FR76-KPBK-\d{4}-\d{4}-\d{4}-\d{4}-\d{3}")
MAX_TENTATIVES = 1000


def generer_iban(
    existe: Callable[[str], bool], alea: random.Random | None = None
) -> str:
    """Génère un IBAN FR76-KPBK-XXXX-XXXX-XXXX-XXXX-XXX qui n'existe pas encore.

    `existe` indique si un IBAN est déjà attribué (fourni par le service, qui
    interroge le dépôt) : c'est ce qui garantit l'unicité.
    """
    generateur = alea or random.Random()
    for _ in range(MAX_TENTATIVES):
        blocs = [f"{generateur.randrange(10_000):04d}" for _ in range(4)]
        iban = f"{PREFIXE}-{'-'.join(blocs)}-{generateur.randrange(1_000):03d}"
        if not existe(iban):
            return iban
    raise RuntimeError("Impossible de générer un IBAN unique")


def normaliser_iban(iban: str) -> str:
    """Met en majuscules et retire les espaces autour d'un IBAN saisi."""
    return iban.strip().upper()


def valider_iban(iban: str) -> None:
    """Vérifie le format d'un IBAN KampusBank."""
    if not MOTIF_IBAN.fullmatch(iban):
        raise IbanInvalideError(
            f"IBAN invalide : « {iban} » (format FR76-KPBK-XXXX-XXXX-XXXX-XXXX-XXX)"
        )
