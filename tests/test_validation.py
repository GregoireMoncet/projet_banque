from datetime import date, datetime
from decimal import Decimal

import pytest

from kampusbank.domaine import exceptions
from kampusbank.domaine.validation import (
    valider_email,
    valider_telephone,
    valider_mot_de_passe,
)

def test_valider_email():
    with pytest.raises(exceptions.EmailInvalideError):
        valider_email("invalid-email")

def test_valider_telephone():
    with pytest.raises(exceptions.TelephoneInvalideError):
        valider_telephone("12345")

def test_valider_mot_de_passe():
    with pytest.raises(exceptions.MotDePasseInvalideError):
        valider_mot_de_passe("password")

