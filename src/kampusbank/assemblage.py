from pathlib import Path

from kampusbank.config.configuration import Configuration, charger_configuration
from kampusbank.persistance.depot import Depot
from kampusbank.persistance.depot_json import DepotJson
from kampusbank.service.auth_service import AuthService
from kampusbank.service.client_service import ClientService
from kampusbank.service.compte_service import CompteService
from kampusbank.service.operation_service import OperationService
from kampusbank.service.historique_service import HistoriqueService
from kampusbank.service.admin_service import AdminService
from kampusbank.service.session import Session
from kampusbank.ihm.application import Application
