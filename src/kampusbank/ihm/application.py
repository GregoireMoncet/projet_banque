import tkinter as tk
from tkinter import messagebox, ttk

from kampusbank.ihm.controleurs.ensemble import Controleurs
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
        self._controleurs: Controleurs | None = None
        self._vue: ttk.Frame | None = None

    def brancher(self, controleurs: Controleurs) -> None:
        """Relie les contrôleurs à la fenêtre (appelé par l'assemblage)."""
        self._controleurs = controleurs

    # ----- Navigateur -----

    def afficher_connexion(self) -> None:
        """Affiche l'écran de connexion."""
        self._remplacer_vue(VueConnexion(self, self._ctrl().auth), plein_ecran=False)
        self.geometry("")  # la fenêtre reprend la taille de son contenu

    def afficher_inscription(self) -> None:
        """Affiche l'écran d'inscription."""
        self._remplacer_vue(VueInscription(self, self._ctrl().auth), plein_ecran=False)
        self.geometry("")

    def afficher_espace_client(self) -> None:
        """Affiche l'espace de l'utilisateur connecté."""
        self._remplacer_vue(VueTableauBord(self, self._ctrl()), plein_ecran=True)
        self.geometry("900x680")

    def afficher_erreur(self, message: str) -> None:
        """Affiche une boîte de dialogue d'erreur."""
        messagebox.showerror("Erreur", message, parent=self)

    def afficher_info(self, message: str) -> None:
        """Affiche une boîte de dialogue d'information."""
        messagebox.showinfo("KampusBank", message, parent=self)

    def confirmer(self, message: str) -> bool:
        """Pose une question oui/non."""
        return messagebox.askyesno("Confirmation", message, parent=self)

    # ----- interne -----

    def _ctrl(self) -> Controleurs:
        if self._controleurs is None:
            raise RuntimeError("Contrôleurs non branchés : appeler brancher() d'abord")
        return self._controleurs

    def _remplacer_vue(self, vue: ttk.Frame, plein_ecran: bool) -> None:
        if self._vue is not None:
            self._vue.destroy()
        self._vue = vue
        if plein_ecran:
            vue.pack(fill="both", expand=True)
        else:
            vue.pack(expand=True)
