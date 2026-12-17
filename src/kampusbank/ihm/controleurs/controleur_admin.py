from kampusbank.domaine.exceptions import KampusBankError
from kampusbank.ihm.controleurs.navigation import Navigateur
from kampusbank.ihm.controleurs.presentation import (
    FicheProfil,
    LigneClient,
    fiche_profil,
    ligne_client,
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
