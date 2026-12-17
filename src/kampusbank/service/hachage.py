import bcrypt


def hacher(mot_de_passe: str) -> str:
    """Hache un mot de passe avec bcrypt (RG1)."""
    return bcrypt.hashpw(mot_de_passe.encode(), bcrypt.gensalt()).decode()


def verifier(mot_de_passe: str, mot_de_passe_hash: str) -> bool:
    """Indique si le mot de passe correspond au hachage enregistré."""
    return bcrypt.checkpw(mot_de_passe.encode(), mot_de_passe_hash.encode())