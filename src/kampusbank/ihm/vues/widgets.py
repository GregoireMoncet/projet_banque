"""Petits composants Tkinter réutilisés par plusieurs vues."""

import tkinter as tk
from collections.abc import Callable, Collection, Sequence
from tkinter import ttk
from typing import Literal

from kampusbank.ihm.controleurs.presentation import LigneCompte
from kampusbank.ihm.vues import theme
from kampusbank.ihm.vues.fond_topo import FondTopo

MARGE = "24p"


class Page(FondTopo):
    """Page d'un espace : un grand titre sur le fond topographique, puis des cartes.

    Les cartes se placent avec grid, à partir de la ligne 1.
    """

    def __init__(self, parent: tk.Misc, titre: str) -> None:
        super().__init__(parent)
        self.create_text(self.winfo_fpixels(MARGE), self.winfo_fpixels("16p"), text=titre,
                         anchor="nw", font=theme.TITRE, fill=theme.ENCRE)
        self.rowconfigure(0, minsize="76p")

    def rafraichir(self) -> None:
        """Recharge les données affichées ; à redéfinir si la page en a."""


class Carte(ttk.Frame):
    """Bloc opaque avec une bordure fine et un titre ; le contenu va dans `corps`."""

    def __init__(self, parent: tk.Misc, titre: str = "") -> None:
        super().__init__(parent, style="Carte.TFrame", padding="16p 12p")
        if titre:
            ttk.Label(self, text=titre, style="Titre.TLabel").pack(anchor="w", pady=(0, "6p"))
        self.corps = ttk.Frame(self)
        self.corps.pack(fill="both", expand=True)


def empiler(libelle: str, widget: tk.Widget, ligne: int, colonne: int = 0,
            etendue: int = 1) -> None:
    """Place un widget dans une grille, avec son libellé juste au-dessus."""
    marge = (0 if colonne == 0 else "10p", 0)
    ttk.Label(widget.master, text=libelle, style="Discret.TLabel").grid(
        row=ligne, column=colonne, columnspan=etendue, sticky="w", padx=marge, pady=("6p", "2p")
    )
    widget.grid(row=ligne + 1, column=colonne, columnspan=etendue, sticky="ew", padx=marge)


class SelecteurCompte(ttk.Combobox):
    """Liste déroulante des comptes ; renvoie l'id du compte choisi.

    `option_vide` ajoute un premier choix qui vaut None (ex. « Tous les comptes »).
    """

    def __init__(self, parent: tk.Misc, option_vide: str | None = None, width: int = 55) -> None:
        super().__init__(parent, state="readonly", width=width)
        self._option_vide = option_vide
        self._lignes: list[LigneCompte] = []

    def charger(self, lignes: Sequence[LigneCompte]) -> None:
        """Remplit la liste en gardant si possible le compte déjà choisi."""
        precedent = self.compte_id()
        self._lignes = list(lignes)
        valeurs = [ligne.intitule for ligne in self._lignes]
        if self._option_vide is not None:
            valeurs.insert(0, self._option_vide)
        self["values"] = valeurs
        ids = [ligne.id for ligne in self._lignes]
        if precedent in ids:
            self.current(ids.index(precedent) + (1 if self._option_vide is not None else 0))
        elif valeurs:
            self.current(0)
        else:
            self.set("")

    def compte_id(self) -> int | None:
        """Identifiant du compte choisi, ou None."""
        index = self.current()
        if self._option_vide is not None:
            index -= 1
        if 0 <= index < len(self._lignes):
            return self._lignes[index].id
        return None


class Tableau(ttk.Frame):
    """Treeview avec barre de défilement ; chaque ligne est identifiée par un id."""

    def __init__(self, parent: tk.Misc, colonnes: dict[str, tuple[str, int]],
                 hauteur: int = 10, a_droite: Collection[str] = ()) -> None:
        """`colonnes` : {clé: (titre, largeur)} ; `a_droite` : clés alignées à droite."""
        super().__init__(parent)
        self._arbre = ttk.Treeview(self, columns=list(colonnes), show="headings",
                                   height=hauteur, selectmode="browse")
        for cle, (titre, largeur) in colonnes.items():
            cote: Literal["e", "w"] = "e" if cle in a_droite else "w"
            self._arbre.heading(cle, text=titre, anchor=cote)
            self._arbre.column(cle, width=round(largeur * theme.echelle(self)), anchor=cote)
        defilement = ttk.Scrollbar(self, orient="vertical", command=self._arbre.yview)
        self._arbre.configure(yscrollcommand=defilement.set)
        self._arbre.pack(side="left", fill="both", expand=True)
        defilement.pack(side="right", fill="y")

    def remplir(self, lignes: Sequence[tuple[int, Sequence[str]]]) -> None:
        """Remplace le contenu ; chaque ligne est (id, valeurs des colonnes)."""
        self._arbre.delete(*self._arbre.get_children())
        for identifiant, valeurs in lignes:
            self._arbre.insert("", "end", iid=str(identifiant), values=list(valeurs))

    def selection(self) -> int | None:
        """Identifiant de la ligne sélectionnée, ou None."""
        choix = self._arbre.selection()
        return int(choix[0]) if choix else None

    def selectionner(self, identifiant: int) -> None:
        """Sélectionne une ligne si elle existe."""
        if self._arbre.exists(str(identifiant)):
            self._arbre.selection_set(str(identifiant))

    def lier_selection(self, action: Callable[[], object]) -> None:
        """Appelle `action()` quand la sélection change."""
        self._arbre.bind("<<TreeviewSelect>>", lambda _e: action())


def champ(parent: tk.Misc, ligne: int, libelle: str, variable: tk.StringVar,
          largeur: int = 30, masque: bool = False, colonne: int = 0) -> ttk.Entry:
    """Ajoute un libellé et une zone de saisie sur une ligne d'une grille."""
    ttk.Label(parent, text=libelle).grid(row=ligne, column=colonne, sticky="w", padx=5, pady=3)
    entree = ttk.Entry(parent, textvariable=variable, width=largeur, show="•" if masque else "")
    entree.grid(row=ligne, column=colonne + 1, sticky="w", padx=5, pady=3)
    return entree
