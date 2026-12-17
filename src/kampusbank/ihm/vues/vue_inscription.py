import tkinter as tk
from tkinter import ttk

from kampusbank.ihm.controleurs.controleur_auth import ControleurAuth
from kampusbank.ihm.vues.fond_topo import FondTopo
from kampusbank.ihm.vues.widgets import Carte, empiler


class VueInscription(FondTopo):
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
        super().__init__(parent)
        self._controleur = controleur
        self._valeurs: dict[str, tk.StringVar] = {}

        carte = Carte(self, "Créer un compte")
        carte.place(relx=0.5, rely=0.5, anchor="center", width="520p")
        formulaire = carte.corps
        formulaire.columnconfigure((0, 1), weight=1, uniform="champs")

        for index, (cle, libelle, masque) in enumerate(self.CHAMPS):
            variable = tk.StringVar()
            self._valeurs[cle] = variable
            champ = ttk.Entry(formulaire, textvariable=variable, show="•" if masque else "")
            empiler(libelle, champ, ligne=index // 2 * 2, colonne=index % 2)
            if index == 0:
                champ.focus_set()

        suite = len(self.CHAMPS)
        ttk.Button(formulaire, text="Retour", style="Secondaire.TButton",
                   command=controleur.aller_connexion).grid(
            row=suite, column=0, sticky="ew", pady=("18p", "4p")
        )
        ttk.Button(formulaire, text="S'inscrire", command=self._inscrire).grid(
            row=suite, column=1, sticky="ew", padx=("10p", 0), pady=("18p", "4p")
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
