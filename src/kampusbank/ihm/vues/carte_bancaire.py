import tkinter as tk
from math import cos, pi, sin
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
            ("statut", 320, 18, "ne", theme.TEXTE, theme.GRIS_CLAIR),
            ("solde", 20, 114, "w", theme.CHIFFRE, theme.PAPIER),
            ("iban", 20, 160, "sw", theme.CODE, theme.PAPIER),
            ("date_creation", 20, 186, "sw", theme.TEXTE, theme.GRIS_CLAIR),
        )
        self._arrondir_coins(18 * zoom)
        self._dessiner_puce(20 * zoom, 50 * zoom, zoom)
        self._dessiner_sans_contact(76 * zoom, 64.5 * zoom, zoom)
        self._textes = {
            champ: self.create_text(x * zoom, y * zoom, anchor=ancre, font=police, fill=couleur)
            for champ, x, y, ancre, police, couleur in textes
        }

    def _arrondir_coins(self, rayon: float) -> None:
        """Masque les quatre coins avec la couleur du fond, par-dessus le relief."""
        largeur, hauteur = int(self["width"]), int(self["height"])
        angles = [pi / 2 * n / 16 for n in range(17)]
        for coin_x, sens_x in ((0, 1), (largeur, -1)):
            for coin_y, sens_y in ((0, 1), (hauteur, -1)):
                arc = [(coin_x + sens_x * rayon * (1 - cos(a)),
                        coin_y + sens_y * rayon * (1 - sin(a))) for a in angles]
                # On déborde d'un pixel pour ne laisser aucun liseré au bord du canvas
                dehors = (coin_x - sens_x, coin_y - sens_y)
                self.create_polygon((dehors[0], arc[0][1]), *arc, (arc[-1][0], dehors[1]), dehors,
                                    fill=theme.CARTE, outline="")
                self.create_line(*arc, fill=theme.GRIS_CLAIR)  # adoucit l'escalier des pixels

    def _dessiner_puce(self, x: float, y: float, zoom: float) -> None:
        l, h, r = 40 * zoom, 29 * zoom, 6 * zoom
        droite, bas = x + l, y + h
        contour = [(x + r, y), (droite - r, y), (droite, y), (droite, y + r),
                   (droite, bas - r), (droite, bas), (droite - r, bas), (x + r, bas),
                   (x, bas), (x, bas - r), (x, y + r), (x, y)]
        self.create_polygon(*contour, smooth=True, fill=theme.OR, outline="")
        for part in (0.35, 0.65):
            self.create_line(x, y + h * part, droite, y + h * part, fill=theme.ENCRE)
        self.create_rectangle(x + l * 0.32, y + h * 0.2, x + l * 0.68, y + h * 0.8,
                              fill=theme.OR, outline=theme.ENCRE)

    def _dessiner_sans_contact(self, x: float, y: float, zoom: float) -> None:
        for rayon in (5 * zoom, 10 * zoom, 15 * zoom):
            self.create_arc(x - rayon, y - rayon, x + rayon, y + rayon, start=-40, extent=80,
                            style="arc", outline=theme.PAPIER, width=1.6 * zoom)

    def afficher(self, ligne: LigneCompte | None) -> None:
        """Affiche un compte, ou une carte vide s'il n'y en a pas."""
        for champ, item in self._textes.items():
            self.itemconfigure(item, text=getattr(ligne, champ) if ligne else "")
        if ligne is None:
            self.itemconfigure(self._textes["type"], text="Aucun compte")
        else:
            self.itemconfigure(self._textes["date_creation"],
                               text=f"Ouvert le {ligne.date_creation}")
