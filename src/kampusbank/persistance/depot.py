from abc import ABC, abstractmethod

# from kampusbank.domaine.compte_bancaire import CompteBancaire
# from kampusbank.domaine.transaction import Transaction
from kampusbank.domaine.user import User


class Depot(ABC):
    @abstractmethod
    def ajouter_user(self, user: User) -> User: ...     # attribue l'id
    @abstractmethod
    def trouver_user_par_email(self, email: str) -> User | None: ...
    @abstractmethod
    def mettre_a_jour_user(self, user: User) -> None: ...
