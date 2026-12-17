import tkinter as tk

from kampusbank.ihm.controleurs.ensemble import Controleurs
from kampusbank.ihm.vues.espace import Espace
from kampusbank.ihm.vues.vue_comptes import VueComptes
from kampusbank.ihm.vues.vue_historique import VueHistorique
from kampusbank.ihm.vues.vue_operations import VueOperations
from kampusbank.ihm.vues.vue_profil import VueProfil


class VueTableauBord(Espace):
    """Espace client : pages Comptes, Opérations, Historique et Profil.

    Après chaque modification réussie, toutes les pages sont rechargées pour que
    soldes, listes et historique restent à jour.
    """

    def __init__(self, parent: tk.Misc, controleurs: Controleurs) -> None:
        super().__init__(parent, controleurs.auth.deconnecter)
        self._controleurs = controleurs
        self.ajouter("Comptes", VueComptes(self.contenu, controleurs.comptes, self.rafraichir))
        self.ajouter("Opérations", VueOperations(self.contenu, controleurs.operations,
                                                 controleurs.comptes, self.rafraichir))
        self.ajouter("Historique", VueHistorique(self.contenu, controleurs.historique,
                                                 controleurs.comptes))
        self.ajouter("Profil", VueProfil(self.contenu, controleurs.client, self.rafraichir))
        self.rafraichir()

    def rafraichir(self) -> None:
        """Recharge l'en-tête et toutes les pages."""
        profil = self._controleurs.client.profil()
        if profil is not None:
            self.utilisateur.set(f"{profil.prenom} {profil.nom}")
        super().rafraichir()
