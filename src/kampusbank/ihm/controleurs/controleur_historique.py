from datetime import date

from kampusbank.domaine import validation
from kampusbank.domaine.enums import TypeTransaction
from kampusbank.domaine.exceptions import KampusBankError
from kampusbank.ihm.controleurs.navigation import Navigateur
from kampusbank.ihm.controleurs.presentation import (
    LIBELLES_TRANSACTION,
    LigneTransaction,
    ligne_transaction,
)
from kampusbank.service.compte_service import CompteService
from kampusbank.service.historique_service import HistoriqueService


class ControleurHistorique:
    """Contrôleur de l'historique filtrable (MVC, EC8)."""

    def __init__(self, historique: HistoriqueService, comptes: CompteService,
                 navigateur: Navigateur) -> None:
        self._historique = historique
        self._comptes = comptes
        self._navigateur = navigateur

    def types(self) -> dict[str, str]:
        """Types de transaction pour le filtre : {code: libellé}."""
        return {t.value: libelle for t, libelle in LIBELLES_TRANSACTION.items()}

    def rechercher(self, compte_id: int | None, type_code: str | None, debut: str,
                   fin: str) -> list[LigneTransaction]:
        """Historique filtré ; un filtre vide (None ou "") est ignoré."""
        try:
            transactions = self._historique.historique(
                compte_id=compte_id,
                type_=TypeTransaction(type_code) if type_code else None,
                debut=self._date_ou_rien(debut),
                fin=self._date_ou_rien(fin),
            )
            ibans = {c.id: c.iban for c in self._comptes.mes_comptes()}
        except KampusBankError as e:
            self._navigateur.afficher_erreur(str(e))
            return []
        return [ligne_transaction(t, ibans) for t in transactions]

    @staticmethod
    def _date_ou_rien(texte: str) -> date | None:
        return validation.convertir_date(texte) if texte.strip() else None
