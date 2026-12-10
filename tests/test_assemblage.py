from dataclasses import replace
from pathlib import Path

import pytest

from kampusbank.assemblage import construire_services
from kampusbank.config.configuration import Configuration, charger_configuration
from kampusbank.domaine import exceptions

CONFIG_PROJET = Path(__file__).parent.parent / "kampusbank.toml"


@pytest.fixture
def config() -> Configuration:
    return charger_configuration(CONFIG_PROJET)


def test_admin_initial_cree_et_peut_se_connecter(config: Configuration) -> None:
    services = construire_services(config)
    admin = services.auth.connecter(config.admin_initial.email, config.admin_initial.mot_de_passe)
    assert admin.admin is True
    assert services.session.exiger_admin() == admin


def test_type_de_persistance_inconnu(config: Configuration) -> None:
    with pytest.raises(exceptions.ConfigurationError):
        construire_services(replace(config, type_persistance="papier"))
