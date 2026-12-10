class KampusBankError(Exception):
    """Exception de base de toutes les erreurs métier."""
    def __init__(self, message: str = "Erreur KampusBank"):
        super().__init__(message)
class ValidationError(KampusBankError):
    """Exception de base pour les erreurs de validation."""
    def __init__(self, message: str = "Erreur de validation"):
        super().__init__(message)
class EmailInvalideError(ValidationError): 
    def __init__(self, message: str = "Email invalide"):
        super().__init__(message)
class TelephoneInvalideError(ValidationError):
    def __init__(self, message: str = "Téléphone invalide"):
        super().__init__(message)
class MotDePasseInvalideError(ValidationError):
    def __init__(self, message: str = "Mot de passe invalide"):
        super().__init__(message)
class EmailDejaUtiliseError(KampusBankError):
    def __init__(self, message: str = "Email déjà utilisé"):
        super().__init__(message)
class IdentifiantsInvalidesError(KampusBankError):
    def __init__(self, message: str = "Identifiants invalides"):
        super().__init__(message)
class CompteUtilisateurBloqueError(KampusBankError):
    def __init__(self, message: str = "Compte utilisateur bloqué"):
        super().__init__(message)
class NonConnecteError(KampusBankError):
    def __init__(self, message: str = "Non connecté"):
        super().__init__(message)
class AccesRefuseError(KampusBankError):
    def __init__(self, message: str = "Accès refusé"):
        super().__init__(message)
class MontantInvalideError(ValidationError):
    def __init__(self, message: str = "Montant invalide"):
        super().__init__(message)
class ConfigurationError(KampusBankError):
    def __init__(self, message: str = "Configuration invalide"):
        super().__init__(message)
class ChampObligatoireError(ValidationError):
    def __init__(self, message: str = "Champ obligatoire manquant"):
        super().__init__(message)
class DateInvalideError(ValidationError):
    def __init__(self, message: str = "Date invalide"):
        super().__init__(message)
