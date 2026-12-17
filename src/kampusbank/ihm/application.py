import tkinter as tk
from tkinter import messagebox

from kampusbank.ihm.controleurs.ensemble import Controleurs
from kampusbank.ihm.vues import theme
from kampusbank.ihm.vues.notification import Notification
from kampusbank.ihm.vues.vue_admin import VueAdmin
from kampusbank.ihm.vues.vue_connexion import VueConnexion
from kampusbank.ihm.vues.vue_inscription import VueInscription
from kampusbank.ihm.vues.vue_tableau_bord import VueTableauBord


class Application(tk.Tk):
    """Fenêtre principale : affiche un écran à la fois (implémente Navigateur)."""

    def __init__(self, titre: str = "KampusBank") -> None:
        theme.activer_haute_resolution()
        super().__init__()
        self.title(titre)
        self._polices = theme.installer(self)
        self.configure(background=theme.PAPIER)
        self._dimensionner(largeur=1180, hauteur=760)
        self._controleurs: Controleurs | None = None
        self._vue: tk.Widget | None = None
        self._notification: Notification | None = None

    def brancher(self, controleurs: Controleurs) -> None:
        """Relie les contrôleurs à la fenêtre (appelé par l'assemblage)."""
        self._controleurs = controleurs

    # ----- Navigateur -----

    def afficher_connexion(self) -> None:
        """Affiche l'écran de connexion."""
        self._remplacer_vue(VueConnexion(self, self._ctrl().auth))

    def afficher_inscription(self) -> None:
        """Affiche l'écran d'inscription."""
        self._remplacer_vue(VueInscription(self, self._ctrl().auth))

    def afficher_espace_client(self) -> None:
        """Affiche l'espace de l'utilisateur connecté."""
        self._remplacer_vue(VueTableauBord(self, self._ctrl()))

    def afficher_espace_admin(self) -> None:
        """Affiche l'espace administrateur (l'espace client s'il n'est pas branché)."""
        controleurs = self._ctrl()
        if controleurs.admin is None:
            self.afficher_espace_client()
        else:
            self._remplacer_vue(VueAdmin(self, controleurs.admin, controleurs.auth))

    def afficher_erreur(self, message: str) -> None:
        """Affiche un message d'erreur en bas de la fenêtre."""
        self._notifier(message, erreur=True)

    def afficher_info(self, message: str) -> None:
        """Affiche un message d'information en bas de la fenêtre."""
        self._notifier(message, erreur=False)

    def confirmer(self, message: str) -> bool:
        """Pose une question oui/non."""
        return messagebox.askyesno("Confirmation", message, parent=self)

    # ----- interne -----

    def _ctrl(self) -> Controleurs:
        if self._controleurs is None:
            raise RuntimeError("Contrôleurs non branchés : appeler brancher() d'abord")
        return self._controleurs

    def _notifier(self, message: str, erreur: bool) -> None:
        if self._notification is not None and self._notification.winfo_exists():
            self._notification.destroy()
        self._notification = Notification(self, message, erreur)

    def _dimensionner(self, largeur: int, hauteur: int) -> None:
        """Centre la fenêtre, à l'échelle de l'écran et sans en dépasser."""
        zoom = theme.echelle(self)
        ecran_l, ecran_h = self.winfo_screenwidth(), self.winfo_screenheight()
        l_px, h_px = min(round(largeur * zoom), ecran_l), min(round(hauteur * zoom), ecran_h - 90)
        self.geometry(f"{l_px}x{h_px}+{(ecran_l - l_px) // 2}+{(ecran_h - 90 - h_px) // 2}")
        self.minsize(min(round(1080 * zoom), l_px), min(round(660 * zoom), h_px))

    def _remplacer_vue(self, vue: tk.Widget) -> None:
        if self._vue is not None:
            self._vue.destroy()
        self._vue = vue
        vue.pack(fill="both", expand=True)
        if self._notification is not None and self._notification.winfo_exists():
            self._notification.lift()  # un message survit au changement d'écran
