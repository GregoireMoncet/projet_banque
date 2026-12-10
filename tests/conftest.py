from datetime import date, datetime, timedelta

import pytest

from kampusbank.domaine.user import User
from kampusbank.persistance.depot_memoire import DepotMemoire
from kampusbank.service.auth_service import AuthService
from kampusbank.service.session import Session

MOT_DE_PASSE = "Motdepasse1"


class FausseHorloge:
    """Horloge contrôlée par les tests : évite d'attendre 15 vraies minutes (RG3)."""

    def __init__(self) -> None:
        self.maintenant = datetime(2026, 1, 1, 12, 0)

    def __call__(self) -> datetime:
        return self.maintenant

    def avancer(self, minutes: int) -> None:
        self.maintenant += timedelta(minutes=minutes)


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
