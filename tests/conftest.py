import os
import re
from collections.abc import Iterator
from dataclasses import replace
from datetime import date, datetime, timedelta
from decimal import Decimal
from pathlib import Path
from typing import Any

import bcrypt
import pytest

from kampusbank.config.configuration import (
    Configuration,
    ParametresMysql,
    charger_configuration,
)
from kampusbank.domaine.compte_bancaire import CompteBancaire
from kampusbank.domaine.user import User
from kampusbank.persistance.depot_memoire import DepotMemoire
from kampusbank.service.auth_service import AuthService
from kampusbank.service.client_service import ClientService
from kampusbank.service.compte_service import CompteService
from kampusbank.service.historique_service import HistoriqueService
from kampusbank.service.operation_service import OperationService
from kampusbank.service.session import Session

MOT_DE_PASSE = "Motdepasse1"
RACINE = Path(__file__).parent.parent
_GENSALT = bcrypt.gensalt


@pytest.fixture(autouse=True)
def bcrypt_rapide(monkeypatch: pytest.MonkeyPatch) -> None:
    """Tests uniquement : bcrypt avec un coût minimal (4 au lieu de 12) pour aller vite.

    Le hachage reste un vrai hachage bcrypt ; seule sa lenteur volontaire est réduite.
    """
    monkeypatch.setattr(bcrypt, "gensalt", lambda: _GENSALT(rounds=4))


class FausseHorloge:
    """Horloge contrôlée par les tests : évite d'attendre 15 vraies minutes (RG3)."""

    def __init__(self) -> None:
        self.maintenant = datetime(2026, 1, 1, 12, 0)

    def __call__(self) -> datetime:
        return self.maintenant

    def avancer(self, minutes: int = 0, jours: int = 0) -> None:
        self.maintenant += timedelta(minutes=minutes, days=jours)


@pytest.fixture
def depot() -> DepotMemoire:
    return DepotMemoire()


@pytest.fixture
def session() -> Session:
    return Session()


@pytest.fixture
def horloge() -> FausseHorloge:
    return FausseHorloge()


@pytest.fixture
def auth(depot: DepotMemoire, session: Session, horloge: FausseHorloge) -> AuthService:
    return AuthService(
        depot,
        session,
        max_echecs=5,
        duree_blocage=timedelta(minutes=15),
        horloge=horloge,
    )


@pytest.fixture
def client(auth: AuthService) -> User:
    """Un client déjà inscrit (non connecté)."""
    return auth.inscrire(
        nom="Dupont",
        prenom="Alice",
        email="alice@exemple.fr",
        telephone="0612345678",
        adresse="1 rue de Paris, 75001 Paris",
        date_naissance=date(2000, 5, 17),
        mot_de_passe=MOT_DE_PASSE,
    )


# ---------- Jalon 2 : comptes et opérations ----------


@pytest.fixture
def client_connecte(auth: AuthService, client: User) -> User:
    """Le client de la fixture `client`, connecté."""
    return auth.connecter(client.email, MOT_DE_PASSE)


@pytest.fixture
def autre_client(auth: AuthService) -> User:
    """Un second client inscrit (non connecté)."""
    return auth.inscrire("Martin", "Bob", "bob@exemple.fr", "0698765432", "2 rue de Lyon",
                         date(1999, 1, 1), MOT_DE_PASSE)


@pytest.fixture
def comptes(depot: DepotMemoire, session: Session, horloge: FausseHorloge) -> CompteService:
    return CompteService(depot, session, horloge)


@pytest.fixture
def operations(depot: DepotMemoire, session: Session, horloge: FausseHorloge) -> OperationService:
    return OperationService(depot, session, montant_minimum=Decimal("1.00"),
                            plafond_retrait=Decimal("1000.00"), horloge=horloge)


@pytest.fixture
def historique(depot: DepotMemoire, session: Session) -> HistoriqueService:
    return HistoriqueService(depot, session)


@pytest.fixture
def clients(depot: DepotMemoire, session: Session, horloge: FausseHorloge) -> ClientService:
    return ClientService(depot, session, horloge)


@pytest.fixture
def courant(client_connecte: User, comptes: CompteService,
            operations: OperationService) -> CompteBancaire:
    """Compte courant du client connecté, approvisionné de 500,00 €."""
    compte = comptes.ouvrir_compte("COURANT")
    operations.deposer(compte.id, Decimal("500.00"), "Approvisionnement")
    return comptes.detail_compte(compte.id)


@pytest.fixture
def livret(client_connecte: User, comptes: CompteService) -> CompteBancaire:
    """Livret A vide du client connecté."""
    return comptes.ouvrir_compte("LIVRET_A")


@pytest.fixture
def compte_de_bob(auth: AuthService, session: Session, autre_client: User,
                  comptes: CompteService, client_connecte: User) -> CompteBancaire:
    """Compte courant vide de Bob ; à la fin, c'est de nouveau Alice qui est connectée."""
    session.ouvrir(autre_client)
    compte = comptes.ouvrir_compte("COURANT")
    session.ouvrir(client_connecte)
    return compte


# ---------- MySQL (facultatif) ----------


@pytest.fixture
def parametres_mysql() -> ParametresMysql:
    """Serveur MySQL de test ; le test est sauté s'il n'y en a pas.

    Indiquer le serveur dans la variable d'environnement KAMPUSBANK_TEST_MYSQL, sous la
    forme utilisateur:mot_de_passe@hote:port. Seule la base kampusbank_test est utilisée :
    elle est créée avant chaque test et supprimée après.
    """
    adresse = os.environ.get("KAMPUSBANK_TEST_MYSQL")
    if not adresse:
        pytest.skip("serveur MySQL de test non indiqué (KAMPUSBANK_TEST_MYSQL)")
    identifiants, _, serveur = adresse.rpartition("@")
    utilisateur, _, mot_de_passe = identifiants.partition(":")
    hote, _, port = serveur.partition(":")
    return ParametresMysql(hote, int(port or 3306), utilisateur, mot_de_passe, "kampusbank_test")


@pytest.fixture
def serveur_mysql(parametres_mysql: ParametresMysql) -> Iterator[Any]:
    """Curseur sur la base de test, vide, créée avec sql/schema.sql."""
    pymysql = pytest.importorskip("pymysql")
    p = parametres_mysql
    connexion = pymysql.connect(host=p.hote, port=p.port, user=p.utilisateur,
                                password=p.mot_de_passe, autocommit=True)
    with connexion, connexion.cursor() as curseur:
        curseur.execute("DROP DATABASE IF EXISTS kampusbank_test")
        executer_sql(curseur, RACINE / "sql" / "schema.sql")
        yield curseur
        curseur.execute("DROP DATABASE kampusbank_test")


@pytest.fixture
def config_mysql(serveur_mysql: Any, parametres_mysql: ParametresMysql) -> Configuration:
    """Configuration du projet, dirigée vers la base de test."""
    return replace(charger_configuration(RACINE / "kampusbank.toml"),
                   type_persistance="mysql", mysql=parametres_mysql)


def executer_sql(curseur: Any, script: Path) -> None:
    """Exécute un script du projet sur la base de test au lieu de la base kampusbank."""
    lignes = [re.sub(r"(^|\s)--\s.*", "", ligne)
              for ligne in script.read_text(encoding="utf-8").splitlines()]
    texte = re.sub(r"\bkampusbank;", "kampusbank_test;", "\n".join(lignes))
    texte = texte.replace("EXISTS kampusbank ", "EXISTS kampusbank_test ")
    for instruction in re.split(r";\s*(?:\n|$)", texte):
        if instruction.strip():
            curseur.execute(instruction)


# ---------- Interface : faux navigateur pour tester les contrôleurs sans fenêtre ----------


class FauxNavigateur:
    """Enregistre ce que les contrôleurs demandent d'afficher (implémente Navigateur)."""

    def __init__(self) -> None:
        self.ecran = ""
        self.erreurs: list[str] = []
        self.infos: list[str] = []
        self.questions: list[str] = []
        self.reponse = True  # réponse donnée aux demandes de confirmation

    def afficher_connexion(self) -> None:
        self.ecran = "connexion"

    def afficher_inscription(self) -> None:
        self.ecran = "inscription"

    def afficher_espace_client(self) -> None:
        self.ecran = "espace_client"

    def afficher_espace_admin(self) -> None:
        self.ecran = "espace_admin"

    def afficher_erreur(self, message: str) -> None:
        self.erreurs.append(message)

    def afficher_info(self, message: str) -> None:
        self.infos.append(message)

    def confirmer(self, message: str) -> bool:
        self.questions.append(message)
        return self.reponse


@pytest.fixture
def nav() -> FauxNavigateur:
    return FauxNavigateur()
