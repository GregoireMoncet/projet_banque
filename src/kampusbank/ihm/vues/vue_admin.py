import tkinter as tk
from collections.abc import Callable
from functools import partial
from tkinter import ttk

from kampusbank.ihm.controleurs.controleur_admin import ControleurAdmin
from kampusbank.ihm.controleurs.controleur_auth import ControleurAuth
from kampusbank.ihm.controleurs.presentation import LigneClient
from kampusbank.ihm.vues.espace import Espace
from kampusbank.ihm.vues.widgets import MARGE, Carte, Page, Tableau, empiler


class VueAdmin(Espace):
    """Espace administrateur : pages Clients, Comptes et Statistiques."""

    def __init__(self, parent: tk.Misc, controleur: ControleurAdmin,
                 auth: ControleurAuth) -> None:
        super().__init__(parent, auth.deconnecter)
        self.utilisateur.set("Administration")
        self.ajouter("Clients", PageClients(self.contenu, controleur, self.rafraichir))
        self.ajouter("Comptes", PageComptes(self.contenu, controleur, self.rafraichir))
        self.ajouter("Statistiques", PageStatistiques(self.contenu, controleur))
        self.rafraichir()


class PageClients(Page):
    """Recherche de clients, fiche modifiable et comptes du client choisi."""

    CRITERES: tuple[tuple[str, str], ...] = (
        ("nom", "Nom"),
        ("email", "Email"),
        ("numero_compte", "Numéro de compte"),
    )
    CHAMPS: tuple[tuple[str, str], ...] = (
        ("nom", "Nom"),
        ("prenom", "Prénom"),
        ("email", "Email"),
        ("telephone", "Téléphone"),
        ("adresse", "Adresse"),
        ("date_naissance", "Naissance (JJ/MM/AAAA)"),
    )

    def __init__(self, parent: tk.Misc, controleur: ControleurAdmin,
                 apres_modification: Callable[[], None]) -> None:
        super().__init__(parent, "Clients")
        self._controleur = controleur
        self._apres_modification = apres_modification
        self._criteres = {cle: tk.StringVar() for cle, _libelle in self.CRITERES}
        self._valeurs = {cle: tk.StringVar() for cle, _libelle in self.CHAMPS}

        # ----- Recherche : les critères remplis se combinent -----
        liste = Carte(self)
        liste.grid(row=1, column=0, sticky="nsew", padx=MARGE, pady=(0, MARGE))
        zone = liste.corps
        for colonne, (cle, libelle) in enumerate(self.CRITERES):
            champ = ttk.Entry(zone, textvariable=self._criteres[cle], width=12)
            champ.bind("<Return>", lambda _e: self.rafraichir())
            empiler(libelle, champ, 0, colonne=colonne)
            zone.columnconfigure(colonne, weight=1)
        ttk.Button(zone, text="Rechercher", command=self.rafraichir).grid(
            row=2, column=0, columnspan=2, sticky="ew", pady="9p"
        )
        ttk.Button(zone, text="Tout afficher", style="Secondaire.TButton",
                   command=self._reinitialiser).grid(row=2, column=2, sticky="ew",
                                                     padx=("10p", 0), pady="9p")
        self._tableau = Tableau(zone, {
            "nom": ("Nom", 100),
            "prenom": ("Prénom", 100),
            "email": ("Email", 190),
            "telephone": ("Téléphone", 110),
        })
        self._tableau.grid(row=3, column=0, columnspan=3, sticky="nsew")
        self._tableau.lier_selection(self._afficher_fiche)
        zone.rowconfigure(3, weight=1)

        # ----- Fiche du client sélectionné -----
        fiche = Carte(self, "Fiche client")
        fiche.grid(row=1, column=1, sticky="nsew", padx=(0, MARGE), pady=(0, MARGE))
        zone = fiche.corps
        zone.columnconfigure((0, 1), weight=1, uniform="champs")
        for index, (cle, libelle) in enumerate(self.CHAMPS):
            champ = ttk.Entry(zone, textvariable=self._valeurs[cle], width=16)
            empiler(libelle, champ, ligne=index // 2 * 2, colonne=index % 2)
        suite = len(self.CHAMPS)
        ttk.Button(zone, text="Supprimer", style="Secondaire.TButton",
                   command=self._supprimer).grid(row=suite, column=0, sticky="ew", pady="12p")
        ttk.Button(zone, text="Enregistrer", command=self._enregistrer).grid(
            row=suite, column=1, sticky="ew", padx=("10p", 0), pady="12p"
        )
        self._comptes = Tableau(zone, {
            "type": ("Compte", 160),
            "iban": ("IBAN", 275),
            "solde": ("Solde", 85),
        }, hauteur=3, a_droite={"solde"})
        self._comptes.grid(row=suite + 1, column=0, columnspan=2, sticky="nsew")
        zone.rowconfigure(suite + 1, weight=1)

        self.columnconfigure(0, weight=9, uniform="cartes")
        self.columnconfigure(1, weight=11, uniform="cartes")  # la place d'un IBAN entier
        self.rowconfigure(1, weight=1)

    def rafraichir(self) -> None:
        """Relance la recherche en gardant si possible le client sélectionné."""
        selection = self._tableau.selection()
        clients: list[LigneClient] = self._controleur.rechercher_clients(
            **{cle: variable.get() for cle, variable in self._criteres.items()}
        )
        self._tableau.remplir([(c.id, (c.nom, c.prenom, c.email, c.telephone)) for c in clients])
        ids = [c.id for c in clients]
        if selection in ids:
            self._tableau.selectionner(selection)
        elif ids:
            self._tableau.selectionner(ids[0])
        self._afficher_fiche()

    def _reinitialiser(self) -> None:
        for variable in self._criteres.values():
            variable.set("")
        self.rafraichir()

    def _afficher_fiche(self) -> None:
        client_id = self._tableau.selection()
        fiche = None if client_id is None else self._controleur.fiche_client(client_id)
        for cle, variable in self._valeurs.items():
            variable.set(getattr(fiche, cle) if fiche else "")
        comptes = [] if fiche is None else self._controleur.lister_comptes(client_id)
        self._comptes.remplir([(c.id, (c.type, c.iban, c.solde)) for c in comptes])

    def _enregistrer(self) -> None:
        if self._controleur.modifier_client(
            self._tableau.selection(),
            **{cle: variable.get() for cle, variable in self._valeurs.items()},
        ):
            self._apres_modification()

    def _supprimer(self) -> None:
        if self._controleur.supprimer_client(self._tableau.selection()):
            self._apres_modification()


class PageComptes(Page):
    """Tous les comptes : blocage, historique et annulation de la dernière opération."""

    def __init__(self, parent: tk.Misc, controleur: ControleurAdmin,
                 apres_modification: Callable[[], None]) -> None:
        super().__init__(parent, "Comptes")
        self._controleur = controleur
        self._apres_modification = apres_modification

        liste = Carte(self)
        liste.grid(row=1, column=0, sticky="nsew", padx=MARGE, pady=(0, "12p"))
        self._tableau = Tableau(liste.corps, {
            "titulaire": ("Titulaire", 200),
            "type": ("Type", 180),
            "iban": ("IBAN", 290),
            "statut": ("Statut", 80),
            "solde": ("Solde", 120),
        }, hauteur=3, a_droite={"solde"})
        self._tableau.lier_selection(self._afficher_historique)

        actions = ttk.Frame(liste.corps)
        actions.pack(side="bottom", fill="x", pady=("9p", 0))
        self._tableau.pack(fill="both", expand=True)
        for texte, action in (
            ("Bloquer", controleur.bloquer_compte),
            ("Débloquer", controleur.debloquer_compte),
            ("Annuler la dernière opération", controleur.annuler_derniere_operation),
        ):
            ttk.Button(actions, text=texte, style="Secondaire.TButton",
                       command=partial(self._executer, action)).pack(
                side="left", padx=(0, "6p")
            )

        historique = Carte(self, "Historique du compte")
        historique.grid(row=2, column=0, sticky="nsew", padx=MARGE, pady=(0, MARGE))
        self._historique = Tableau(historique.corps, {
            "date": ("Date", 150),
            "type": ("Type", 150),
            "libelle": ("Libellé", 350),
            "montant": ("Montant", 120),
        }, hauteur=3, a_droite={"montant"})
        self._historique.pack(fill="both", expand=True)

        self.columnconfigure(0, weight=1)
        self.rowconfigure((1, 2), weight=1)

    def rafraichir(self) -> None:
        """Recharge les comptes en gardant si possible celui qui est sélectionné."""
        selection = self._tableau.selection()
        comptes = self._controleur.lister_comptes()
        self._tableau.remplir([
            (c.id, (c.titulaire, c.type, c.iban, c.statut, c.solde)) for c in comptes
        ])
        ids = [c.id for c in comptes]
        if selection in ids:
            self._tableau.selectionner(selection)
        elif ids:
            self._tableau.selectionner(ids[0])
        self._afficher_historique()

    def _afficher_historique(self) -> None:
        compte_id = self._tableau.selection()
        lignes = [] if compte_id is None else self._controleur.historique_compte(compte_id)
        self._historique.remplir([(t.id, (t.date, t.type, t.libelle, t.montant)) for t in lignes])

    def _executer(self, action: Callable[[int | None], bool]) -> None:
        if action(self._tableau.selection()):
            self._apres_modification()


class PageStatistiques(Page):
    """Chiffres clés de la banque."""

    CHIFFRES: tuple[tuple[str, str], ...] = (
        ("nb_clients", "Clients"),
        ("nb_comptes", "Comptes"),
        ("total_depots", "Somme des dépôts"),
    )

    def __init__(self, parent: tk.Misc, controleur: ControleurAdmin) -> None:
        super().__init__(parent, "Statistiques")
        self._controleur = controleur
        self._valeurs = {cle: tk.StringVar(value="—") for cle, _libelle in self.CHIFFRES}
        for colonne, (cle, libelle) in enumerate(self.CHIFFRES):
            carte = Carte(self)
            carte.grid(row=1, column=colonne, sticky="ew",
                       padx=(MARGE if colonne == 0 else 0, MARGE))
            ttk.Label(carte.corps, text=libelle, style="Discret.TLabel").pack(anchor="w")
            ttk.Label(carte.corps, textvariable=self._valeurs[cle],
                      style="Chiffre.TLabel").pack(anchor="w")
            self.columnconfigure(colonne, weight=1)

    def rafraichir(self) -> None:
        """Recharge les chiffres."""
        fiche = self._controleur.statistiques()
        for cle, variable in self._valeurs.items():
            variable.set(getattr(fiche, cle) if fiche else "—")
