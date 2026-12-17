from datetime import date
from decimal import Decimal
from typing import Protocol

from kampusbank.domaine.compte_bancaire import CompteBancaire
from kampusbank.domaine.transaction import Transaction
from kampusbank.domaine.user import User


class Statistiques(Protocol):
    """Chiffres clés de la banque, en lecture seule."""

    @property
    def nb_clients(self) -> int:
        """Nombre total de clients."""
        ...

    @property
    def nb_comptes(self) -> int:
        """Nombre total de comptes."""
        ...

    @property
    def total_depots(self) -> Decimal:
        """Somme totale des dépôts."""
        ...


class ServiceAdmin(Protocol):
    """Ce que l'interface attend du service d'administration.

    AdminService le respecte sans en hériter (typage structurel) : le contrôleur
    se développe et se teste sans dépendre de son implémentation.
    """

    def lister_clients(self) -> list[User]:
        """Tous les clients."""
        ...

    def detail_client(self, client_id: int) -> tuple[User, list[CompteBancaire]]:
        """Un client et ses comptes."""
        ...

    def modifier_client(self, client_id: int, nom: str, prenom: str, email: str,
                        telephone: str, adresse: str, date_naissance: date) -> User:
        """Modifie les informations d'un client."""
        ...

    def supprimer_client(self, client_id: int) -> None:
        """Supprime un client."""
        ...

    def rechercher_clients(self, nom: str = "", email: str = "",
                           numero_compte: str = "") -> list[User]:
        """Clients répondant à tous les critères non vides."""
        ...

    def lister_comptes(self) -> list[CompteBancaire]:
        """Tous les comptes bancaires."""
        ...

    def comptes_du_client(self, client_id: int) -> list[CompteBancaire]:
        """Comptes d'un client donné."""
        ...

    def bloquer_compte(self, compte_id: int) -> None:
        """Bloque un compte (RG7)."""
        ...

    def debloquer_compte(self, compte_id: int) -> None:
        """Débloque un compte."""
        ...

    def historique_compte(self, compte_id: int) -> list[Transaction]:
        """Historique des transactions d'un compte."""
        ...

    def annuler_derniere_operation(self, compte_id: int) -> list[Transaction]:
        """Annule la dernière opération d'un compte (RG13)."""
        ...

    def statistiques(self) -> Statistiques:
        """Chiffres clés de la banque."""
        ...
