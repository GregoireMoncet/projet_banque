"""Tests propres à MySQL (EC6, RG11) ; sautés sans serveur (voir config_mysql).

Le contrat commun à tous les dépôts est vérifié dans test_persistance_json.py.
"""

from dataclasses import replace
from datetime import datetime
from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest

from kampusbank.assemblage import construire_services, creer_depot
from kampusbank.config.configuration import Configuration
from kampusbank.demonstration import MOT_DE_PASSE, remplir
from kampusbank.domaine import exceptions
from kampusbank.domaine.enums import TypeTransaction
from kampusbank.domaine.transaction import Transaction
from tests.conftest import RACINE, executer_sql


def test_tous_les_services_fonctionnent_sans_modification(config_mysql: Configuration,
                                                          tmp_path: Path) -> None:
    """EC6 : le même scénario donne le même résultat en MySQL et en JSON."""
    json_ = replace(config_mysql, type_persistance="json", fichier_donnees=tmp_path / "d.json")
    for config in (config_mysql, json_):
        remplir(creer_depot(config), config)
    en_base, en_json = creer_depot(config_mysql), creer_depot(json_)

    assert en_base.lister_transactions() == en_json.lister_transactions()
    assert [(type(c), c.solde, c.statut, c.date_creation) for c in en_base.lister_comptes()] == [
        (type(c), c.solde, c.statut, c.date_creation) for c in en_json.lister_comptes()]
    assert [replace(u, mot_de_passe_hash="") for u in en_base.lister_users()] == [
        replace(u, mot_de_passe_hash="") for u in en_json.lister_users()]


def test_rg11_erreur_sql_au_milieu_rien_n_est_enregistre(config_mysql: Configuration) -> None:
    depot = creer_depot(config_mysql)
    remplir(depot, config_mysql)
    compte, avant = depot.lister_comptes()[0], depot.lister_transactions()
    solde = compte.solde
    compte.crediter(Decimal("10.00"))
    trop_long = Transaction(type=TypeTransaction.DEPOT, montant=Decimal("10.00"),
                            date=datetime(2026, 12, 1), compte_destinataire_id=compte.id,
                            libelle="x" * 300)
    with pytest.raises(exceptions.PersistanceError):
        depot.enregistrer_operation([compte], [trop_long])  # l'UPDATE passe, l'INSERT échoue
    assert depot.lister_comptes()[0].solde == solde
    assert depot.lister_transactions() == avant


def test_id_d_un_compte_supprime_jamais_reutilise(config_mysql: Configuration) -> None:
    remplir(creer_depot(config_mysql), config_mysql)
    services = construire_services(config_mysql)
    services.auth.connecter("camille.moreau@exemple.fr", MOT_DE_PASSE)
    dernier = services.comptes.ouvrir_compte("PEL").id
    services.comptes.supprimer_compte(dernier)
    assert services.comptes.ouvrir_compte("PEL").id > dernier


def test_base_inaccessible(config_mysql: Configuration) -> None:
    absente = replace(config_mysql, mysql=replace(config_mysql.mysql, base="base_absente"))
    with pytest.raises(exceptions.PersistanceError, match="base_absente"):
        creer_depot(absente)


def test_reconnexion_si_le_serveur_ferme_la_connexion(config_mysql: Configuration,
                                                      serveur_mysql: Any) -> None:
    """MySQL ferme les connexions inactives : l'application doit continuer à marcher."""
    depot = creer_depot(config_mysql)
    serveur_mysql.execute("SELECT id FROM information_schema.processlist"
                          " WHERE db = 'kampusbank_test' AND id <> CONNECTION_ID()")
    for (id_,) in serveur_mysql.fetchall():
        serveur_mysql.execute(f"KILL {id_}")
    assert depot.lister_users() == []


def test_script_donnees_de_test(config_mysql: Configuration, serveur_mysql: Any) -> None:
    """sql/donnees_test.sql se charge et permet de se connecter."""
    executer_sql(serveur_mysql, RACINE / "sql" / "donnees_test.sql")
    services = construire_services(config_mysql)
    services.auth.connecter("admin@kampusbank.fr", "Admin1234")
    chiffres = services.admin.statistiques()
    assert chiffres.nb_clients >= 5
    assert chiffres.nb_comptes >= 10
    assert len(creer_depot(config_mysql).lister_transactions()) >= 30
    assert services.auth.connecter("camille.moreau@exemple.fr", MOT_DE_PASSE).prenom == "Camille"
