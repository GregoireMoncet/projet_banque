from typing import Protocol

from kampusbank.domaine.user import User


class Navigateur(Protocol):
    """Ce que les contrôleurs peuvent demander à l'interface.

    Implémenté par l'application Tkinter, et par un faux navigateur dans les tests :
    les contrôleurs sont ainsi testables sans ouvrir de fenêtre.
    """

    def afficher_connexion(self) -> None:
        """Affiche l'écran de connexion."""
        ...

    def afficher_inscription(self) -> None:
        """Affiche l'écran d'inscription."""
        ...

    def afficher_tableau_bord(self, utilisateur: User) -> None:
        """Affiche le tableau de bord de l'utilisateur connecté."""
        ...

    def afficher_erreur(self, message: str) -> None:
        """Affiche un message d'erreur."""
        ...

    def afficher_info(self, message: str) -> None:
        """Affiche un message d'information."""
        ...
