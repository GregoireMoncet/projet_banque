from abc import ABC, abstractmethod

from kampusbank.domaine.compte_bancaire import CompteBancaire
from kampusbank.domaine.transaction import Transaction
from kampusbank.domaine.user import User


class Depot(ABC):
    """Accès aux données, indépendant du support de stockage (EC6).

    Les services ne connaissent que cette classe abstraite : passer de la mémoire
    au JSON (ou à MySQL) ne change rien dans les services.

    Les objets renvoyés sont des copies : modifier un compte n'a aucun effet
    tant qu'il n'est pas enregistré (mettre_a_jour_compte ou enregistrer_operation).
    """

    # ----- Utilisateurs -----

    @abstractmethod
    def ajouter_user(self, user: User) -> User:
        """Enregistre un nouvel utilisateur et le renvoie avec son identifiant."""

    @abstractmethod
    def trouver_user(self, user_id: int) -> User | None:
        """Renvoie l'utilisateur ayant cet identifiant, ou None."""

    @abstractmethod
    def trouver_user_par_email(self, email: str) -> User | None:
        """Renvoie l'utilisateur ayant cet email, ou None."""

    @abstractmethod
    def mettre_a_jour_user(self, user: User) -> None:
        """Remplace l'utilisateur enregistré qui a le même identifiant."""

    @abstractmethod
    def lister_users(self) -> list[User]:
        """Renvoie tous les utilisateurs, par identifiant croissant."""

    @abstractmethod
    def supprimer_user(self, user_id: int) -> None:
        """Supprime ensemble un utilisateur et ses comptes (l'historique est conservé)."""

    # ----- Comptes bancaires -----

    @abstractmethod
    def ajouter_compte(self, compte: CompteBancaire) -> CompteBancaire:
        """Enregistre un nouveau compte et le renvoie avec son identifiant."""

    @abstractmethod
    def trouver_compte(self, compte_id: int) -> CompteBancaire | None:
        """Renvoie le compte ayant cet identifiant, ou None."""

    @abstractmethod
    def trouver_compte_par_iban(self, iban: str) -> CompteBancaire | None:
        """Renvoie le compte ayant cet IBAN, ou None."""

    @abstractmethod
    def comptes_du_client(self, user_id: int) -> list[CompteBancaire]:
        """Renvoie les comptes d'un client, du plus ancien au plus récent."""

    @abstractmethod
    def lister_comptes(self) -> list[CompteBancaire]:
        """Renvoie tous les comptes, par identifiant croissant."""

    @abstractmethod
    def mettre_a_jour_compte(self, compte: CompteBancaire) -> None:
        """Enregistre les modifications d'un compte existant (ex. blocage)."""

    @abstractmethod
    def supprimer_compte(self, compte_id: int) -> None:
        """Supprime un compte (son historique est conservé)."""

    # ----- Transactions -----

    @abstractmethod
    def lister_transactions(self) -> list[Transaction]:
        """Renvoie toutes les transactions, par identifiant croissant."""

    @abstractmethod
    def transactions_du_compte(self, compte_id: int) -> list[Transaction]:
        """Renvoie les transactions de l'historique d'un compte."""

    @abstractmethod
    def enregistrer_operation(
        self, comptes: list[CompteBancaire], transactions: list[Transaction]
    ) -> list[Transaction]:
        """Enregistre ensemble les comptes modifiés et les nouvelles transactions.

        Tout est enregistré, ou rien (RG11). Renvoie les transactions avec leur identifiant,
        attribué dans l'ordre de la liste.
        """
