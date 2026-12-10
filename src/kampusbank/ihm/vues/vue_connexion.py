import tkinter as tk
from tkinter import ttk

from kampusbank.ihm.controleurs.controleur_auth import ControleurAuth


class VueConnexion(ttk.Frame):
    """Écran de connexion : affiche le formulaire et transmet la saisie au contrôleur."""

    def __init__(self, parent: tk.Misc, controleur: ControleurAuth) -> None:
        super().__init__(parent, padding=30)
        self._controleur = controleur
        self._email = tk.StringVar()
        self._mot_de_passe = tk.StringVar()

        ttk.Label(self, text="KampusBank", style="Titre.TLabel").grid(
            row=0, column=0, columnspan=2, pady=(0, 20)
        )

        ttk.Label(self, text="Email").grid(row=1, column=0, sticky="w", pady=5)
        champ_email = ttk.Entry(self, textvariable=self._email, width=32)
        champ_email.grid(row=1, column=1, pady=5)

        ttk.Label(self, text="Mot de passe").grid(row=2, column=0, sticky="w", pady=5)
        ttk.Entry(self, textvariable=self._mot_de_passe, show="•", width=32).grid(
            row=2, column=1, pady=5
        )

        ttk.Button(self, text="Se connecter", command=self._connecter).grid(
            row=3, column=0, columnspan=2, sticky="ew", pady=(20, 5)
        )
        ttk.Button(self, text="Créer un compte", command=controleur.aller_inscription).grid(
            row=4, column=0, columnspan=2, sticky="ew"
        )

        self.bind_all("<Return>", lambda _evenement: self._connecter())
        champ_email.focus_set()

    def _connecter(self) -> None:
        self._controleur.connecter(self._email.get(), self._mot_de_passe.get())
        self._mot_de_passe.set("")

    def destroy(self) -> None:
        """Retire le raccourci Entrée avant de fermer l'écran."""
        self.unbind_all("<Return>")
        super().destroy()
