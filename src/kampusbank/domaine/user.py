from dataclasses import dataclass
from datetime import date


@dataclass
class User:
    nom: str
    prenom: str
    email: str
    telephone: str
    adresse: str
    date_naissance: date
    mot_de_passe_hash: str
    admin: bool = False
    id: int = 0