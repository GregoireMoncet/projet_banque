"""Modification des informations personnelles, partagée par le client et l'administrateur."""

from dataclasses import replace
from datetime import date

from kampusbank.domaine import validation
from kampusbank.domaine.exceptions import EmailDejaUtiliseError
from kampusbank.domaine.user import User
from kampusbank.persistance.depot import Depot


def enregistrer_profil(
    depot: Depot,
    utilisateur: User,
    nom: str,
    prenom: str,
    email: str,
    telephone: str,
    adresse: str,
    date_naissance: date,
    aujourd_hui: date,
) -> User:
    """Valide (RG14, RG15) puis enregistre le profil ; renvoie l'utilisateur modifié."""
    email = validation.normaliser_email(email)
    validation.valider_infos_personnelles(
        nom, prenom, email, telephone, adresse, date_naissance, aujourd_hui
    )

    existant = depot.trouver_user_par_email(email)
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
    depot.mettre_a_jour_user(modifie)
    return modifie
