import time
import tkinter as tk

from kampusbank.ihm.vues import theme
from kampusbank.ihm.vues.relief import Relief, adoucir, courbes_de_niveau


class FondTopo(tk.Canvas):
    """Canvas dont le fond est une carte topographique animée.

    Les widgets placés dedans (grid, place) laissent voir le fond autour d'eux. Tous
    les fonds partagent le même relief : il reste continu quand on change d'écran.
    L'animation s'arrête quand la fenêtre n'est pas au premier plan.
    """

    PERIODE_MS = 130
    VITESSE = 0.03  # dérive du relief par seconde
    CASES_MAX = 1400  # au-delà, la grille s'élargit pour garder le même temps de calcul
    NIVEAUX = tuple(-0.5 + 0.09 * n for n in range(12))
    _relief = Relief()

    def __init__(self, parent: tk.Misc, sombre: bool = False, anime: bool = True) -> None:
        super().__init__(parent, highlightthickness=0, borderwidth=0,
                         background=theme.ENCRE if sombre else theme.PAPIER)
        self._trait = theme.RELIEF_SOMBRE if sombre else theme.RELIEF_CLAIR
        self._anime = anime
        self._echelle = theme.echelle(self)
        self._minuterie: str | None = None
        self.bind("<Configure>", lambda _e: self._dessiner())
        if anime:
            self._minuterie = self.after(self.PERIODE_MS, self._animer)

    def destroy(self) -> None:
        """Arrête l'animation avant de détruire le canvas."""
        if self._minuterie is not None:
            self.after_cancel(self._minuterie)
            self._minuterie = None
        super().destroy()

    def _animer(self) -> None:
        if self.winfo_viewable() and self.tk.call("focus"):
            self._dessiner()
        self._minuterie = self.after(self.PERIODE_MS, self._animer)

    def _dessiner(self) -> None:
        largeur = self.winfo_width() / self._echelle
        hauteur = self.winfo_height() / self._echelle
        pas = max(26.0, (largeur * hauteur / self.CASES_MAX) ** 0.5)
        colonnes, lignes = int(largeur / pas) + 2, int(hauteur / pas) + 2
        temps = time.monotonic() * self.VITESSE if self._anime else 0.0
        altitudes = self._relief.altitudes(colonnes, lignes, pas, temps)
        unite = pas * self._echelle
        self.delete("relief")
        for courbe in courbes_de_niveau(altitudes, colonnes, self.NIVEAUX):
            self.create_line([c * unite for point in adoucir(courbe) for c in point],
                             fill=self._trait, smooth=True, splinesteps=4, tags="relief")
        self.tag_lower("relief")
