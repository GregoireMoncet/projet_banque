"""Données de démonstration : quantités demandées par le cahier des charges et cohérence."""

from collections import defaultdict
from dataclasses import replace
from datetime import datetime
from decimal import Decimal
from pathlib import Path

import pytest

from kampusbank import demo
from kampusbank.assemblage import creer_depot
from kampusbank.config.configuration import Configuration, charger_configuration
from kampusbank.domaine import exceptions
from kampusbank.domaine.enums import StatutCompte, TypeTransaction

CONFIG_PROJET = Path(__file__).parent.parent / "kampusbank.toml"


@pytest.fixture
def config(tmp_path: Path) -> Configuration:
    return replace(charger_configuration(CONFIG_PROJET), type_persistance="json",
                   fichier_donnees=tmp_path / "demo.json")


def test_quantites_demandees(config: Configuration) -> None:
    demo.remplir(config)
    depot = creer_depot(config)  # relu depuis le fichier
    users = depot.lister_users()
    assert sum(u.admin for u in users) >= 1
    assert sum(not u.admin for u in users) >= 5
    assert len(depot.lister_comptes()) >= 10
    assert len(depot.lister_transactions()) >= 30


def test_donnees_variees_et_coherentes(config: Configuration) -> None:
    """Chaque type d'opération est présent et l'historique explique chaque solde."""
    demo.remplir(config)
    depot = creer_depot(config)
    transactions, comptes = depot.lister_transactions(), depot.lister_comptes()
    soldes: defaultdict[int, Decimal] = defaultdict(Decimal)
    for transaction in transactions:
        soldes[transaction.compte_id] += transaction.montant_signe

    assert {t.type for t in transactions} == set(TypeTransaction)
    assert {c.statut for c in comptes} == set(StatutCompte)
    assert all(c.solde == soldes[c.id] for c in comptes)
    assert all(t.date < datetime.now() for t in transactions)


def test_clients_de_demo_peuvent_se_connecter(config: Configuration) -> None:
    services = demo.remplir(config)
    for client in demo.CLIENTS:
        assert services.auth.connecter(client[2], demo.MOT_DE_PASSE).admin is False


def test_refuse_de_melanger_avec_des_clients_existants(config: Configuration) -> None:
    demo.remplir(config)
    avant = config.fichier_donnees.read_bytes()
    with pytest.raises(exceptions.PersistanceError):
        demo.remplir(config)
    assert config.fichier_donnees.read_bytes() == avant
