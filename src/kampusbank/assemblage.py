"""Module d'assemblage : le seul endroit où les objets sont créés et reliés.

Injection des dépendances par le constructeur, sans bibliothèque.
"""

from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

from kampusbank.config.configuration import (
    FICHIER_PAR_DEFAUT,
    Configuration,
    charger_configuration,
)
from kampusbank.domaine.exceptions import ConfigurationError
from kampusbank.ihm.application import Application
from kampusbank.ihm.controleurs.controleur_admin import ControleurAdmin
from kampusbank.ihm.controleurs.controleur_auth import ControleurAuth
from kampusbank.ihm.controleurs.controleur_client import ControleurClient
from kampusbank.ihm.controleurs.controleur_compte import ControleurCompte
from kampusbank.ihm.controleurs.controleur_historique import ControleurHistorique
from kampusbank.ihm.controleurs.controleur_operation import ControleurOperation
from kampusbank.ihm.controleurs.ensemble import Controleurs
from kampusbank.ihm.controleurs.navigation import Navigateur
from kampusbank.persistance.depot import Depot
from kampusbank.persistance.depot_json import DepotJson
from kampusbank.persistance.depot_memoire import DepotMemoire
from kampusbank.service.admin_service import AdminService
from kampusbank.service.auth_service import AuthService
from kampusbank.service.client_service import ClientService
from kampusbank.service.compte_service import CompteService
from kampusbank.service.historique_service import HistoriqueService
from kampusbank.service.operation_service import OperationService
from kampusbank.service.session import Session


def _creer_depot_mysql(config: Configuration) -> Depot:
    """Import tardif : PyMySQL n'est nécessaire que si MySQL est choisi."""
    try:
        from kampusbank.persistance.depot_mysql import DepotMysql
    except ImportError as e:
        raise ConfigurationError(
            'PyMySQL n\'est pas installé : python -m pip install -e ".[mysql]"'
        ) from e
    p = config.mysql
    return DepotMysql(p.hote, p.port, p.utilisateur, p.mot_de_passe, p.base)


# Ajouter un type de persistance = ajouter une entrée ici (EC6).
FABRIQUES_DEPOT: dict[str, Callable[[Configuration], Depot]] = {
    "memoire": lambda _config: DepotMemoire(),
    "json": lambda config: DepotJson(config.fichier_donnees),
    "mysql": _creer_depot_mysql,
}


@dataclass
class Services:
    """Services métier de l'application, prêts à l'emploi."""

    session: Session
    auth: AuthService
    clients: ClientService
    comptes: CompteService
    operations: OperationService
    historique: HistoriqueService
    admin: AdminService


def creer_depot(config: Configuration) -> Depot:
    """Crée le dépôt choisi dans la configuration."""
    fabrique = FABRIQUES_DEPOT.get(config.type_persistance)
    if fabrique is None:
        raise ConfigurationError(
            f"Type de persistance inconnu : « {config.type_persistance} » "
            f"(possibles : {', '.join(FABRIQUES_DEPOT)})"
        )
    return fabrique(config)


def construire_services(
    config: Configuration, horloge: Callable[[], datetime] = datetime.now
) -> Services:
    """Crée le dépôt, la session et les services, puis l'administrateur initial."""
    depot = creer_depot(config)
    session = Session()
    auth = AuthService(
        depot,
        session,
        max_echecs=config.max_echecs_connexion,
        duree_blocage=config.duree_blocage,
        horloge=horloge,
    )
    admin = config.admin_initial
    auth.creer_admin_si_absent(
        nom=admin.nom,
        prenom=admin.prenom,
        email=admin.email,
        telephone=admin.telephone,
        adresse=admin.adresse,
        date_naissance=admin.date_naissance,
        mot_de_passe=admin.mot_de_passe,
    )
    return Services(
        session=session,
        auth=auth,
        clients=ClientService(depot, session, horloge),
        comptes=CompteService(depot, session, horloge),
        operations=OperationService(
            depot,
            session,
            montant_minimum=config.montant_minimum,
            plafond_retrait=config.plafond_retrait,
            horloge=horloge,
        ),
        historique=HistoriqueService(depot, session),
        admin=AdminService(depot, session, horloge),
    )


def construire_application(chemin_config: Path = FICHIER_PAR_DEFAUT) -> Application:
    """Assemble toute l'application et renvoie la fenêtre prête à afficher."""
    services = construire_services(charger_configuration(chemin_config))
    application = Application()
    application.brancher(construire_controleurs(services, application))
    application.afficher_connexion()
    return application


def construire_controleurs(services: Services, navigateur: Navigateur) -> Controleurs:
    """Crée les contrôleurs de l'interface à partir des services."""
    return Controleurs(
        auth=ControleurAuth(services.auth, navigateur),
        client=ControleurClient(services.clients, navigateur),
        comptes=ControleurCompte(services.comptes, navigateur),
        operations=ControleurOperation(services.operations, navigateur),
        historique=ControleurHistorique(services.historique, services.comptes, navigateur),
        admin=ControleurAdmin(services.admin, navigateur),
    )
