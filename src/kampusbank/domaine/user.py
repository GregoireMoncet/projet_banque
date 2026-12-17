from dataclasses import dataclass
from datetime import date


@dataclass
class User:
    """Utilisateur de la banque : client, ou administrateur si admin vaut True.

    L'identifiant vaut 0 tant que l'utilisateur n'est pas enregistré par un dépôt.
    """

    nom: str
    prenom: str
    email: str
    telephone: str
    adresse: str
    date_naissance: date
    mot_de_passe_hash: str
    admin: bool = False
    id: int = 0
