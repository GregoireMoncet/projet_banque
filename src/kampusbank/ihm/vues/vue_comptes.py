import tkinter as tk
from collections.abc import Callable
from tkinter import ttk

from kampusbank.ihm.controleurs.controleur_compte import ControleurCompte
from kampusbank.ihm.controleurs.presentation import LigneCompte
from kampusbank.ihm.vues.widgets import Tableau


class VueComptes(ttk.Frame):
    """Onglet « Mes comptes » : liste, détail, ouverture et suppression."""

    def __init__(self, parent: tk.Misc, controleur: ControleurCompte,
                 apres_modification: Callable[[], None]) -> None:
        super().__init__(parent, padding=15)
        self._controleur = controleur
        self._apres_modification = apres_modification
        self._lignes: dict[int, LigneCompte] = {}

        self._tableau = Tableau(self, {
            "type": ("Type", 170),
            "iban": ("IBAN", 260),
            "solde": ("Solde", 120),
            "statut": ("Statut", 80),
        })
        self._tableau.grid(row=0, column=0, columnspan=2, sticky="nsew")
        self._tableau.lier_selection(self._afficher_detail)

        # Détail du compte sélectionné
        cadre_detail = ttk.LabelFrame(self, text="Détail du compte", padding=10)
        cadre_detail.grid(row=1, column=0, sticky="nsew", pady=(10, 0), padx=(0, 5))
        self._detail: dict[str, tk.StringVar] = {}
        for ligne, (cle, libelle) in enumerate((
            ("type", "Type"), ("iban", "IBAN"), ("solde", "Solde"),
            ("statut", "Statut"), ("date_creation", "Ouvert le"),
        )):
            self._detail[cle] = tk.StringVar(value="—")
            ttk.Label(cadre_detail, text=f"{libelle} :").grid(row=ligne, column=0, sticky="w")
            ttk.Label(cadre_detail, textvariable=self._detail[cle]).grid(
                row=ligne, column=1, sticky="w", padx=10
            )
        ttk.Button(cadre_detail, text="Supprimer ce compte", command=self._supprimer).grid(
            row=5, column=0, columnspan=2, sticky="w", pady=(10, 0)
        )

        # Ouverture d'un compte : la liste des types vient du contrôleur (EC2)
        cadre_ouverture = ttk.LabelFrame(self, text="Ouvrir un compte", padding=10)
        cadre_ouverture.grid(row=1, column=1, sticky="nsew", pady=(10, 0), padx=(5, 0))
        self._types = controleur.types_disponibles()  # {code: libellé}
        self._choix_type = ttk.Combobox(cadre_ouverture, state="readonly", width=25,
                                        values=list(self._types.values()))
        self._choix_type.current(0)
        self._choix_type.grid(row=0, column=0, sticky="w")
        ttk.Button(cadre_ouverture, text="Ouvrir", command=self._ouvrir).grid(
            row=1, column=0, sticky="w", pady=(10, 0)
        )

        self.columnconfigure(0, weight=1)
        self.columnconfigure(1, weight=1)
        self.rowconfigure(0, weight=1)

    def rafraichir(self) -> None:
        """Recharge la liste des comptes."""
        selection = self._tableau.selection()
        self._lignes = {ligne.id: ligne for ligne in self._controleur.lister()}
        self._tableau.remplir([
            (l.id, (l.type, l.iban, l.solde, l.statut)) for l in self._lignes.values()
        ])
        if selection is not None:
            self._tableau.selectionner(selection)
        self._afficher_detail()

    def _afficher_detail(self) -> None:
        ligne = self._lignes.get(self._tableau.selection() or 0)
        for cle, variable in self._detail.items():
            variable.set(getattr(ligne, cle) if ligne else "—")

    def _ouvrir(self) -> None:
        code = list(self._types)[self._choix_type.current()]
        if self._controleur.ouvrir(code):
            self._apres_modification()

    def _supprimer(self) -> None:
        if self._controleur.supprimer(self._tableau.selection()):
            self._apres_modification()
