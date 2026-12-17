from collections.abc import Callable
from datetime import date, datetime

from kampusbank.domaine.user import User
from kampusbank.persistance.depot import Depot
from kampusbank.service.profil import enregistrer_profil
from kampusbank.service.session import Session


class ClientService:
    """Profil du client connecté."""

    def __init__(
        self,
        depot: Depot,
        session: Session,
        horloge: Callable[[], datetime] = datetime.now,
    ) -> None:
        self._depot = depot
        self._session = session
        self._horloge = horloge

    def mon_profil(self) -> User:
        """Informations personnelles de l'utilisateur connecté."""
        return self._session.exiger_connexion()

    def modifier_profil(
        self,
        nom: str,
        prenom: str,
        email: str,
        telephone: str,
        adresse: str,
        date_naissance: date,
    ) -> User:
        """Modifie les informations personnelles, avec les mêmes règles qu'à l'inscription."""
        utilisateur = self._session.exiger_connexion()
        modifie = enregistrer_profil(
            self._depot, utilisateur, nom, prenom, email, telephone, adresse, date_naissance,
            aujourd_hui=self._horloge().date(),
        )
        self._session.ouvrir(modifie)  # la session reflète le nouveau profil
        return modifie
