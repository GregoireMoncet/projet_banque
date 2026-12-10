import tkinter as tk
from tkinter import ttk

from kampusbank.ihm.controleurs.controleur_auth import ControleurAuth


class VueInscription(ttk.Frame):
    """Formulaire d'inscription : aucune vérification ici, tout passe par le contrôleur."""

    CHAMPS: tuple[tuple[str, str, bool], ...] = (
        # (clé, libellé, masqué)
        ("nom", "Nom", False),
        ("prenom", "Prénom", False),
        ("email", "Email", False),
        ("telephone", "Téléphone (10 chiffres)", False),
        ("adresse", "Adresse", False),
        ("date_naissance", "Date de naissance (JJ/MM/AAAA)", False),
        ("mot_de_passe", "Mot de passe", True),
        ("confirmation", "Confirmer le mot de passe", True),
    )

    def __init__(self, parent: tk.Misc, controleur: ControleurAuth) -> None:
        super().__init__(parent, padding=30)
        self._controleur = controleur
        self._valeurs: dict[str, tk.StringVar] = {}

        ttk.Label(self, text="Créer un compte", style="Titre.TLabel").grid(
            row=0, column=0, columnspan=2, pady=(0, 20)
        )

        for ligne, (cle, libelle, masque) in enumerate(self.CHAMPS, start=1):
            variable = tk.StringVar()
            self._valeurs[cle] = variable
            ttk.Label(self, text=libelle).grid(row=ligne, column=0, sticky="w", pady=4)
            ttk.Entry(
                self, textvariable=variable, width=32, show="•" if masque else ""
            ).grid(row=ligne, column=1, pady=4)

        suite = len(self.CHAMPS) + 1
        ttk.Button(self, text="S'inscrire", command=self._inscrire).grid(
            row=suite, column=0, columnspan=2, sticky="ew", pady=(20, 5)
        )
        ttk.Button(self, text="Retour", command=controleur.aller_connexion).grid(
            row=suite + 1, column=0, columnspan=2, sticky="ew"
        )

    def _inscrire(self) -> None:
        v = {cle: variable.get() for cle, variable in self._valeurs.items()}
        self._controleur.inscrire(
            nom=v["nom"],
            prenom=v["prenom"],
            email=v["email"],
            telephone=v["telephone"],
            adresse=v["adresse"],
            date_naissance=v["date_naissance"],
            mot_de_passe=v["mot_de_passe"],
            confirmation=v["confirmation"],
        )
