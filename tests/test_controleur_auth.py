"""Tests du contrôleur, sans fenêtre Tkinter grâce à un faux navigateur (EC8)."""

import pytest

from kampusbank.domaine.user import User
from kampusbank.ihm.controleurs.controleur_auth import ControleurAuth
from kampusbank.service.auth_service import AuthService
from kampusbank.service.session import Session
from tests.conftest import MOT_DE_PASSE


class FauxNavigateur:
    """Enregistre ce que le contrôleur demande d'afficher."""

    def __init__(self) -> None:
        self.ecran = ""
        self.utilisateur: User | None = None
        self.erreurs: list[str] = []
        self.infos: list[str] = []

    def afficher_connexion(self) -> None:
        self.ecran = "connexion"

    def afficher_inscription(self) -> None:
        self.ecran = "inscription"

    def afficher_tableau_bord(self, utilisateur: User) -> None:
        self.ecran = "tableau_bord"
        self.utilisateur = utilisateur

    def afficher_erreur(self, message: str) -> None:
        self.erreurs.append(message)

    def afficher_info(self, message: str) -> None:
        self.infos.append(message)


@pytest.fixture
def nav() -> FauxNavigateur:
    return FauxNavigateur()


@pytest.fixture
def controleur(auth: AuthService, nav: FauxNavigateur) -> ControleurAuth:
    return ControleurAuth(auth, nav)


def saisir_inscription(controleur: ControleurAuth, date_naissance: str = "17/05/2000",
                       confirmation: str = MOT_DE_PASSE, telephone: str = "0612345678") -> None:
    controleur.inscrire("Durand", "Chloé", "chloe@exemple.fr", telephone, "3 rue Nice",
                        date_naissance, MOT_DE_PASSE, confirmation)


def test_connexion_reussie_affiche_tableau_bord(controleur: ControleurAuth,
                                                nav: FauxNavigateur, client: User) -> None:
    controleur.connecter(client.email, MOT_DE_PASSE)
    assert nav.ecran == "tableau_bord"
    assert nav.utilisateur == client
    assert nav.erreurs == []


def test_connexion_echouee_affiche_le_message(controleur: ControleurAuth,
                                             nav: FauxNavigateur, client: User) -> None:
    controleur.connecter(client.email, "Mauvais123")
    assert nav.ecran == ""
    assert nav.erreurs == ["Identifiants invalides"]


def test_inscription_reussie_revient_a_la_connexion(controleur: ControleurAuth,
                                                   nav: FauxNavigateur) -> None:
    saisir_inscription(controleur)
    assert nav.erreurs == []
    assert len(nav.infos) == 1
    assert nav.ecran == "connexion"


def test_inscription_date_mal_saisie(controleur: ControleurAuth, nav: FauxNavigateur) -> None:
    saisir_inscription(controleur, date_naissance="2000-05-17")
    assert "JJ/MM/AAAA" in nav.erreurs[0]


def test_inscription_confirmation_differente(controleur: ControleurAuth,
                                            nav: FauxNavigateur) -> None:
    saisir_inscription(controleur, confirmation="Autre12345")
    assert nav.erreurs == ["Les deux mots de passe ne correspondent pas"]


def test_inscription_regle_metier_violee(controleur: ControleurAuth, nav: FauxNavigateur) -> None:
    saisir_inscription(controleur, telephone="123")
    assert "10 chiffres" in nav.erreurs[0]
    assert nav.ecran == ""


def test_deconnexion(controleur: ControleurAuth, nav: FauxNavigateur, session: Session,
                     client: User) -> None:
    controleur.connecter(client.email, MOT_DE_PASSE)
    controleur.deconnecter()
    assert session.utilisateur is None
    assert nav.ecran == "connexion"


def test_navigation_entre_ecrans(controleur: ControleurAuth, nav: FauxNavigateur) -> None:
    controleur.aller_inscription()
    assert nav.ecran == "inscription"
    controleur.aller_connexion()
    assert nav.ecran == "connexion"
