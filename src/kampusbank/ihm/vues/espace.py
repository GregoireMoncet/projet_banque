import tkinter as tk
from collections.abc import Callable
from tkinter import ttk

from kampusbank.ihm.vues import theme
from kampusbank.ihm.vues.widgets import Page


class Espace(tk.Frame):
    """Cadre commun aux espaces client et administrateur : menu en haut, pages dessous."""

    def __init__(self, parent: tk.Misc, deconnecter: Callable[[], None]) -> None:
        super().__init__(parent, background=theme.PAPIER)
        self._pages: list[Page] = []
        self._boutons: list[ttk.Button] = []
        self.utilisateur = tk.StringVar()

        entete = tk.Frame(self, background=theme.ENCRE, padx="24p", pady="9p")
        entete.pack(fill="x")
        for texte, police in (("Kampus", theme.LOGO_SERIF), ("BANK", theme.LOGO_SANS)):
            tk.Label(entete, text=texte, font=police, background=theme.ENCRE,
                     foreground=theme.PAPIER, padx=0, borderwidth=0).pack(side="left")
        ttk.Button(entete, text="Se déconnecter", style="Menu.TButton",
                   command=deconnecter).pack(side="right")
        tk.Label(entete, textvariable=self.utilisateur, font=theme.TEXTE,
                 background=theme.ENCRE, foreground=theme.GRIS_CLAIR).pack(side="right", padx="9p")
        self._menu = tk.Frame(entete, background=theme.ENCRE)
        self._menu.pack(side="left", padx="24p")

        self.contenu = tk.Frame(self, background=theme.PAPIER)
        self.contenu.pack(fill="both", expand=True)

    def ajouter(self, titre: str, page: Page) -> None:
        """Ajoute une page (créée dans `contenu`) ; la première ajoutée est affichée."""
        numero = len(self._pages)
        bouton = ttk.Button(self._menu, text=titre, style="Menu.TButton",
                            command=lambda: self.montrer(numero))
        bouton.pack(side="left", padx=(0, "3p"))
        self._pages.append(page)
        self._boutons.append(bouton)
        if numero == 0:
            self.montrer(0)

    def montrer(self, numero: int) -> None:
        """Affiche une page et la signale dans le menu."""
        for n, (page, bouton) in enumerate(zip(self._pages, self._boutons, strict=True)):
            bouton.configure(style="MenuActif.TButton" if n == numero else "Menu.TButton")
            if n == numero:
                page.pack(fill="both", expand=True)
            else:
                page.pack_forget()

    def rafraichir(self) -> None:
        """Recharge toutes les pages."""
        for page in self._pages:
            page.rafraichir()
