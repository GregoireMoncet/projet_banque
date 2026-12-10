from datetime import datetime
from decimal import Decimal

from kampusbank.domaine.compte_bancaire import CompteBancaire
from kampusbank.domaine.exceptions import CompteIntrouvableError, SoldeNonNulError
from kampusbank.domaine.fabrique_comptes import creer_compte, types_disponibles
from kampusbank.domaine.iban import generer_iban
from kampusbank.persistance.depot import Depot
from kampusbank.service.session import Session
