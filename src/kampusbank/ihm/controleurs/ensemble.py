from dataclasses import dataclass

from kampusbank.ihm.controleurs.controleur_admin import ControleurAdmin
from kampusbank.ihm.controleurs.controleur_auth import ControleurAuth
from kampusbank.ihm.controleurs.controleur_client import ControleurClient
from kampusbank.ihm.controleurs.controleur_compte import ControleurCompte
from kampusbank.ihm.controleurs.controleur_historique import ControleurHistorique
from kampusbank.ihm.controleurs.controleur_operation import ControleurOperation


@dataclass(frozen=True)
class Controleurs:
    """Tous les contrôleurs, transmis d'un bloc à la fenêtre par l'assemblage."""

    auth: ControleurAuth
    client: ControleurClient
    comptes: ControleurCompte
    operations: ControleurOperation
    historique: ControleurHistorique
    admin: ControleurAdmin | None = None  # None tant que l'assemblage ne fournit pas AdminService
