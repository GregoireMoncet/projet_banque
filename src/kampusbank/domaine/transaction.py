from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal

from kampusbank.domaine import validation
from kampusbank.domaine.enums import TypeTransaction
from kampusbank.domaine.exceptions import TransactionInvalideError


@dataclass(frozen=True, kw_only=True)
class Transaction:
    """Ligne de l'historique d'un compte. Immuable : une fois créée, elle ne change plus.

    Selon le type :
    - DEPOT : seul compte_destinataire_id est renseigné ;
    - RETRAIT : seul compte_source_id est renseigné ;
    - VIREMENT_EMIS / VIREMENT_RECU : les deux sont renseignés ;
    - ANNULATION : un seul est renseigné (destinataire si l'annulation recrédite
      le compte, source si elle le débite) et transaction_annulee_id est renseigné.
    """

    type: TypeTransaction
    montant: Decimal
    date: datetime
    compte_source_id: int | None = None
    compte_destinataire_id: int | None = None
    libelle: str = ""
    transaction_annulee_id: int | None = None
    id: int = 0

    def __post_init__(self) -> None:
        validation.valider_montant(self.montant)  # RG17
        self._verifier_comptes()

    def _verifier_comptes(self) -> None:
        source = self.compte_source_id is not None
        destinataire = self.compte_destinataire_id is not None
        match self.type:
            case TypeTransaction.DEPOT:
                valide = destinataire and not source
            case TypeTransaction.RETRAIT:
                valide = source and not destinataire
            case TypeTransaction.VIREMENT_EMIS | TypeTransaction.VIREMENT_RECU:
                valide = (
                    source and destinataire
                    and self.compte_source_id != self.compte_destinataire_id
                )
            case TypeTransaction.ANNULATION:
                valide = source != destinataire and self.transaction_annulee_id is not None
        if not valide:
            raise TransactionInvalideError(
                f"Comptes incohérents pour une transaction {self.type.value}"
            )

    @property
    def compte_id(self) -> int:
        """Compte dont l'historique contient cette transaction."""
        if self.type in (TypeTransaction.RETRAIT, TypeTransaction.VIREMENT_EMIS):
            assert self.compte_source_id is not None
            return self.compte_source_id
        if self.type is TypeTransaction.ANNULATION and self.compte_source_id is not None:
            return self.compte_source_id
        assert self.compte_destinataire_id is not None
        return self.compte_destinataire_id

    @property
    def est_credit(self) -> bool:
        """Vrai si la transaction augmente le solde de son compte."""
        return self.compte_id == self.compte_destinataire_id

    @property
    def montant_signe(self) -> Decimal:
        """Montant positif pour un crédit, négatif pour un débit (affichage)."""
        return self.montant if self.est_credit else -self.montant
