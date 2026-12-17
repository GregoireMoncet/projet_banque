"""Tests du jeu de données de démonstration (livrable 8.1)."""

from pathlib import Path

import pytest

from kampusbank.config.configuration import charger_configuration
from kampusbank.demonstration import MOT_DE_PASSE, ClientsDejaPresentsError, remplir
from kampusbank.domaine.enums import StatutCompte, TypeTransaction
from kampusbank.persistance.depot_json import DepotJson
from kampusbank.service import hachage

CONFIG = charger_configuration(Path(__file__).parent.parent / "kampusbank.toml")


def test_quantites_demandees_et_relecture(tmp_path: Path) -> None:
    fichier = tmp_path / "demo.json"
    remplir(DepotJson(fichier), CONFIG)
    depot = DepotJson(fichier)

    users = depot.lister_users()
    clients = [u for u in users if not u.admin]
    assert len(users) - len(clients) >= 1
    assert len(clients) >= 5
    assert len(depot.lister_comptes()) >= 10
    assert len(depot.lister_transactions()) >= 30
    assert all(hachage.verifier(MOT_DE_PASSE, c.mot_de_passe_hash) for c in clients)
    assert {t.type for t in depot.lister_transactions()} == set(TypeTransaction)
    assert {c.statut for c in depot.lister_comptes()} == set(StatutCompte)


def test_soldes_coherents_avec_l_historique(tmp_path: Path) -> None:
    depot = DepotJson(tmp_path / "demo.json")
    remplir(depot, CONFIG)
    for compte in depot.lister_comptes():
        mouvements = depot.transactions_du_compte(compte.id)
        assert compte.solde == sum(t.montant_signe for t in mouvements)


def test_ne_touche_pas_a_des_donnees_existantes(tmp_path: Path) -> None:
    fichier = tmp_path / "demo.json"
    remplir(DepotJson(fichier), CONFIG)
    avant = fichier.read_text(encoding="utf-8")
    with pytest.raises(ClientsDejaPresentsError):
        remplir(DepotJson(fichier), CONFIG)
    assert fichier.read_text(encoding="utf-8") == avant
