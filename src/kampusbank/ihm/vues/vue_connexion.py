import tkinter as tk
from tkinter import ttk

from kampusbank.ihm.controleurs.controleur_auth import ControleurAuth
from kampusbank.ihm.vues import theme
from kampusbank.ihm.vues.fond_topo import FondTopo
from kampusbank.ihm.vues.widgets import Carte, empiler


class VueConnexion(FondTopo):
    """Écran de connexion : affiche le formulaire et transmet la saisie au contrôleur."""

    def __init__(self, parent: tk.Misc, controleur: ControleurAuth) -> None:
        super().__init__(parent)
        self._controleur = controleur
        self._email = tk.StringVar()
        self._mot_de_passe = tk.StringVar()

        self._panneau = FondTopo(self, sombre=True)
        self._panneau.place(relwidth=0.5, relheight=1)
        self._panneau.create_text(0, 0, text="Kampus", anchor="sw", font=theme.GEANT_SERIF,
                                  fill="white", tags="haut")
        self._panneau.create_text(0, 0, text="BANK", anchor="nw", font=theme.GEANT_SANS,
                                  fill="white", tags="bas")
        self._panneau.bind("<Configure>", lambda _e: self._placer_logo(), add="+")

        carte = Carte(self, "Connexion")
        carte.place(relx=0.75, rely=0.5, anchor="center", width="290p")
        formulaire = carte.corps
        formulaire.columnconfigure(0, weight=1)
        champ_email = ttk.Entry(formulaire, textvariable=self._email)
        champ_mdp = ttk.Entry(formulaire, textvariable=self._mot_de_passe, show="•")
        empiler("Email", champ_email, 0)
        empiler("Mot de passe", champ_mdp, 2)
        ttk.Button(formulaire, text="Se connecter", command=self._connecter).grid(
            row=4, column=0, sticky="ew", pady=("18p", "6p")
        )
        ttk.Button(formulaire, text="Créer un compte", style="Secondaire.TButton",
                   command=controleur.aller_inscription).grid(row=5, column=0, sticky="ew")

        for champ in (champ_email, champ_mdp):
            champ.bind("<Return>", lambda _e: self._connecter())
        champ_email.focus_set()

    def _placer_logo(self) -> None:
        gauche, milieu = self.winfo_width() * 0.07, self.winfo_height() / 2
        self._panneau.coords("haut", gauche, milieu + self.winfo_fpixels("14p"))
        self._panneau.coords("bas", gauche, milieu - self.winfo_fpixels("10p"))

    def _connecter(self) -> None:
        mot_de_passe = self._mot_de_passe.get()
        self._mot_de_passe.set("")
        self._controleur.connecter(self._email.get(), mot_de_passe)
