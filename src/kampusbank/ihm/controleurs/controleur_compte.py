from kampusbank.domaine.compte_bancaire import ZERO
from kampusbank.domaine.exceptions import KampusBankError
from kampusbank.ihm.controleurs.navigation import Navigateur
from kampusbank.ihm.controleurs.presentation import (
    LigneCompte,
    formater_montant,
    ligne_compte,
)
from kampusbank.service.compte_service import CompteService


class ControleurCompte:
    """Contrôleur de la gestion des comptes du client (MVC, EC8)."""

    def __init__(self, comptes: CompteService, navigateur: Navigateur) -> None:
        self._comptes = comptes
        self._navigateur = navigateur

    def lister(self) -> list[LigneCompte]:
        """Comptes du client connecté, prêts à afficher."""
        try:
            return [ligne_compte(c) for c in self._comptes.mes_comptes()]
        except KampusBankError as e:
            self._navigateur.afficher_erreur(str(e))
            return []

    def solde_total(self) -> str:
        """Somme des soldes du client connecté, prête à afficher."""
        try:
            comptes = self._comptes.mes_comptes()
        except KampusBankError as e:
            self._navigateur.afficher_erreur(str(e))
            return ""
        return formater_montant(sum((c.solde for c in comptes), ZERO))

    def types_disponibles(self) -> dict[str, str]:
        """Types de compte que l'on peut ouvrir : {code: libellé}."""
        return self._comptes.types_disponibles()

    def ouvrir(self, code_type: str) -> bool:
        """Ouvre un compte ; renvoie True en cas de succès."""
        try:
            compte = self._comptes.ouvrir_compte(code_type)
        except KampusBankError as e:
            self._navigateur.afficher_erreur(str(e))
            return False
        self._navigateur.afficher_info(f"{compte.libelle()} ouvert : {compte.iban}")
        return True

    def supprimer(self, compte_id: int | None) -> bool:
        """Supprime un compte après confirmation ; renvoie True s'il a été supprimé."""
        if compte_id is None:
            self._navigateur.afficher_erreur("Sélectionnez d'abord un compte")
            return False
        try:
            compte = self._comptes.detail_compte(compte_id)
            if not self._navigateur.confirmer(
                f"Supprimer définitivement le compte {compte.iban} ?"
            ):
                return False
            self._comptes.supprimer_compte(compte_id)
        except KampusBankError as e:
            self._navigateur.afficher_erreur(str(e))
            return False
        self._navigateur.afficher_info("Compte supprimé")
        return True
