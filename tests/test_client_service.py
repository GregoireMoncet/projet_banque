"""Tests de la modification du profil (EC5 : mêmes règles qu'à l'inscription)."""

from datetime import date

import pytest

from kampusbank.domaine import exceptions
from kampusbank.domaine.user import User
from kampusbank.persistance.depot_memoire import DepotMemoire
from kampusbank.service.auth_service import AuthService
from kampusbank.service.client_service import ClientService
from kampusbank.service.session import Session
from tests.conftest import MOT_DE_PASSE


def modifier(clients: ClientService, email: str = "alice.d@exemple.fr",
             telephone: str = "0700000000", nom: str = "Durand") -> User:
    return clients.modifier_profil(nom, "Alice", email, telephone, "5 avenue de Lyon",
                                   date(2000, 5, 17))


def test_mon_profil(clients: ClientService, client_connecte: User) -> None:
    assert clients.mon_profil() == client_connecte


def test_modifier_profil(clients: ClientService, depot: DepotMemoire, session: Session,
                         client_connecte: User) -> None:
    modifie = modifier(clients, email="  Alice.D@Exemple.fr ")
    assert modifie.nom == "Durand"
    assert modifie.email == "alice.d@exemple.fr"
    assert depot.trouver_user(client_connecte.id) == modifie
    assert session.utilisateur == modifie
    assert modifie.mot_de_passe_hash == client_connecte.mot_de_passe_hash


def test_connexion_avec_le_nouvel_email(clients: ClientService, auth: AuthService,
                                        client_connecte: User) -> None:
    modifier(clients)
    auth.deconnecter()
    assert auth.connecter("alice.d@exemple.fr", MOT_DE_PASSE).nom == "Durand"


def test_garder_son_propre_email(clients: ClientService, client_connecte: User) -> None:
    assert modifier(clients, email=client_connecte.email).email == client_connecte.email


def test_rg14_email_d_un_autre_client(clients: ClientService, client_connecte: User,
                                      autre_client: User) -> None:
    with pytest.raises(exceptions.EmailDejaUtiliseError):
        modifier(clients, email=autre_client.email)


@pytest.mark.parametrize(
    ("champs", "erreur"),
    [
        ({"email": "pas-un-email"}, exceptions.EmailInvalideError),
        ({"telephone": "123"}, exceptions.TelephoneInvalideError),
        ({"nom": " "}, exceptions.ChampObligatoireError),
    ],
)
def test_memes_regles_qu_a_l_inscription(clients: ClientService, depot: DepotMemoire,
                                         client_connecte: User, champs: dict[str, str],
                                         erreur: type[Exception]) -> None:
    with pytest.raises(erreur):
        modifier(clients, **champs)
    assert depot.trouver_user(client_connecte.id) == client_connecte  # rien n'a changé


def test_modifier_profil_sans_connexion(clients: ClientService) -> None:
    with pytest.raises(exceptions.NonConnecteError):
        modifier(clients)
