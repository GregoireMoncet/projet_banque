"""Mise en forme des données pour l'affichage.

Les contrôleurs transforment les objets du domaine en lignes de texte prêtes à
afficher : les vues n'ont ainsi ni calcul ni règle (EC8).
"""

from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal

from kampusbank.domaine.compte_bancaire import CompteBancaire
from kampusbank.domaine.enums import StatutCompte, TypeTransaction
from kampusbank.domaine.transaction import Transaction
from kampusbank.domaine.user import User
from kampusbank.ihm.controleurs.service_admin import Statistiques

LIBELLES_TRANSACTION: dict[TypeTransaction, str] = {
    TypeTransaction.DEPOT: "Dépôt",
    TypeTransaction.RETRAIT: "Retrait",
    TypeTransaction.VIREMENT_EMIS: "Virement émis",
    TypeTransaction.VIREMENT_RECU: "Virement reçu",
    TypeTransaction.ANNULATION: "Annulation",
}

LIBELLES_STATUT: dict[StatutCompte, str] = {
    StatutCompte.ACTIF: "Actif",
    StatutCompte.BLOQUE: "Bloqué",
}


@dataclass(frozen=True)
class LigneCompte:
    """Un compte, prêt à afficher."""

    id: int
    type: str
    iban: str
    solde: str
    statut: str
    date_creation: str

    @property
    def intitule(self) -> str:
        """Texte court pour une liste déroulante."""
        return f"{self.type} — {self.iban} ({self.solde})"


@dataclass(frozen=True)
class LigneTransaction:
    """Une transaction, prête à afficher."""

    id: int
    date: str
    type: str
    compte: str
    montant: str
    libelle: str


@dataclass(frozen=True)
class FicheProfil:
    """Informations personnelles, prêtes à afficher ou à pré-remplir un formulaire."""

    nom: str
    prenom: str
    email: str
    telephone: str
    adresse: str
    date_naissance: str
    role: str


@dataclass(frozen=True)
class LigneClient:
    """Un client, prêt à afficher dans une liste."""

    id: int
    nom: str
    prenom: str
    email: str
    telephone: str


@dataclass(frozen=True)
class LigneCompteAdmin:
    """Un compte et son titulaire, prêts à afficher pour l'administrateur."""

    id: int
    titulaire: str
    type: str
    iban: str
    solde: str
    statut: str


@dataclass(frozen=True)
class FicheStatistiques:
    """Chiffres clés de la banque, prêts à afficher."""

    nb_clients: str
    nb_comptes: str
    total_depots: str


def formater_montant(montant: Decimal, signe: bool = False) -> str:
    """1234.5 -> « 1 234,50 € » (« +1 234,50 € » avec signe=True)."""
    texte = f"{abs(montant):,.2f}".replace(",", " ").replace(".", ",")
    prefixe = ("-" if montant < 0 else "+") if signe else ("-" if montant < 0 else "")
    return f"{prefixe}{texte} €"


def formater_date(valeur: date) -> str:
    """Date au format JJ/MM/AAAA."""
    return f"{valeur:%d/%m/%Y}"


def formater_date_heure(valeur: datetime) -> str:
    """Date et heure au format JJ/MM/AAAA HH:MM."""
    return f"{valeur:%d/%m/%Y %H:%M}"


def ligne_compte(compte: CompteBancaire) -> LigneCompte:
    """Prépare un compte pour l'affichage."""
    return LigneCompte(
        id=compte.id,
        type=compte.libelle(),
        iban=compte.iban,
        solde=formater_montant(compte.solde),
        statut=LIBELLES_STATUT[compte.statut],
        date_creation=formater_date_heure(compte.date_creation),
    )


def ligne_transaction(transaction: Transaction, ibans: dict[int, str]) -> LigneTransaction:
    """Prépare une transaction ; `ibans` associe l'id de chaque compte à son IBAN."""
    return LigneTransaction(
        id=transaction.id,
        date=formater_date_heure(transaction.date),
        type=LIBELLES_TRANSACTION[transaction.type],
        compte=ibans.get(transaction.compte_id, f"Compte {transaction.compte_id} (supprimé)"),
        montant=formater_montant(transaction.montant_signe, signe=True),
        libelle=transaction.libelle,
    )


def fiche_profil(utilisateur: User) -> FicheProfil:
    """Prépare les informations personnelles pour l'affichage."""
    return FicheProfil(
        nom=utilisateur.nom,
        prenom=utilisateur.prenom,
        email=utilisateur.email,
        telephone=utilisateur.telephone,
        adresse=utilisateur.adresse,
        date_naissance=formater_date(utilisateur.date_naissance),
        role="Administrateur" if utilisateur.admin else "Client",
    )


def ligne_client(client: User) -> LigneClient:
    """Prépare un client pour l'affichage en liste."""
    return LigneClient(
        id=client.id,
        nom=client.nom,
        prenom=client.prenom,
        email=client.email,
        telephone=client.telephone,
    )


def ligne_compte_admin(compte: CompteBancaire, titulaires: dict[int, str]) -> LigneCompteAdmin:
    """Prépare un compte ; `titulaires` associe l'id de chaque client à son nom."""
    return LigneCompteAdmin(
        id=compte.id,
        titulaire=titulaires.get(compte.proprietaire_id, f"Utilisateur {compte.proprietaire_id}"),
        type=compte.libelle(),
        iban=compte.iban,
        solde=formater_montant(compte.solde),
        statut=LIBELLES_STATUT[compte.statut],
    )


def fiche_statistiques(statistiques: Statistiques) -> FicheStatistiques:
    """Prépare les chiffres clés pour l'affichage."""
    return FicheStatistiques(
        nb_clients=str(statistiques.nb_clients),
        nb_comptes=str(statistiques.nb_comptes),
        total_depots=formater_montant(statistiques.total_depots),
    )
