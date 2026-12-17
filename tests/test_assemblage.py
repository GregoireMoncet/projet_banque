from dataclasses import replace
from pathlib import Path

import pytest

from kampusbank.assemblage import construire_services, creer_depot
from kampusbank.config.configuration import Configuration, charger_configuration
from kampusbank.domaine import exceptions
from kampusbank.persistance.depot import Depot
from kampusbank.persistance.depot_json import DepotJson
from kampusbank.persistance.depot_memoire import DepotMemoire

CONFIG_PROJET = Path(__file__).parent.parent / "kampusbank.toml"


@pytest.fixture
def config(tmp_path: Path) -> Configuration:
    """Configuration du projet, mais avec un fichier de données temporaire (EC9)."""
    return replace(charger_configuration(CONFIG_PROJET),
                   fichier_donnees=tmp_path / "kampusbank.json")


def test_admin_initial_cree_et_peut_se_connecter(config: Configuration) -> None:
    services = construire_services(config)
    admin = services.auth.connecter(config.admin_initial.email, config.admin_initial.mot_de_passe)
    assert admin.admin is True
    assert services.session.exiger_admin() == admin


@pytest.mark.parametrize(("type_", "classe"), [("memoire", DepotMemoire), ("json", DepotJson)])
def test_ec6_depot_choisi_par_la_configuration(config: Configuration, type_: str,
                                               classe: type[Depot]) -> None:
    assert type(creer_depot(replace(config, type_persistance=type_))) is classe


def test_admin_initial_pas_recree_au_second_lancement(config: Configuration) -> None:
    json_ = replace(config, type_persistance="json")
    construire_services(json_)
    construire_services(json_)
    assert len(creer_depot(json_).lister_users()) == 1


def test_type_de_persistance_inconnu(config: Configuration) -> None:
    with pytest.raises(exceptions.ConfigurationError):
        construire_services(replace(config, type_persistance="papier"))
