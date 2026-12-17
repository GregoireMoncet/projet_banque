import tkinter as tk
from tkinter import ttk

from kampusbank.ihm.controleurs.controleur_compte import ControleurCompte
from kampusbank.ihm.controleurs.controleur_historique import ControleurHistorique
from kampusbank.ihm.vues.widgets import (
    MARGE,
    Carte,
    Page,
    SelecteurCompte,
    Tableau,
    empiler,
)

TOUS_LES_TYPES = "Tous les types"


class VueHistorique(Page):
    """Page « Historique » : transactions filtrables par compte, type et période."""

    def __init__(self, parent: tk.Misc, controleur: ControleurHistorique,
                 comptes: ControleurCompte) -> None:
        super().__init__(parent, "Historique")
        self._controleur = controleur
        self._comptes = comptes

        filtres = Carte(self)
        filtres.grid(row=1, column=0, sticky="ew", padx=MARGE, pady=(0, "12p"))
        zone = filtres.corps
        self._compte = SelecteurCompte(zone, option_vide="Tous les comptes", width=30)
        self._types = controleur.types()  # {code: libellé}
        self._type = ttk.Combobox(zone, state="readonly", width=14,
                                  values=[TOUS_LES_TYPES, *self._types.values()])
        self._type.current(0)
        self._debut, self._fin = tk.StringVar(), tk.StringVar()
        empiler("Compte", self._compte, 0)
        empiler("Type", self._type, 0, colonne=1)
        empiler("Du (JJ/MM/AAAA)", ttk.Entry(zone, textvariable=self._debut, width=13), 0,
                colonne=2)
        empiler("Au", ttk.Entry(zone, textvariable=self._fin, width=13), 0, colonne=3)
        ttk.Button(zone, text="Filtrer", command=self.rafraichir).grid(
            row=1, column=4, padx=("10p", "4p")
        )
        ttk.Button(zone, text="Réinitialiser", style="Secondaire.TButton",
                   command=self._reinitialiser).grid(row=1, column=5)
        zone.columnconfigure(0, weight=1)

        liste = Carte(self)
        liste.grid(row=2, column=0, sticky="nsew", padx=MARGE, pady=(0, MARGE))
        self._tableau = Tableau(liste.corps, {
            "date": ("Date", 140),
            "type": ("Type", 120),
            "compte": ("Compte", 290),
            "libelle": ("Libellé", 220),
            "montant": ("Montant", 120),
        }, a_droite={"montant"})
        self._tableau.pack(fill="both", expand=True)

        self.columnconfigure(0, weight=1)
        self.rowconfigure(2, weight=1)

    def rafraichir(self) -> None:
        """Recharge les comptes du filtre puis l'historique filtré."""
        self._compte.charger(self._comptes.lister())
        index_type = self._type.current()
        type_code = list(self._types)[index_type - 1] if index_type > 0 else None
        lignes = self._controleur.rechercher(
            self._compte.compte_id(), type_code, self._debut.get(), self._fin.get()
        )
        self._tableau.remplir([
            (l.id, (l.date, l.type, l.compte, l.libelle, l.montant)) for l in lignes
        ])

    def _reinitialiser(self) -> None:
        self._compte.current(0)
        self._type.current(0)
        self._debut.set("")
        self._fin.set("")
        self.rafraichir()
