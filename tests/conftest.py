from datetime import date, datetime, timedelta
from decimal import Decimal

import pytest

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
