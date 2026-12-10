from datetime import date

from kampusbank.domaine.enums import TypeTransaction
from kampusbank.domaine.exceptions import DateInvalideError
from kampusbank.domaine.transaction import Transaction
from kampusbank.persistance.depot import Depot
from kampusbank.service.acces import compte_du_client
from kampusbank.service.session import Session


class HistoriqueService:
    """Historique des transactions du client connecté, filtrable (RG12)."""

    def __init__(self, depot: Depot, session: Session) -> None:
        self._depot = depot
        self._session = session

    def historique(
        self,
        compte_id: int | None = None,
        type_: TypeTransaction | None = None,
        debut: date | None = None,
        fin: date | None = None,
    ) -> list[Transaction]:
        """Transactions du plus récent au plus ancien.

        Chaque filtre est facultatif et ils se combinent :
        - compte_id : un seul compte (sinon tous les comptes du client) ;
        - type_ : un seul type de transaction ;
        - debut / fin : période, bornes incluses.
        """
        client = self._session.exiger_connexion()
        if debut is not None and fin is not None and debut > fin:
            raise DateInvalideError("La date de début doit précéder la date de fin")

        if compte_id is None:
            comptes = self._depot.comptes_du_client(client.id)
        else:
            comptes = [compte_du_client(self._depot, client, compte_id)]

        resultat = [
            t
            for compte in comptes
            for t in self._depot.transactions_du_compte(compte.id)
            if (type_ is None or t.type is type_)
            and (debut is None or t.date.date() >= debut)
            and (fin is None or t.date.date() <= fin)
        ]
        return sorted(resultat, key=lambda t: (t.date, t.id), reverse=True)
