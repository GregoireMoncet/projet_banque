"""Hachage des mots de passe avec bcrypt (RG1) : le seul module qui utilise bcrypt."""

import bcrypt

from kampusbank.domaine.validation import TAILLE_MAX_MOT_DE_PASSE


def hacher(mot_de_passe: str) -> str:
    """Renvoie le hachage du mot de passe, avec un sel différent à chaque appel."""
    return bcrypt.hashpw(mot_de_passe.encode(), bcrypt.gensalt()).decode()


def verifier(mot_de_passe: str, mot_de_passe_hash: str) -> bool:
    """Indique si le mot de passe correspond au hachage enregistré."""
    octets = mot_de_passe.encode()
    if len(octets) > TAILLE_MAX_MOT_DE_PASSE:  # bcrypt lèverait une ValueError
        return False
    return bcrypt.checkpw(octets, mot_de_passe_hash.encode())
