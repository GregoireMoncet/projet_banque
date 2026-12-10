import tkinter as tk
from collections.abc import Callable
from tkinter import ttk

from kampusbank.ihm.controleurs.controleur_compte import ControleurCompte
from kampusbank.ihm.controleurs.controleur_operation import ControleurOperation
from kampusbank.ihm.vues.widgets import SelecteurCompte, champ


class VueOperations(ttk.Frame):
    """Onglet « Opérations » : dépôt, retrait et virement.

    Aucune vérification ici : les saisies (texte) sont transmises au contrôleur.
    """

    def __init__(self, parent: tk.Misc, controleur: ControleurOperation,
                 comptes: ControleurCompte, apres_modification: Callable[[], None]) -> None:
        super().__init__(parent, padding=15)
        self._controleur = controleur
        self._comptes = comptes
        self._apres_modification = apres_modification

        # ----- Dépôt -----
        cadre = ttk.LabelFrame(self, text="Dépôt", padding=10)
        cadre.grid(row=0, column=0, sticky="ew", pady=(0, 10))
        self._depot_compte = self._ligne_compte(cadre, "Compte à créditer")
        self._depot_montant, self._depot_libelle = tk.StringVar(), tk.StringVar()
        champ(cadre, 1, "Montant (€)", self._depot_montant, largeur=15)
        champ(cadre, 2, "Libellé (facultatif)", self._depot_libelle)
        ttk.Button(cadre, text="Déposer", command=self._deposer).grid(
            row=3, column=1, sticky="w", padx=5, pady=(5, 0)
        )

        # ----- Retrait -----
        cadre = ttk.LabelFrame(self, text="Retrait", padding=10)
        cadre.grid(row=1, column=0, sticky="ew", pady=(0, 10))
        self._retrait_compte = self._ligne_compte(cadre, "Compte à débiter")
        self._retrait_montant, self._retrait_libelle = tk.StringVar(), tk.StringVar()
        champ(cadre, 1, "Montant (€)", self._retrait_montant, largeur=15)
        champ(cadre, 2, "Libellé (facultatif)", self._retrait_libelle)
        ttk.Button(cadre, text="Retirer", command=self._retirer).grid(
            row=3, column=1, sticky="w", padx=5, pady=(5, 0)
        )

        # ----- Virement -----
        cadre = ttk.LabelFrame(self, text="Virement", padding=10)
        cadre.grid(row=2, column=0, sticky="ew")
        self._virement_source = self._ligne_compte(cadre, "Compte à débiter")
        ttk.Label(cadre, text="IBAN du destinataire").grid(row=1, column=0, sticky="w", padx=5)
        # Liste modifiable : on choisit un de ses comptes ou on saisit un autre IBAN
        self._virement_iban = ttk.Combobox(cadre, width=40)
        self._virement_iban.grid(row=1, column=1, sticky="w", padx=5, pady=3)
        self._virement_montant, self._virement_libelle = tk.StringVar(), tk.StringVar()
        champ(cadre, 2, "Montant (€)", self._virement_montant, largeur=15)
        champ(cadre, 3, "Libellé (facultatif)", self._virement_libelle)
        ttk.Button(cadre, text="Virer", command=self._virer).grid(
            row=4, column=1, sticky="w", padx=5, pady=(5, 0)
        )

        self.columnconfigure(0, weight=1)

    def rafraichir(self) -> None:
        """Recharge les listes de comptes."""
        lignes = self._comptes.lister()
        for selecteur in (self._depot_compte, self._retrait_compte, self._virement_source):
            selecteur.charger(lignes)
        self._virement_iban["values"] = [ligne.iban for ligne in lignes]

    @staticmethod
    def _ligne_compte(cadre: ttk.LabelFrame, libelle: str) -> SelecteurCompte:
        ttk.Label(cadre, text=libelle).grid(row=0, column=0, sticky="w", padx=5, pady=3)
        selecteur = SelecteurCompte(cadre)
        selecteur.grid(row=0, column=1, sticky="w", padx=5, pady=3)
        return selecteur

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
