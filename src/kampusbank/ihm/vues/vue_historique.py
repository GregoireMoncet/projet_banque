import tkinter as tk
from tkinter import ttk

from kampusbank.ihm.controleurs.controleur_compte import ControleurCompte
from kampusbank.ihm.controleurs.controleur_historique import ControleurHistorique
from kampusbank.ihm.vues.widgets import SelecteurCompte, Tableau

TOUS_LES_TYPES = "Tous les types"


class VueHistorique(ttk.Frame):
    """Onglet « Historique » : transactions filtrables par compte, type et période."""

    def __init__(self, parent: tk.Misc, controleur: ControleurHistorique,
                 comptes: ControleurCompte) -> None:
        super().__init__(parent, padding=15)
        self._controleur = controleur
        self._comptes = comptes

        filtres = ttk.LabelFrame(self, text="Filtres", padding=10)
        filtres.grid(row=0, column=0, sticky="ew", pady=(0, 10))

        ttk.Label(filtres, text="Compte").grid(row=0, column=0, sticky="w", padx=5)
        self._compte = SelecteurCompte(filtres, option_vide="Tous les comptes")
        self._compte.grid(row=0, column=1, columnspan=3, sticky="w", padx=5, pady=3)

        ttk.Label(filtres, text="Type").grid(row=1, column=0, sticky="w", padx=5)
        self._types = controleur.types()  # {code: libellé}
        self._type = ttk.Combobox(filtres, state="readonly", width=20,
                                  values=[TOUS_LES_TYPES, *self._types.values()])
        self._type.current(0)
        self._type.grid(row=1, column=1, sticky="w", padx=5, pady=3)

        self._debut, self._fin = tk.StringVar(), tk.StringVar()
        ttk.Label(filtres, text="Du (JJ/MM/AAAA)").grid(row=2, column=0, sticky="w", padx=5)
        ttk.Entry(filtres, textvariable=self._debut, width=12).grid(
            row=2, column=1, sticky="w", padx=5, pady=3
        )
        ttk.Label(filtres, text="au").grid(row=2, column=2, sticky="w", padx=5)
        ttk.Entry(filtres, textvariable=self._fin, width=12).grid(
            row=2, column=3, sticky="w", padx=5, pady=3
        )

        boutons = ttk.Frame(filtres)
        boutons.grid(row=3, column=0, columnspan=4, sticky="w", pady=(5, 0))
        ttk.Button(boutons, text="Filtrer", command=self.rafraichir).pack(side="left", padx=5)
        ttk.Button(boutons, text="Réinitialiser", command=self._reinitialiser).pack(side="left")

        self._tableau = Tableau(self, {
            "date": ("Date", 120),
            "type": ("Type", 110),
            "compte": ("Compte", 250),
            "montant": ("Montant", 100),
            "libelle": ("Libellé", 160),
        }, hauteur=14)
        self._tableau.grid(row=1, column=0, sticky="nsew")

        self.columnconfigure(0, weight=1)
        self.rowconfigure(1, weight=1)

    def rafraichir(self) -> None:
        """Recharge les comptes du filtre puis l'historique filtré."""
        self._compte.charger(self._comptes.lister())
        index_type = self._type.current()
        type_code = list(self._types)[index_type - 1] if index_type > 0 else None
        lignes = self._controleur.rechercher(
            self._compte.compte_id(), type_code, self._debut.get(), self._fin.get()
        )
        self._tableau.remplir([
            (l.id, (l.date, l.type, l.compte, l.montant, l.libelle)) for l in lignes
        ])

    def _reinitialiser(self) -> None:
        self._compte.current(0)
        self._type.current(0)
        self._debut.set("")
        self._fin.set("")
        self.rafraichir()
