from kampusbank.domaine import validation
from kampusbank.domaine.exceptions import KampusBankError
from kampusbank.ihm.controleurs.navigation import Navigateur
from kampusbank.ihm.controleurs.presentation import formater_montant
from kampusbank.service.operation_service import OperationService


class ControleurOperation:
    """Contrôleur des dépôts, retraits et virements (MVC, EC8).

    Les montants arrivent en texte depuis les formulaires ; ils sont convertis par
    le module de validation, puis les services appliquent les règles de gestion.
    Chaque méthode renvoie True si l'opération a réussi (la vue vide alors le formulaire).
    """

    def __init__(self, operations: OperationService, navigateur: Navigateur) -> None:
        self._operations = operations
        self._navigateur = navigateur

    def deposer(self, compte_id: int | None, montant: str, libelle: str) -> bool:
        """Dépôt sur le compte choisi."""
        if compte_id is None:
            return self._erreur("Choisissez le compte à créditer")
        try:
            transaction = self._operations.deposer(
                compte_id, validation.convertir_montant(montant), libelle
            )
        except KampusBankError as e:
            return self._erreur(str(e))
        self._navigateur.afficher_info(
            f"Dépôt de {formater_montant(transaction.montant)} effectué"
        )
        return True

    def retirer(self, compte_id: int | None, montant: str, libelle: str) -> bool:
        """Retrait sur le compte choisi."""
        if compte_id is None:
            return self._erreur("Choisissez le compte à débiter")
        try:
            transaction = self._operations.retirer(
                compte_id, validation.convertir_montant(montant), libelle
            )
        except KampusBankError as e:
            return self._erreur(str(e))
        self._navigateur.afficher_info(
            f"Retrait de {formater_montant(transaction.montant)} effectué"
        )
        return True

    def virer(self, compte_source_id: int | None, iban_destinataire: str, montant: str,
              libelle: str) -> bool:
        """Virement vers un IBAN (un de ses comptes ou celui d'un autre client)."""
        if compte_source_id is None:
            return self._erreur("Choisissez le compte à débiter")
        if not iban_destinataire.strip():
            return self._erreur("Indiquez l'IBAN du destinataire")
        try:
            emis, _recu = self._operations.virer(
                compte_source_id, iban_destinataire, validation.convertir_montant(montant),
                libelle,
            )
        except KampusBankError as e:
            return self._erreur(str(e))
        self._navigateur.afficher_info(
            f"Virement de {formater_montant(emis.montant)} effectué"
        )
        return True

    def _erreur(self, message: str) -> bool:
        self._navigateur.afficher_erreur(message)
        return False
