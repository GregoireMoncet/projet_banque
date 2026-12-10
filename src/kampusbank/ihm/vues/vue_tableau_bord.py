import tkinter as tk
from tkinter import ttk

from kampusbank.ihm.controleurs.ensemble import Controleurs
from kampusbank.ihm.vues.vue_comptes import VueComptes
from kampusbank.ihm.vues.vue_historique import VueHistorique
from kampusbank.ihm.vues.vue_operations import VueOperations
from kampusbank.ihm.vues.vue_profil import VueProfil


class VueTableauBord(ttk.Frame):
    """Espace client : en-tête et onglets Comptes, Opérations, Historique, Profil.

    Après chaque modification réussie, tous les onglets sont rechargés pour que
    soldes, listes et historique restent à jour.
    """

    def __init__(self, parent: tk.Misc, controleurs: Controleurs) -> None:
        super().__init__(parent, padding=10)
        self._controleurs = controleurs

        entete = ttk.Frame(self)
        entete.pack(fill="x", pady=(0, 10))
        self._bonjour = tk.StringVar()
        ttk.Label(entete, textvariable=self._bonjour, style="Titre.TLabel").pack(side="left")
        ttk.Button(entete, text="Se déconnecter",
                   command=controleurs.auth.deconnecter).pack(side="right")

        onglets = ttk.Notebook(self)
        onglets.pack(fill="both", expand=True)
        self._onglets: list[VueComptes | VueOperations | VueHistorique | VueProfil] = [
            VueComptes(onglets, controleurs.comptes, self.rafraichir),
            VueOperations(onglets, controleurs.operations, controleurs.comptes,
                          self.rafraichir),
            VueHistorique(onglets, controleurs.historique, controleurs.comptes),
            VueProfil(onglets, controleurs.client, self.rafraichir),
        ]
        for onglet, titre in zip(self._onglets,
                                 ("Mes comptes", "Opérations", "Historique", "Profil"),
                                 strict=True):
            onglets.add(onglet, text=titre)

        self.rafraichir()

    def rafraichir(self) -> None:
        """Recharge l'en-tête et tous les onglets."""
        profil = self._controleurs.client.profil()
        if profil is not None:
            self._bonjour.set(f"Bonjour {profil.prenom} {profil.nom}")
        for onglet in self._onglets:
            onglet.rafraichir()
