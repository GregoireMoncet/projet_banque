from kampusbank.domaine.exceptions import AccesRefuseError, NonConnecteError
from kampusbank.domaine.user import User


class Session:
    """Utilisateur actuellement connecté et contrôle d'accès (RG2)."""

    def __init__(self) -> None:
        self._user: User | None = None

    @property
    def utilisateur(self) -> User | None:
        """Utilisateur connecté, ou None si personne ne l'est."""
        return self._user

    def ouvrir(self, utilisateur: User) -> None:
        """Connecte l'utilisateur."""
        self._user = utilisateur

    def fermer(self) -> None:
        """Déconnecte l'utilisateur courant."""
        self._user = None

    def exiger_connexion(self) -> User:
        """Renvoie l'utilisateur connecté ; lève NonConnecteError sinon."""
        if self._user is None:
            raise NonConnecteError()
        return self._user

    def exiger_admin(self) -> User:
        """Renvoie l'administrateur connecté ; lève AccesRefuseError sinon."""
        user = self.exiger_connexion()
        if not user.admin:
            raise AccesRefuseError()
        return user
