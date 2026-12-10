from collections.abc import Callable
from datetime import datetime

from kampusbank.domaine.compte_bancaire import ZERO, CompteBancaire
from kampusbank.domaine.exceptions import SoldeNonNulError
from kampusbank.domaine.fabrique_comptes import creer_compte, types_disponibles
from kampusbank.domaine.iban import generer_iban
from kampusbank.persistance.depot import Depot
from kampusbank.service.acces import compte_du_client
from kampusbank.service.session import Session


class CompteService:
    """Gestion des comptes du client connecté (RG4 à RG6)."""

    def __init__(
        self,
        depot: Depot,
        session: Session,
        horloge: Callable[[], datetime] = datetime.now,
    ) -> None:
        self._depot = depot
        self._session = session
        self._horloge = horloge

    def types_disponibles(self) -> dict[str, str]:
        """Types de compte que l'on peut ouvrir : {code: libellé}."""
        return types_disponibles()

    def ouvrir_compte(self, code_type: str) -> CompteBancaire:
        """Ouvre un compte du type demandé, avec un solde de 0,00 € et un IBAN unique."""
        client = self._session.exiger_connexion()
        iban = generer_iban(lambda i: self._depot.trouver_compte_par_iban(i) is not None)
        compte = creer_compte(
            code_type,
            proprietaire_id=client.id,
            iban=iban,
            date_creation=self._horloge(),
        )
        return self._depot.ajouter_compte(compte)

    def mes_comptes(self) -> list[CompteBancaire]:
        """Comptes du client connecté (RG5 : il peut en avoir plusieurs)."""
        client = self._session.exiger_connexion()
        return self._depot.comptes_du_client(client.id)

    def detail_compte(self, compte_id: int) -> CompteBancaire:
        """Détail d'un compte du client connecté."""
        client = self._session.exiger_connexion()
        return compte_du_client(self._depot, client, compte_id)

    def supprimer_compte(self, compte_id: int) -> None:
        """Supprime un compte dont le solde vaut exactement 0,00 € (RG6)."""
        client = self._session.exiger_connexion()
        compte = compte_du_client(self._depot, client, compte_id)
        if compte.solde != ZERO:
            raise SoldeNonNulError(
                f"Impossible de supprimer le compte : son solde est de {compte.solde} € "
                "(il doit être de 0,00 €)"
            )
        self._depot.supprimer_compte(compte.id)
