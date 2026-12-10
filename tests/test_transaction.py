from dataclasses import FrozenInstanceError
from datetime import datetime
from decimal import Decimal

import pytest

from kampusbank.domaine import exceptions
from kampusbank.domaine.enums import TypeTransaction
from kampusbank.domaine.transaction import Transaction

DATE = datetime(2026, 1, 1, 12, 0)


def test_transaction_immuable() -> None:
    t = Transaction(type=TypeTransaction.DEPOT, montant=Decimal(10), date=DATE,
                    compte_destinataire_id=1)
    with pytest.raises(FrozenInstanceError):
        t.montant = Decimal(1000)  # type: ignore[misc]


def test_libelle_facultatif() -> None:
    t = Transaction(type=TypeTransaction.DEPOT, montant=Decimal(10), date=DATE,
                    compte_destinataire_id=1)
    assert t.libelle == ""


@pytest.mark.parametrize("montant", ["0", "-1", "1.001"])
def test_rg17_montant_invalide(montant: str) -> None:
    with pytest.raises(exceptions.MontantInvalideError):
        Transaction(type=TypeTransaction.DEPOT, montant=Decimal(montant), date=DATE,
                    compte_destinataire_id=1)


@pytest.mark.parametrize(
    ("type_", "source", "destinataire"),
    [
        (TypeTransaction.DEPOT, 1, None),  # dépôt sans destinataire
        (TypeTransaction.RETRAIT, None, 1),  # retrait sans source
        (TypeTransaction.VIREMENT_EMIS, 1, None),
        (TypeTransaction.VIREMENT_RECU, 1, 1),  # vers lui-même
        (TypeTransaction.ANNULATION, 1, 2),  # deux comptes
    ],
)
def test_comptes_incoherents(type_: TypeTransaction, source: int | None,
                             destinataire: int | None) -> None:
    with pytest.raises(exceptions.TransactionInvalideError):
        Transaction(type=type_, montant=Decimal(10), date=DATE, compte_source_id=source,
                    compte_destinataire_id=destinataire, transaction_annulee_id=5)


def test_annulation_sans_reference_refusee() -> None:
    with pytest.raises(exceptions.TransactionInvalideError):
        Transaction(type=TypeTransaction.ANNULATION, montant=Decimal(10), date=DATE,
                    compte_destinataire_id=1)


@pytest.mark.parametrize(
    ("type_", "source", "destinataire", "compte", "credit"),
    [
        (TypeTransaction.DEPOT, None, 1, 1, True),
        (TypeTransaction.RETRAIT, 1, None, 1, False),
        (TypeTransaction.VIREMENT_EMIS, 1, 2, 1, False),
        (TypeTransaction.VIREMENT_RECU, 1, 2, 2, True),
        (TypeTransaction.ANNULATION, None, 3, 3, True),
        (TypeTransaction.ANNULATION, 3, None, 3, False),
    ],
)
def test_compte_concerne_et_sens(type_: TypeTransaction, source: int | None,
                                 destinataire: int | None, compte: int, credit: bool) -> None:
    t = Transaction(type=type_, montant=Decimal(10), date=DATE, compte_source_id=source,
                    compte_destinataire_id=destinataire, transaction_annulee_id=9)
    assert t.compte_id == compte
    assert t.est_credit is credit
    assert t.montant_signe == (Decimal(10) if credit else Decimal(-10))
