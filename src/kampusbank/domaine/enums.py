from enum import Enum


class StatutCompte(Enum):
    """État d'un compte bancaire (RG7 : un compte bloqué ne fait aucune transaction)."""

    ACTIF = "ACTIF"
    BLOQUE = "BLOQUE"


class TypeTransaction(Enum):
    """Nature d'une transaction inscrite dans l'historique."""

    DEPOT = "DEPOT"
    RETRAIT = "RETRAIT"
    VIREMENT_EMIS = "VIREMENT_EMIS"
    VIREMENT_RECU = "VIREMENT_RECU"
    ANNULATION = "ANNULATION"
