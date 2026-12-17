from collections.abc import Callable

from kampusbank.domaine import validation
from kampusbank.domaine.exceptions import KampusBankError
from kampusbank.ihm.controleurs.navigation import Navigateur
from kampusbank.ihm.controleurs.presentation import (
    FicheProfil,
    FicheStatistiques,
    LigneClient,
    LigneCompteAdmin,
    LigneTransaction,
    fiche_profil,
    fiche_statistiques,
    ligne_client,
    ligne_compte_admin,
    ligne_transaction,
)
from kampusbank.ihm.controleurs.service_admin import ServiceAdmin


class ControleurAdmin:
    """Contrôleur de l'espace administrateur (MVC, EC8).

    Le contrôle d'accès (RG2) et les règles de gestion sont dans le service ; ici,
    on transmet les saisies et on prépare l'affichage.
    """

    def __init__(self, admin: ServiceAdmin, navigateur: Navigateur) -> None:
        self._admin = admin
        self._navigateur = navigateur

    # ----- Clients -----

    def rechercher_clients(self, nom: str = "", email: str = "",
                           numero_compte: str = "") -> list[LigneClient]:
        """Clients répondant aux critères combinés ; sans critère, tous les clients."""
        criteres = (nom.strip(), email.strip(), numero_compte.strip())
        try:
            if any(criteres):
                clients = self._admin.rechercher_clients(*criteres)
            else:
                clients = self._admin.lister_clients()
        except KampusBankError as e:
            self._navigateur.afficher_erreur(str(e))
            return []
        return [ligne_client(c) for c in clients]

    def fiche_client(self, client_id: int) -> FicheProfil | None:
        """Informations d'un client (None s'il n'existe pas)."""
        try:
            client, _comptes = self._admin.detail_client(client_id)
        except KampusBankError as e:
            self._navigateur.afficher_erreur(str(e))
            return None
        return fiche_profil(client)

    def modifier_client(self, client_id: int | None, nom: str, prenom: str, email: str,
                        telephone: str, adresse: str, date_naissance: str) -> bool:
        """Enregistre les informations saisies ; renvoie True en cas de succès."""
        if client_id is None:
            return self._erreur("Sélectionnez d'abord un client")
        try:
            self._admin.modifier_client(
                client_id,
                nom=nom,
                prenom=prenom,
                email=email,
                telephone=telephone.strip(),
                adresse=adresse,
                date_naissance=validation.convertir_date(date_naissance),
            )
        except KampusBankError as e:
            return self._erreur(str(e))
        self._navigateur.afficher_info("Client mis à jour")
        return True

    def supprimer_client(self, client_id: int | None) -> bool:
        """Supprime un client après confirmation ; renvoie True s'il a été supprimé."""
        if client_id is None:
            return self._erreur("Sélectionnez d'abord un client")
        try:
            client, comptes = self._admin.detail_client(client_id)
            if not self._navigateur.confirmer(
                f"Supprimer définitivement {client.prenom} {client.nom} "
                f"(comptes bancaires : {len(comptes)}) ?"
            ):
                return False
            self._admin.supprimer_client(client_id)
        except KampusBankError as e:
            return self._erreur(str(e))
        self._navigateur.afficher_info("Client supprimé")
        return True

    # ----- Comptes -----

    def lister_comptes(self, client_id: int | None = None) -> list[LigneCompteAdmin]:
        """Tous les comptes, ou seulement ceux d'un client."""
        try:
            if client_id is None:
                comptes = self._admin.lister_comptes()
            else:
                comptes = self._admin.comptes_du_client(client_id)
            titulaires = {c.id: f"{c.prenom} {c.nom}" for c in self._admin.lister_clients()}
        except KampusBankError as e:
            self._navigateur.afficher_erreur(str(e))
            return []
        return [ligne_compte_admin(c, titulaires) for c in comptes]

    def bloquer_compte(self, compte_id: int | None) -> bool:
        """Bloque un compte : plus aucune transaction possible (RG7)."""
        return self._changer_statut(compte_id, self._admin.bloquer_compte, "Compte bloqué")

    def debloquer_compte(self, compte_id: int | None) -> bool:
        """Débloque un compte."""
        return self._changer_statut(compte_id, self._admin.debloquer_compte, "Compte débloqué")

    def historique_compte(self, compte_id: int) -> list[LigneTransaction]:
        """Transactions d'un compte, de la plus récente à la plus ancienne."""
        try:
            transactions = self._admin.historique_compte(compte_id)
            ibans = {c.id: c.iban for c in self._admin.lister_comptes()}
        except KampusBankError as e:
            self._navigateur.afficher_erreur(str(e))
            return []
        recentes = sorted(transactions, key=lambda t: (t.date, t.id), reverse=True)
        return [ligne_transaction(t, ibans) for t in recentes]

    def annuler_derniere_operation(self, compte_id: int | None) -> bool:
        """Annule la dernière opération d'un compte, après confirmation (RG13)."""
        if compte_id is None:
            return self._erreur("Sélectionnez d'abord un compte")
        if not self._navigateur.confirmer("Annuler la dernière opération de ce compte ?"):
            return False
        try:
            self._admin.annuler_derniere_operation(compte_id)
        except KampusBankError as e:
            return self._erreur(str(e))
        self._navigateur.afficher_info("Dernière opération annulée")
        return True

    # ----- Statistiques -----

    def statistiques(self) -> FicheStatistiques | None:
        """Chiffres clés de la banque (None si l'accès est refusé)."""
        try:
            return fiche_statistiques(self._admin.statistiques())
        except KampusBankError as e:
            self._navigateur.afficher_erreur(str(e))
            return None

    # ----- interne -----

    def _changer_statut(self, compte_id: int | None, action: Callable[[int], None],
                        message: str) -> bool:
        if compte_id is None:
            return self._erreur("Sélectionnez d'abord un compte")
        try:
            action(compte_id)
        except KampusBankError as e:
            return self._erreur(str(e))
        self._navigateur.afficher_info(message)
        return True

    def _erreur(self, message: str) -> bool:
        self._navigateur.afficher_erreur(message)
        return False
