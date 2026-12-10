import tkinter as tk
from tkinter import messagebox, ttk

from kampusbank.domaine.user import User
from kampusbank.ihm.controleurs.controleur_auth import ControleurAuth
from kampusbank.ihm.vues.vue_connexion import VueConnexion
from kampusbank.ihm.vues.vue_inscription import VueInscription
from kampusbank.ihm.vues.vue_tableau_bord import VueTableauBord


class Application(tk.Tk):
    """Fenêtre principale : affiche un écran à la fois (implémente Navigateur)."""

    def __init__(self, titre: str = "KampusBank") -> None:
        super().__init__()
        self.title(titre)
        self.minsize(480, 420)
        ttk.Style(self).configure("Titre.TLabel", font=("Segoe UI", 18, "bold"))
        self._controleur_auth: ControleurAuth | None = None
        self._vue: ttk.Frame | None = None

    def brancher(self, controleur_auth: ControleurAuth) -> None:
        """Relie les contrôleurs à la fenêtre (appelé par l'assemblage)."""
        self._controleur_auth = controleur_auth

    # ----- Navigateur -----

    def afficher_connexion(self) -> None:
        """Affiche l'écran de connexion."""
        self._remplacer_vue(VueConnexion(self, self._auth()))

    def afficher_inscription(self) -> None:
        """Affiche l'écran d'inscription."""
        self._remplacer_vue(VueInscription(self, self._auth()))

    def afficher_tableau_bord(self, utilisateur: User) -> None:
        """Affiche le tableau de bord de l'utilisateur connecté."""
        self._remplacer_vue(VueTableauBord(self, self._auth(), utilisateur))

    def afficher_erreur(self, message: str) -> None:
        """Affiche une boîte de dialogue d'erreur."""
        messagebox.showerror("Erreur", message, parent=self)

    def afficher_info(self, message: str) -> None:
        """Affiche une boîte de dialogue d'information."""
        messagebox.showinfo("KampusBank", message, parent=self)

    # ----- interne -----

    def _auth(self) -> ControleurAuth:
        if self._controleur_auth is None:
            raise RuntimeError("Contrôleur non branché : appeler brancher() d'abord")
        return self._controleur_auth

    def _remplacer_vue(self, vue: ttk.Frame) -> None:
        if self._vue is not None:
            self._vue.destroy()
        self._vue = vue
        vue.pack(expand=True)
