from dataclasses import replace

from kampusbank.domaine.user import User
from kampusbank.persistance.depot import Depot


class DepotMemoire(Depot):
    """Dépôt en mémoire vive : rien n'est sauvegardé sur disque.

    Sert aux tests (rapides et indépendants) et au démarrage du projet,
    en attendant DepotJson (jalon 3).
    """

    def __init__(self) -> None:
        self._users: dict[int, User] = {}
        self._prochain_id = 1

    def ajouter_user(self, user: User) -> User:
        """Enregistre un nouvel utilisateur et lui attribue un identifiant."""
        enregistre = replace(user, id=self._prochain_id)
        self._users[enregistre.id] = enregistre
        self._prochain_id += 1
        return enregistre

    def trouver_user_par_email(self, email: str) -> User | None:
        """Renvoie l'utilisateur ayant cet email, ou None."""
        for user in self._users.values():
            if user.email == email:
                return user
        return None

    def mettre_a_jour_user(self, user: User) -> None:
        """Remplace l'utilisateur enregistré qui a le même identifiant."""
        if user.id not in self._users:
            raise KeyError(f"Utilisateur {user.id} introuvable")
        self._users[user.id] = user
