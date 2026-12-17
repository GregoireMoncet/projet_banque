"""Exceptions métier : toutes dérivent de KampusBankError (EC4).

Le message de chaque exception est destiné à être affiché à l'utilisateur.
"""


class KampusBankError(Exception):
    """Exception de base de toutes les erreurs métier."""

    def __init__(self, message: str = "Erreur KampusBank") -> None:
        super().__init__(message)


# ---------- Validation des données (RG14 à RG17) ----------


class ValidationError(KampusBankError):
    """Exception de base pour les erreurs de validation."""

    def __init__(self, message: str = "Erreur de validation") -> None:
        super().__init__(message)


class EmailInvalideError(ValidationError):
    """RG14 : format d'email invalide."""

    def __init__(self, message: str = "Email invalide") -> None:
        super().__init__(message)


class TelephoneInvalideError(ValidationError):
    """RG15 : le téléphone ne contient pas exactement 10 chiffres."""

    def __init__(self, message: str = "Téléphone invalide") -> None:
        super().__init__(message)


class MotDePasseInvalideError(ValidationError):
    """RG16 : mot de passe trop faible."""

    def __init__(self, message: str = "Mot de passe invalide") -> None:
        super().__init__(message)


class MontantInvalideError(ValidationError):
    """RG17 : montant négatif, nul, non numérique ou avec plus de 2 décimales."""

    def __init__(self, message: str = "Montant invalide") -> None:
        super().__init__(message)


class ChampObligatoireError(ValidationError):
    """Un champ obligatoire est vide."""

    def __init__(self, message: str = "Champ obligatoire manquant") -> None:
        super().__init__(message)


class DateInvalideError(ValidationError):
    """Date mal saisie ou incohérente."""

    def __init__(self, message: str = "Date invalide") -> None:
        super().__init__(message)


class IbanInvalideError(ValidationError):
    """RG4 : l'IBAN ne respecte pas le format FR76-KPBK-XXXX-XXXX-XXXX-XXXX-XXX."""

    def __init__(self, message: str = "IBAN invalide") -> None:
        super().__init__(message)


# ---------- Authentification et accès (RG1 à RG3) ----------


class EmailDejaUtiliseError(KampusBankError):
    """RG14 : l'email est déjà utilisé par un autre utilisateur."""

    def __init__(self, message: str = "Email déjà utilisé") -> None:
        super().__init__(message)


class IdentifiantsInvalidesError(KampusBankError):
    """Email inconnu ou mot de passe incorrect."""

    def __init__(self, message: str = "Identifiants invalides") -> None:
        super().__init__(message)


class CompteUtilisateurBloqueError(KampusBankError):
    """RG3 : trop d'échecs de connexion consécutifs."""

    def __init__(self, message: str = "Compte utilisateur bloqué") -> None:
        super().__init__(message)


class NonConnecteError(KampusBankError):
    """RG2 : fonction réservée à un utilisateur connecté."""

    def __init__(self, message: str = "Non connecté") -> None:
        super().__init__(message)


class AccesRefuseError(KampusBankError):
    """RG2 : fonction réservée à un administrateur."""

    def __init__(self, message: str = "Accès refusé") -> None:
        super().__init__(message)


# ---------- Comptes bancaires (RG4 à RG7) ----------


class CompteIntrouvableError(KampusBankError):
    """Aucun compte ne correspond à l'identifiant ou à l'IBAN donné."""

    def __init__(self, message: str = "Compte introuvable") -> None:
        super().__init__(message)


class CompteNonAutoriseError(KampusBankError):
    """Le compte n'appartient pas à l'utilisateur connecté."""

    def __init__(self, message: str = "Ce compte ne vous appartient pas") -> None:
        super().__init__(message)


class TypeCompteInconnuError(KampusBankError):
    """Le code de type de compte n'existe pas."""

    def __init__(self, message: str = "Type de compte inconnu") -> None:
        super().__init__(message)


class SoldeNonNulError(KampusBankError):
    """RG6 : un compte ne peut être supprimé que si son solde vaut 0,00 €."""

    def __init__(self, message: str = "Le solde du compte doit être nul") -> None:
        super().__init__(message)


class CompteBloqueError(KampusBankError):
    """RG7 : un compte bloqué ne peut effectuer aucune transaction."""

    def __init__(self, message: str = "Le compte est bloqué") -> None:
        super().__init__(message)


# ---------- Opérations bancaires (RG8 à RG13) ----------


class SoldeInsuffisantError(KampusBankError):
    """RG9 et RG10 : le solde deviendrait négatif."""

    def __init__(self, message: str = "Solde insuffisant") -> None:
        super().__init__(message)


class MontantMinimumError(KampusBankError):
    """RG8 à RG10 : montant inférieur au minimum autorisé."""

    def __init__(self, message: str = "Montant inférieur au minimum autorisé") -> None:
        super().__init__(message)


class PlafondDepasseError(KampusBankError):
    """RG9 : montant supérieur au plafond de retrait."""

    def __init__(self, message: str = "Plafond dépassé") -> None:
        super().__init__(message)


class VirementInvalideError(KampusBankError):
    """Virement impossible (par exemple d'un compte vers lui-même)."""

    def __init__(self, message: str = "Virement invalide") -> None:
        super().__init__(message)


class TransactionInvalideError(KampusBankError):
    """Transaction incohérente (comptes source/destinataire ne correspondant pas au type)."""

    def __init__(self, message: str = "Transaction invalide") -> None:
        super().__init__(message)


class AucuneOperationError(KampusBankError):
    """RG13 : le compte n'a aucune opération à annuler."""

    def __init__(self, message: str = "Aucune opération à annuler") -> None:
        super().__init__(message)


class AnnulationImpossibleError(KampusBankError):
    """RG13 : la dernière opération du compte ne peut pas être annulée."""

    def __init__(self, message: str = "Annulation impossible") -> None:
        super().__init__(message)


# ---------- Administration ----------


class ClientIntrouvableError(KampusBankError):
    """Aucun client ne correspond à l'identifiant donné."""

    def __init__(self, message: str = "Client introuvable") -> None:
        super().__init__(message)


# ---------- Technique ----------


class PersistanceError(KampusBankError):
    """Les données n'ont pas pu être lues ou enregistrées."""

    def __init__(self, message: str = "Erreur d'accès aux données") -> None:
        super().__init__(message)


class ConfigurationError(KampusBankError):
    """Fichier kampusbank.toml absent, mal formé ou incomplet."""

    def __init__(self, message: str = "Configuration invalide") -> None:
        super().__init__(message)
