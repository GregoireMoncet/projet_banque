import json
from datetime import date, datetime
from decimal import Decimal
from pathlib import Path
from typing import Any

from kampusbank.domaine.compte_bancaire import CompteBancaire
from kampusbank.domaine.enums import StatutCompte, TypeTransaction
from kampusbank.domaine.fabrique_comptes import creer_compte
from kampusbank.domaine.transaction import Transaction
from kampusbank.domaine.user import User
from kampusbank.persistance.depot import Depot
