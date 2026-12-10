"""Petits composants Tkinter réutilisés par plusieurs vues."""

import tkinter as tk
from collections.abc import Callable, Sequence
from tkinter import ttk

from kampusbank.ihm.controleurs.presentation import LigneCompte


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
                 hauteur: int = 10) -> None:
        """`colonnes` : {clé: (titre, largeur)}."""
        super().__init__(parent)
        self._arbre = ttk.Treeview(self, columns=list(colonnes), show="headings",
                                   height=hauteur, selectmode="browse")
        for cle, (titre, largeur) in colonnes.items():
            self._arbre.heading(cle, text=titre)
            self._arbre.column(cle, width=largeur, anchor="w")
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
