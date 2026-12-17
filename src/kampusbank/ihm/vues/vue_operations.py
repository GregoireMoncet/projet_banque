import tkinter as tk
from collections.abc import Callable
from tkinter import ttk

from kampusbank.ihm.controleurs.controleur_compte import ControleurCompte
from kampusbank.ihm.controleurs.controleur_operation import ControleurOperation
from kampusbank.ihm.vues.widgets import MARGE, Carte, Page, SelecteurCompte, empiler


class VueOperations(Page):
    """Page « Opérations » : dépôt, retrait et virement.

    Aucune vérification ici : les saisies (texte) sont transmises au contrôleur.
    """

    def __init__(self, parent: tk.Misc, controleur: ControleurOperation,
                 comptes: ControleurCompte, apres_modification: Callable[[], None]) -> None:
        super().__init__(parent, "Opérations")
        self._controleur = controleur
        self._comptes = comptes
        self._apres_modification = apres_modification

        # ----- Dépôt -----
        carte = Carte(self, "Dépôt")
        carte.grid(row=1, column=0, sticky="new", padx=MARGE, pady=(0, "12p"))
        self._depot_compte = SelecteurCompte(carte.corps)
        empiler("Compte à créditer", self._depot_compte, 0, etendue=2)
        self._depot_montant, self._depot_libelle = self._montant_et_libelle(carte.corps, 2)
        self._bouton(carte.corps, 4, "Déposer", self._deposer)

        # ----- Retrait -----
        carte = Carte(self, "Retrait")
        carte.grid(row=2, column=0, sticky="new", padx=MARGE, pady=(0, MARGE))
        self._retrait_compte = SelecteurCompte(carte.corps)
        empiler("Compte à débiter", self._retrait_compte, 0, etendue=2)
        self._retrait_montant, self._retrait_libelle = self._montant_et_libelle(carte.corps, 2)
        self._bouton(carte.corps, 4, "Retirer", self._retirer)

        # ----- Virement -----
        carte = Carte(self, "Virement")
        carte.grid(row=1, column=1, rowspan=2, sticky="new", padx=(0, MARGE))
        self._virement_source = SelecteurCompte(carte.corps)
        empiler("Compte à débiter", self._virement_source, 0, etendue=2)
        # Liste modifiable : on choisit un de ses comptes ou on saisit un autre IBAN
        self._virement_iban = ttk.Combobox(carte.corps)
        empiler("IBAN du destinataire", self._virement_iban, 2, etendue=2)
        self._virement_montant, self._virement_libelle = self._montant_et_libelle(carte.corps, 4)
        self._bouton(carte.corps, 6, "Virer", self._virer)

        self.columnconfigure((0, 1), weight=1, uniform="cartes")
        self.rowconfigure(2, weight=1)

    def rafraichir(self) -> None:
        """Recharge les listes de comptes."""
        lignes = self._comptes.lister()
        for selecteur in (self._depot_compte, self._retrait_compte, self._virement_source):
            selecteur.charger(lignes)
        self._virement_iban["values"] = [ligne.iban for ligne in lignes]

    @staticmethod
    def _montant_et_libelle(parent: ttk.Frame, ligne: int) -> tuple[tk.StringVar, tk.StringVar]:
        montant, libelle = tk.StringVar(), tk.StringVar()
        empiler("Montant (€)", ttk.Entry(parent, textvariable=montant, width=12), ligne)
        empiler("Libellé (facultatif)", ttk.Entry(parent, textvariable=libelle), ligne, colonne=1)
        parent.columnconfigure(1, weight=1)
        return montant, libelle

    @staticmethod
    def _bouton(parent: ttk.Frame, ligne: int, texte: str, action: Callable[[], None]) -> None:
        ttk.Button(parent, text=texte, command=action).grid(
            row=ligne, column=0, columnspan=2, sticky="ew", pady=("12p", "2p")
        )

    def _deposer(self) -> None:
        if self._controleur.deposer(self._depot_compte.compte_id(),
                                    self._depot_montant.get(), self._depot_libelle.get()):
            self._vider(self._depot_montant, self._depot_libelle)

    def _retirer(self) -> None:
        if self._controleur.retirer(self._retrait_compte.compte_id(),
                                    self._retrait_montant.get(), self._retrait_libelle.get()):
            self._vider(self._retrait_montant, self._retrait_libelle)

    def _virer(self) -> None:
        if self._controleur.virer(self._virement_source.compte_id(), self._virement_iban.get(),
                                  self._virement_montant.get(), self._virement_libelle.get()):
            self._virement_iban.set("")
            self._vider(self._virement_montant, self._virement_libelle)

    def _vider(self, *variables: tk.StringVar) -> None:
        for variable in variables:
            variable.set("")
        self._apres_modification()
