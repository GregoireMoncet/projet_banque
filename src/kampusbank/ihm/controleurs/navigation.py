from typing import Protocol, runtime_checkable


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

    def afficher_espace_client(self) -> None:
        """Affiche l'espace de l'utilisateur connecté."""
        ...

    def afficher_erreur(self, message: str) -> None:
        """Affiche un message d'erreur."""
        ...

    def afficher_info(self, message: str) -> None:
        """Affiche un message d'information."""
        ...

    def confirmer(self, message: str) -> bool:
        """Pose une question oui/non à l'utilisateur."""
        ...


@runtime_checkable
class NavigateurAdmin(Navigateur, Protocol):
    """Navigateur qui sait aussi afficher l'espace administrateur."""

    def afficher_espace_admin(self) -> None:
        """Affiche l'espace de l'administrateur connecté."""
        ...
