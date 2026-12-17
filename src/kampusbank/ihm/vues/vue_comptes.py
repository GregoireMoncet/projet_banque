import tkinter as tk
from collections.abc import Callable
from tkinter import ttk

from kampusbank.ihm.controleurs.controleur_compte import ControleurCompte
from kampusbank.ihm.controleurs.presentation import LigneCompte
from kampusbank.ihm.vues import theme
from kampusbank.ihm.vues.carte_bancaire import CarteBancaire
from kampusbank.ihm.vues.widgets import MARGE, Carte, Page, Tableau


class VueComptes(Page):
    """Page « Mes comptes » : liste, détail, ouverture et suppression."""

    def __init__(self, parent: tk.Misc, controleur: ControleurCompte,
                 apres_modification: Callable[[], None]) -> None:
        super().__init__(parent, "Mes comptes")
        self._controleur = controleur
        self._apres_modification = apres_modification
        self._lignes: dict[int, LigneCompte] = {}

        self.create_text(0, 0, anchor="se", tags="total", font=theme.CHIFFRE,
                         fill=theme.ENCRE)
        self.create_text(0, 0, anchor="ne", tags="total_libelle", font=theme.TEXTE,
                         fill=theme.GRIS, text="Solde total")
        self.bind("<Configure>", lambda _e: self._placer_total(), add="+")

        liste = Carte(self)
        liste.grid(row=1, column=0, sticky="nsew", padx=MARGE, pady=(0, MARGE))
        self._tableau = Tableau(liste.corps, {
            "type": ("Type", 170),
            "iban": ("IBAN", 290),
            "statut": ("Statut", 70),
            "solde": ("Solde", 110),
        }, a_droite={"solde"})
        self._tableau.pack(fill="both", expand=True)
        self._tableau.lier_selection(self._afficher_detail)

        # Détail du compte sélectionné
        cote = Carte(self)
        cote.grid(row=1, column=1, sticky="n", padx=(0, MARGE))
        self._carte = CarteBancaire(cote.corps)
        self._carte.pack()
        ttk.Button(cote.corps, text="Copier l'IBAN", style="Secondaire.TButton",
                   command=self._copier_iban).pack(fill="x", pady=("9p", "4p"))
        ttk.Button(cote.corps, text="Supprimer ce compte", style="Secondaire.TButton",
                   command=self._supprimer).pack(fill="x")

        # Ouverture d'un compte : la liste des types vient du contrôleur (EC2)
        ttk.Label(cote.corps, text="Ouvrir un compte", style="Titre.TLabel").pack(
            anchor="w", pady=("18p", "6p")
        )
        self._types = controleur.types_disponibles()  # {code: libellé}
        self._choix_type = ttk.Combobox(cote.corps, state="readonly",
                                        values=list(self._types.values()))
        self._choix_type.current(0)
        self._choix_type.pack(fill="x")
        ttk.Button(cote.corps, text="Ouvrir", command=self._ouvrir).pack(fill="x", pady=("6p", 0))

        self.columnconfigure(0, weight=1)
        self.rowconfigure(1, weight=1)

    def rafraichir(self) -> None:
        """Recharge la liste des comptes."""
        selection = self._tableau.selection()
        self._lignes = {ligne.id: ligne for ligne in self._controleur.lister()}
        self._tableau.remplir([
            (c.id, (c.type, c.iban, c.statut, c.solde)) for c in self._lignes.values()
        ])
        if selection in self._lignes:
            self._tableau.selectionner(selection)
        elif self._lignes:
            self._tableau.selectionner(next(iter(self._lignes)))
        self._afficher_detail()
        self.itemconfigure("total", text=self._controleur.solde_total())

    def _placer_total(self) -> None:
        droite = self.winfo_width() - self.winfo_fpixels(MARGE)
        self.coords("total_libelle", droite, self.winfo_fpixels("12p"))
        self.coords("total", droite, self.winfo_fpixels("62p"))

    def _afficher_detail(self) -> None:
        self._carte.afficher(self._lignes.get(self._tableau.selection() or 0))

    def _copier_iban(self) -> None:
        ligne = self._lignes.get(self._tableau.selection() or 0)
        if ligne is not None:
            self.clipboard_clear()
            self.clipboard_append(ligne.iban)

    def _ouvrir(self) -> None:
        code = list(self._types)[self._choix_type.current()]
        if self._controleur.ouvrir(code):
            self._apres_modification()

    def _supprimer(self) -> None:
        if self._controleur.supprimer(self._tableau.selection()):
            self._apres_modification()
