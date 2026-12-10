from kampusbank.domaine.exceptions import AccesRefuseError, NonConnecteError
from kampusbank.domaine.user import User


class Session:
    def __init__(self) -> None:
        self._user: User | None = None

    def ouvrir(self, utilisateur: User) -> None:
        self._user = utilisateur

    def fermer(self) -> None:
        self._user = None

    def exiger_connexion(self) -> User:
        if self._user is None:
            raise NonConnecteError()
        return self._user
    def exiger_admin(self) -> User:
        user = self.exiger_connexion()
        if not user.admin:
            raise AccesRefuseError()
        return user