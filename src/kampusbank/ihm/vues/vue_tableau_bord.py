import tkinter as tk
from tkinter import ttk

from kampusbank.domaine.user import User
from kampusbank.ihm.controleurs.controleur_auth import ControleurAuth


class VueTableauBord(ttk.Frame):
    """Tableau de bord : informations personnelles de l'utilisateur connecté."""

    def __init__(self, parent: tk.Misc, controleur: ControleurAuth, utilisateur: User) -> None:
        super().__init__(parent, padding=30)

        ttk.Label(
            self, text=f"Bonjour {utilisateur.prenom} {utilisateur.nom}", style="Titre.TLabel"
        ).grid(row=0, column=0, columnspan=2, pady=(0, 20), sticky="w")

        infos = (
            ("Email", utilisateur.email),
            ("Téléphone", utilisateur.telephone),
            ("Adresse", utilisateur.adresse),
            ("Date de naissance", f"{utilisateur.date_naissance:%d/%m/%Y}"),
            ("Rôle", "Administrateur" if utilisateur.admin else "Client"),
        )
        for ligne, (libelle, valeur) in enumerate(infos, start=1):
            ttk.Label(self, text=f"{libelle} :").grid(row=ligne, column=0, sticky="w", pady=3)
            ttk.Label(self, text=valeur).grid(row=ligne, column=1, sticky="w", padx=10, pady=3)

        suite = len(infos) + 1
        ttk.Label(
            self,
            text="Comptes bancaires et opérations : bientôt disponibles.",
            foreground="gray",
        ).grid(row=suite, column=0, columnspan=2, sticky="w", pady=(20, 0))

        ttk.Button(self, text="Se déconnecter", command=controleur.deconnecter).grid(
            row=suite + 1, column=0, columnspan=2, sticky="ew", pady=(20, 0)
        )
