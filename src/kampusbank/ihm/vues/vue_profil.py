import tkinter as tk
from collections.abc import Callable
from tkinter import ttk

from kampusbank.ihm.controleurs.controleur_client import ControleurClient
from kampusbank.ihm.vues.widgets import MARGE, Carte, Page, empiler


class VueProfil(Page):
    """Page « Profil » : informations personnelles modifiables."""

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
        super().__init__(parent, "Profil")
        self._controleur = controleur
        self._apres_modification = apres_modification
        self._valeurs = {cle: tk.StringVar() for cle, _libelle in self.CHAMPS}
        self._role = tk.StringVar()

        carte = Carte(self, "Mes informations")
        carte.grid(row=1, column=0, sticky="nw", padx=MARGE)
        zone = carte.corps
        zone.columnconfigure((0, 1), weight=1, uniform="champs", minsize="230p")
        for index, (cle, libelle) in enumerate(self.CHAMPS):
            champ = ttk.Entry(zone, textvariable=self._valeurs[cle])
            empiler(libelle, champ, ligne=index // 2 * 2, colonne=index % 2)
        suite = len(self.CHAMPS)
        empiler("Rôle", ttk.Label(zone, textvariable=self._role), suite)

        ttk.Button(zone, text="Annuler", style="Secondaire.TButton",
                   command=self.rafraichir).grid(row=suite + 2, column=0, sticky="ew",
                                                 pady=("18p", "4p"))
        ttk.Button(zone, text="Enregistrer", command=self._enregistrer).grid(
            row=suite + 2, column=1, sticky="ew", padx=("10p", 0), pady=("18p", "4p")
        )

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
