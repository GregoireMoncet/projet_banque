import re
from decimal import Decimal, InvalidOperation

from kampusbank.domaine.exceptions import (
    EmailInvalideError,
    MontantInvalideError,
    MotDePasseInvalideError,
    TelephoneInvalideError,
)
def valider_email(email: str) -> None: 
    if not re.fullmatch(r"[^@]+@[^@]+\.[^@]+", email):
        raise EmailInvalideError()
def valider_telephone(tel: str) -> None: 
    if not re.fullmatch(r"\d{10}", tel):
        raise TelephoneInvalideError()
def valider_mot_de_passe(mdp: str) -> None: 
    if not re.fullmatch(r"(?=.*[A-Z])(?=.*\d).{8,}", mdp):
        raise MotDePasseInvalideError()
def valider_montant(montant: Decimal) -> None:
    try:
        if montant <= 0:
            raise MontantInvalideError()
    except InvalidOperation:
        raise MontantInvalideError()
    