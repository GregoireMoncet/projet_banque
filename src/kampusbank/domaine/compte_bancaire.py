from abc import ABC, abstractmethod
from datetime import datetime
from decimal import Decimal

from kampusbank.domaine import validation
from kampusbank.domaine.enums import StatutCompte
from kampusbank.domaine.exceptions import CompteBloqueError, SoldeInsuffisantError

ZERO = Decimal("0.00")


class CompteBancaire(ABC):
    """Compte bancaire abstrait : CompteCourant, LivretA et PEL en héritent (EC2).

    Encapsulation (EC3) : les attributs sont privés et exposés en lecture seule ;
    le solde ne change que par crediter() et debiter(), qui garantissent
    qu'il ne devient jamais négatif.
    """

    def __init__(
        self,
        *,
        proprietaire_id: int,
        iban: str,
        date_creation: datetime,
        solde: Decimal = ZERO,
        statut: StatutCompte = StatutCompte.ACTIF,
        id: int = 0,
    ) -> None:
        if solde < 0:
            raise SoldeInsuffisantError("Le solde d'un compte ne peut pas être négatif")
        self._id = id
        self._proprietaire_id = proprietaire_id
        self._iban = iban
        self._solde = solde.quantize(validation.CENTIME)
        self._statut = statut
        self._date_creation = date_creation

    # ----- Ce que chaque type de compte doit définir -----

    @classmethod
    @abstractmethod
    def code(cls) -> str:
        """Code du type de compte, enregistré en base (ex. « COURANT »)."""

    @classmethod
    @abstractmethod
    def libelle(cls) -> str:
        """Nom du type de compte affiché à l'utilisateur."""

    # ----- Lecture seule -----

    @property
    def id(self) -> int:
        """Identifiant unique (0 tant que le compte n'est pas enregistré)."""
        return self._id

    @property
    def proprietaire_id(self) -> int:
        """Identifiant du client propriétaire."""
        return self._proprietaire_id

    @property
    def iban(self) -> str:
        """IBAN unique du compte (RG4)."""
        return self._iban

    @property
    def code_type(self) -> str:
        """Code du type de compte : COURANT, LIVRET_A, PEL..."""
        return self.code()

    @property
    def solde(self) -> Decimal:
        """Solde actuel, jamais négatif."""
        return self._solde

    @property
    def statut(self) -> StatutCompte:
        """ACTIF ou BLOQUE."""
        return self._statut

    @property
    def est_actif(self) -> bool:
        """Vrai si le compte peut effectuer des transactions."""
        return self._statut is StatutCompte.ACTIF

    @property
    def date_creation(self) -> datetime:
        """Date d'ouverture du compte."""
        return self._date_creation

    # ----- Modifications contrôlées -----

    def attribuer_id(self, id: int) -> None:
        """Fixe l'identifiant ; appelé une seule fois, par le dépôt."""
        if self._id != 0:
            raise ValueError(f"Le compte a déjà l'identifiant {self._id}")
        self._id = id

    def crediter(self, montant: Decimal) -> None:
        """Ajoute le montant au solde (RG7 : refusé si le compte est bloqué)."""
        self._verifier_actif()
        validation.valider_montant(montant)
        self._solde += montant

    def debiter(self, montant: Decimal) -> None:
        """Retire le montant du solde, sans jamais le rendre négatif (RG7, RG9)."""
        self._verifier_actif()
        validation.valider_montant(montant)
        if montant > self._solde:
            raise SoldeInsuffisantError(
                f"Solde insuffisant : {self._solde} € disponibles, {montant} € demandés"
            )
        self._solde -= montant

    def bloquer(self) -> None:
        """Bloque le compte : plus aucune transaction possible."""
        self._statut = StatutCompte.BLOQUE

    def debloquer(self) -> None:
        """Rend le compte de nouveau actif."""
        self._statut = StatutCompte.ACTIF

    def _verifier_actif(self) -> None:
        if not self.est_actif:
            raise CompteBloqueError(f"Le compte {self._iban} est bloqué")

    def __repr__(self) -> str:
        return (
            f"{type(self).__name__}(id={self._id}, iban={self._iban!r}, "
            f"solde={self._solde}, statut={self._statut.value})"
        )
