import tkinter as tk
from collections.abc import Callable
from tkinter import ttk

from kampusbank.ihm.controleurs.controleur_client import ControleurClient
from kampusbank.ihm.vues.widgets import champ


class VueProfil(ttk.Frame):
    """Onglet « Profil » : informations personnelles modifiables."""

    CHAMPS: tuple[tuple[str, str], ...] = (
        ("nom", "Nom"),
        ("prenom", "Prénom"),
        ("email", "Email"),
        ("telephone", "Téléphone (10 chiffres)"),
        ("adresse", "Adresse"),
        ("date_naissance", "Date de naissance (JJ/MM/AAAA)"),
    )

    def __init__(self, parent: tk.Misc, controleur: ControleurClient,
                 apres_modification: Callable[[], None]) -> None:
        super().__init__(parent, padding=15)
        self._controleur = controleur
        self._apres_modification = apres_modification
        self._valeurs = {cle: tk.StringVar() for cle, _libelle in self.CHAMPS}
        self._role = tk.StringVar()

        cadre = ttk.LabelFrame(self, text="Mes informations", padding=10)
        cadre.grid(row=0, column=0, sticky="nw")
        for ligne, (cle, libelle) in enumerate(self.CHAMPS):
            champ(cadre, ligne, libelle, self._valeurs[cle], largeur=40)
        ttk.Label(cadre, text="Rôle").grid(row=len(self.CHAMPS), column=0, sticky="w", padx=5)
        ttk.Label(cadre, textvariable=self._role).grid(
            row=len(self.CHAMPS), column=1, sticky="w", padx=5, pady=3
        )

        boutons = ttk.Frame(cadre)
        boutons.grid(row=len(self.CHAMPS) + 1, column=1, sticky="w", pady=(10, 0))
        ttk.Button(boutons, text="Enregistrer", command=self._enregistrer).pack(side="left",
                                                                                padx=5)
        ttk.Button(boutons, text="Annuler", command=self.rafraichir).pack(side="left")

    def rafraichir(self) -> None:
        """Remplit le formulaire avec le profil enregistré."""
        profil = self._controleur.profil()
        if profil is None:
            return
        for cle, variable in self._valeurs.items():
            variable.set(getattr(profil, cle))
        self._role.set(profil.role)

    def _enregistrer(self) -> None:
        v = {cle: variable.get() for cle, variable in self._valeurs.items()}
        if self._controleur.modifier_profil(
            nom=v["nom"], prenom=v["prenom"], email=v["email"], telephone=v["telephone"],
            adresse=v["adresse"], date_naissance=v["date_naissance"],
        ):
            self._apres_modification()
