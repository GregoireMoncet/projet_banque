from copy import deepcopy
from dataclasses import replace

from kampusbank.domaine.compte_bancaire import CompteBancaire
from kampusbank.domaine.exceptions import CompteIntrouvableError
from kampusbank.domaine.transaction import Transaction
from kampusbank.domaine.user import User
from kampusbank.persistance.depot import Depot


class DepotMemoire(Depot):
    """Dépôt en mémoire vive : rien n'est sauvegardé sur disque.

    Sert aux tests (rapides et indépendants). Les comptes sont stockés et renvoyés
    sous forme de copies, pour se comporter comme un vrai stockage : un compte
    modifié mais non enregistré ne change rien.
    """

    def __init__(self) -> None:
        self._users: dict[int, User] = {}
        self._comptes: dict[int, CompteBancaire] = {}
        self._transactions: dict[int, Transaction] = {}
        self._prochain_id_user = 1
        self._prochain_id_compte = 1
        self._prochain_id_transaction = 1

    # ----- Utilisateurs (dataclass non figée : on stocke des copies) -----

    def ajouter_user(self, user: User) -> User:
        """Enregistre un nouvel utilisateur et lui attribue un identifiant."""
        enregistre = replace(user, id=self._prochain_id_user)
        self._prochain_id_user += 1
        self._users[enregistre.id] = enregistre
        return replace(enregistre)

    def trouver_user(self, user_id: int) -> User | None:
        """Renvoie l'utilisateur ayant cet identifiant, ou None."""
        user = self._users.get(user_id)
        return None if user is None else replace(user)

    def trouver_user_par_email(self, email: str) -> User | None:
        """Renvoie l'utilisateur ayant cet email, ou None."""
        for user in self._users.values():
            if user.email == email:
                return replace(user)
        return None

    def mettre_a_jour_user(self, user: User) -> None:
        """Remplace l'utilisateur enregistré qui a le même identifiant."""
        if user.id not in self._users:
            raise KeyError(f"Utilisateur {user.id} introuvable")
        self._users[user.id] = replace(user)

    def lister_users(self) -> list[User]:
        """Renvoie des copies de tous les utilisateurs, par identifiant croissant."""
        return [replace(u) for u in sorted(self._users.values(), key=lambda u: u.id)]

    def supprimer_user(self, user_id: int) -> None:
        """Supprime l'utilisateur et ses comptes ; l'historique est conservé."""
        if self._users.pop(user_id, None) is None:
            raise KeyError(f"Utilisateur {user_id} introuvable")
        self._comptes = {
            id_: c for id_, c in self._comptes.items() if c.proprietaire_id != user_id
        }

    # ----- Comptes -----

    def ajouter_compte(self, compte: CompteBancaire) -> CompteBancaire:
        """Enregistre un nouveau compte et lui attribue un identifiant."""
        compte.attribuer_id(self._prochain_id_compte)
        self._prochain_id_compte += 1
        self._comptes[compte.id] = deepcopy(compte)
        return compte

    def trouver_compte(self, compte_id: int) -> CompteBancaire | None:
        """Renvoie une copie du compte, ou None."""
        compte = self._comptes.get(compte_id)
        return None if compte is None else deepcopy(compte)

    def trouver_compte_par_iban(self, iban: str) -> CompteBancaire | None:
        """Renvoie une copie du compte ayant cet IBAN, ou None."""
        for compte in self._comptes.values():
            if compte.iban == iban:
                return deepcopy(compte)
        return None

    def comptes_du_client(self, user_id: int) -> list[CompteBancaire]:
        """Renvoie des copies des comptes du client, par identifiant croissant."""
        return [c for c in self.lister_comptes() if c.proprietaire_id == user_id]

    def lister_comptes(self) -> list[CompteBancaire]:
        """Renvoie des copies de tous les comptes, par identifiant croissant."""
        return [deepcopy(c) for c in sorted(self._comptes.values(), key=lambda c: c.id)]

    def mettre_a_jour_compte(self, compte: CompteBancaire) -> None:
        """Enregistre les modifications d'un compte existant."""
        self._verifier_existe(compte)
        self._comptes[compte.id] = deepcopy(compte)

    def supprimer_compte(self, compte_id: int) -> None:
        """Supprime le compte ; ses transactions restent dans l'historique."""
        if self._comptes.pop(compte_id, None) is None:
            raise CompteIntrouvableError()

    # ----- Transactions -----

    def lister_transactions(self) -> list[Transaction]:
        """Renvoie toutes les transactions, par identifiant croissant."""
        return sorted(self._transactions.values(), key=lambda t: t.id)

    def transactions_du_compte(self, compte_id: int) -> list[Transaction]:
        """Renvoie les transactions de l'historique du compte (immuables)."""
        return [t for t in self._transactions.values() if t.compte_id == compte_id]

    def enregistrer_operation(
        self, comptes: list[CompteBancaire], transactions: list[Transaction]
    ) -> list[Transaction]:
        """Vérifie tout d'abord, puis enregistre tout (RG11)."""
        for compte in comptes:
            self._verifier_existe(compte)

        enregistrees: list[Transaction] = []
        for transaction in transactions:
            avec_id = replace(transaction, id=self._prochain_id_transaction)
            self._prochain_id_transaction += 1
            enregistrees.append(avec_id)
        for compte in comptes:
            self._comptes[compte.id] = deepcopy(compte)
        for transaction in enregistrees:
            self._transactions[transaction.id] = transaction
        return enregistrees

    def _verifier_existe(self, compte: CompteBancaire) -> None:
        if compte.id not in self._comptes:
            raise CompteIntrouvableError(f"Compte {compte.id} introuvable")
