import tkinter as tk
from typing import Literal

from kampusbank.ihm.controleurs.presentation import LigneCompte
from kampusbank.ihm.vues import theme
from kampusbank.ihm.vues.fond_topo import FondTopo


class CarteBancaire(FondTopo):
    """Détail d'un compte, dessiné comme une carte bancaire noire."""

    LARGEUR, HAUTEUR = 340, 204  # à 96 points par pouce

    def __init__(self, parent: tk.Misc) -> None:
        super().__init__(parent, sombre=True, anime=False)
        zoom = theme.echelle(self)
        self.configure(width=round(self.LARGEUR * zoom), height=round(self.HAUTEUR * zoom))
        textes: tuple[tuple[str, int, int, Literal["nw", "ne", "w", "sw"], str, str], ...] = (
            # (champ affiché, x, y, ancre, police, couleur)
            ("type", 20, 18, "nw", theme.TEXTE_GRAS, theme.PAPIER),
            ("statut", 320, 18, "ne", theme.CODE, theme.GRIS_CLAIR),
            ("solde", 20, 98, "w", theme.CHIFFRE, theme.PAPIER),
            ("iban", 20, 160, "sw", theme.CODE, theme.PAPIER),
            ("date_creation", 20, 186, "sw", theme.CODE, theme.GRIS_CLAIR),
        )
        self._textes = {
            champ: self.create_text(x * zoom, y * zoom, anchor=ancre, font=police, fill=couleur)
            for champ, x, y, ancre, police, couleur in textes
        }

    def afficher(self, ligne: LigneCompte | None) -> None:
        """Affiche un compte, ou une carte vide s'il n'y en a pas."""
        for champ, item in self._textes.items():
            self.itemconfigure(item, text=getattr(ligne, champ) if ligne else "")
        if ligne is None:
            self.itemconfigure(self._textes["type"], text="Aucun compte")
        else:
            self.itemconfigure(self._textes["date_creation"],
                               text=f"Ouvert le {ligne.date_creation}")
