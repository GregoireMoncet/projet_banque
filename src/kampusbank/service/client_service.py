from collections.abc import Callable
from dataclasses import replace
from datetime import date, datetime

from kampusbank.domaine import validation
from kampusbank.domaine.exceptions import EmailDejaUtiliseError
from kampusbank.domaine.user import User
from kampusbank.persistance.depot import Depot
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
        email = validation.normaliser_email(email)
        validation.valider_infos_personnelles(
            nom, prenom, email, telephone, adresse, date_naissance, self._horloge().date()
        )

        existant = self._depot.trouver_user_par_email(email)
        if existant is not None and existant.id != utilisateur.id:
            raise EmailDejaUtiliseError()

        modifie = replace(
            utilisateur,
            nom=nom.strip(),
            prenom=prenom.strip(),
            email=email,
            telephone=telephone,
            adresse=adresse.strip(),
            date_naissance=date_naissance,
        )
        self._depot.mettre_a_jour_user(modifie)
        self._session.ouvrir(modifie)  # la session reflète le nouveau profil
        return modifie
