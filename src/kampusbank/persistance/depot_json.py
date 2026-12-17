import json
import time
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import asdict
from datetime import date, datetime
from decimal import Decimal
from pathlib import Path
from typing import Any

from kampusbank.domaine.compte_bancaire import CompteBancaire
from kampusbank.domaine.enums import StatutCompte, TypeTransaction
from kampusbank.domaine.exceptions import KampusBankError, PersistanceError
from kampusbank.domaine.fabrique_comptes import creer_compte
from kampusbank.domaine.transaction import Transaction
from kampusbank.domaine.user import User
from kampusbank.persistance.depot_memoire import DepotMemoire

ESSAIS_REMPLACEMENT = 20
PAUSE_ENTRE_ESSAIS = 0.05  # en secondes


class DepotJson(DepotMemoire):
    """Dépôt sauvegardé dans un fichier JSON (EC6).

    Les données sont lues au démarrage et gardées en mémoire : les lectures viennent
    donc de DepotMemoire. Chaque modification réécrit le fichier ; si l'écriture
    échoue, la mémoire revient à son état précédent (tout ou rien, RG11).
    """

    def __init__(self, chemin: Path) -> None:
        super().__init__()
        self._chemin = chemin
        if chemin.exists():
            self._charger()

    # ----- Modifications : comme en mémoire, puis sauvegarde -----

    def ajouter_user(self, user: User) -> User:
        """Enregistre un nouvel utilisateur et lui attribue un identifiant."""
        with self._sauvegarde():
            return super().ajouter_user(user)

    def mettre_a_jour_user(self, user: User) -> None:
        """Remplace l'utilisateur enregistré qui a le même identifiant."""
        with self._sauvegarde():
            super().mettre_a_jour_user(user)

    def supprimer_user(self, user_id: int) -> None:
        """Supprime l'utilisateur et ses comptes ; l'historique est conservé."""
        with self._sauvegarde():
            super().supprimer_user(user_id)

    def ajouter_compte(self, compte: CompteBancaire) -> CompteBancaire:
        """Enregistre un nouveau compte et lui attribue un identifiant."""
        with self._sauvegarde():
            return super().ajouter_compte(compte)

    def mettre_a_jour_compte(self, compte: CompteBancaire) -> None:
        """Enregistre les modifications d'un compte existant."""
        with self._sauvegarde():
            super().mettre_a_jour_compte(compte)

    def supprimer_compte(self, compte_id: int) -> None:
        """Supprime le compte ; ses transactions restent dans l'historique."""
        with self._sauvegarde():
            super().supprimer_compte(compte_id)

    def enregistrer_operation(
        self, comptes: list[CompteBancaire], transactions: list[Transaction]
    ) -> list[Transaction]:
        """Enregistre comptes et transactions en une seule écriture du fichier (RG11)."""
        with self._sauvegarde():
            return super().enregistrer_operation(comptes, transactions)

    @contextmanager
    def _sauvegarde(self) -> Iterator[None]:
        """Écrit le fichier après la modification ; annule tout en cas d'erreur."""
        # Copier les dictionnaires suffit : les objets stockés sont remplacés, jamais modifiés
        avant = {
            nom: dict(valeur) if isinstance(valeur, dict) else valeur
            for nom, valeur in vars(self).items()
        }
        try:
            yield
            self._ecrire()
        except BaseException:
            vars(self).update(avant)
            raise

    # ----- Fichier -----

    def _ecrire(self) -> None:
        """Écrit dans un fichier temporaire puis remplace l'ancien d'un coup.

        Si le programme s'arrête pendant l'écriture, l'ancien fichier reste intact.
        """
        donnees = {
            # Conservés pour ne jamais réutiliser l'id d'un compte supprimé
            "prochains_ids": {
                "user": self._prochain_id_user,
                "compte": self._prochain_id_compte,
                "transaction": self._prochain_id_transaction,
            },
            "users": [_user_vers_json(u) for u in self._users.values()],
            "comptes": [_compte_vers_json(c) for c in self._comptes.values()],
            "transactions": [_transaction_vers_json(t) for t in self._transactions.values()],
        }
        temporaire = self._chemin.with_name(self._chemin.name + ".tmp")
        try:
            self._chemin.parent.mkdir(parents=True, exist_ok=True)
            temporaire.write_text(
                json.dumps(donnees, ensure_ascii=False, indent=2), encoding="utf-8"
            )
            _remplacer(temporaire, self._chemin)
        except OSError as e:
            raise PersistanceError(f"Impossible d'enregistrer les données : {e}") from e

    def _charger(self) -> None:
        try:
            donnees = json.loads(self._chemin.read_text(encoding="utf-8"))
            ids = donnees["prochains_ids"]
            self._prochain_id_user = int(ids["user"])
            self._prochain_id_compte = int(ids["compte"])
            self._prochain_id_transaction = int(ids["transaction"])
            self._users = {u["id"]: _user_depuis_json(u) for u in donnees["users"]}
            self._comptes = {c["id"]: _compte_depuis_json(c) for c in donnees["comptes"]}
            self._transactions = {
                t["id"]: _transaction_depuis_json(t) for t in donnees["transactions"]
            }
        except OSError as e:
            raise PersistanceError(f"Impossible de lire {self._chemin} : {e}") from e
        except (ValueError, KeyError, TypeError, ArithmeticError, KampusBankError) as e:
            raise PersistanceError(f"Fichier de données illisible : {self._chemin}") from e


def _remplacer(source: Path, cible: Path) -> None:
    """Remplace `cible` par `source`, en réessayant si Windows refuse.

    OneDrive ou un antivirus peut ouvrir le fichier pendant quelques millisecondes :
    Windows interdit alors de le remplacer.
    """
    for _ in range(ESSAIS_REMPLACEMENT - 1):
        try:
            source.replace(cible)
            return
        except PermissionError:
            time.sleep(PAUSE_ENTRE_ESSAIS)
    source.replace(cible)  # dernier essai : l'erreur remonte


# ----- Conversions : Decimal en texte, dates en ISO, Enum par leur valeur -----


def _user_vers_json(user: User) -> dict[str, Any]:
    return {**asdict(user), "date_naissance": user.date_naissance.isoformat()}


def _user_depuis_json(d: dict[str, Any]) -> User:
    return User(**{**d, "date_naissance": date.fromisoformat(d["date_naissance"])})


def _compte_vers_json(compte: CompteBancaire) -> dict[str, Any]:
    return {
        "id": compte.id,
        "type": compte.code_type,
        "proprietaire_id": compte.proprietaire_id,
        "iban": compte.iban,
        "solde": str(compte.solde),
        "statut": compte.statut.value,
        "date_creation": compte.date_creation.isoformat(),
    }


def _compte_depuis_json(d: dict[str, Any]) -> CompteBancaire:
    return creer_compte(
        d["type"],  # le registre choisit la sous-classe : aucun « if » sur le type (EC2)
        id=d["id"],
        proprietaire_id=d["proprietaire_id"],
        iban=d["iban"],
        solde=Decimal(d["solde"]),
        statut=StatutCompte(d["statut"]),
        date_creation=datetime.fromisoformat(d["date_creation"]),
    )


def _transaction_vers_json(transaction: Transaction) -> dict[str, Any]:
    return {
        **asdict(transaction),
        "type": transaction.type.value,
        "montant": str(transaction.montant),
        "date": transaction.date.isoformat(),
    }


def _transaction_depuis_json(d: dict[str, Any]) -> Transaction:
    return Transaction(**{
        **d,
        "type": TypeTransaction(d["type"]),
        "montant": Decimal(d["montant"]),
        "date": datetime.fromisoformat(d["date"]),
    })
