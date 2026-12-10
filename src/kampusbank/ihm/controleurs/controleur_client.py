from kampusbank.domaine import validation
from kampusbank.domaine.exceptions import KampusBankError
from kampusbank.ihm.controleurs.navigation import Navigateur
from kampusbank.ihm.controleurs.presentation import FicheProfil, fiche_profil
from kampusbank.service.client_service import ClientService


class ControleurClient:
    """Contrôleur du profil du client connecté (MVC, EC8)."""

    def __init__(self, clients: ClientService, navigateur: Navigateur) -> None:
        self._clients = clients
        self._navigateur = navigateur

    def profil(self) -> FicheProfil | None:
        """Informations personnelles prêtes à afficher (None si personne n'est connecté)."""
        try:
            return fiche_profil(self._clients.mon_profil())
        except KampusBankError as e:
            self._navigateur.afficher_erreur(str(e))
            return None

    def modifier_profil(self, nom: str, prenom: str, email: str, telephone: str,
                        adresse: str, date_naissance: str) -> bool:
        """Enregistre le profil saisi ; renvoie True en cas de succès."""
        try:
            self._clients.modifier_profil(
                nom=nom,
                prenom=prenom,
                email=email,
                telephone=telephone.strip(),
                adresse=adresse,
                date_naissance=validation.convertir_date(date_naissance),
            )
        except KampusBankError as e:
            self._navigateur.afficher_erreur(str(e))
            return False
        self._navigateur.afficher_info("Profil mis à jour")
        return True
