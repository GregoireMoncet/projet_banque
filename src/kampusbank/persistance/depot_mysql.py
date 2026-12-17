from collections.abc import Iterator
from contextlib import contextmanager
from typing import Any

import pymysql
from pymysql.connections import Connection
from pymysql.constants import CLIENT
from pymysql.cursors import DictCursor

from kampusbank.domaine.compte_bancaire import CompteBancaire
from kampusbank.domaine.enums import StatutCompte, TypeTransaction
from kampusbank.domaine.exceptions import CompteIntrouvableError, PersistanceError
from kampusbank.domaine.fabrique_comptes import creer_compte
from kampusbank.domaine.transaction import Transaction
from kampusbank.domaine.user import User
from kampusbank.persistance.depot import Depot


class DepotMysql(Depot):
    """Dépôt dans une base MySQL créée avec sql/schema.sql (EC6).

    Chaque méthode est une transaction SQL : validée à la fin, annulée en cas
    d'erreur (RG11). Les valeurs passent toujours en paramètres (%s), jamais dans
    le texte de la requête : pas d'injection SQL possible.
    """

    def __init__(self, hote: str, port: int, utilisateur: str, mot_de_passe: str,
                 base: str) -> None:
        self._hote = hote
        self._port = port
        self._utilisateur = utilisateur
        self._mot_de_passe = mot_de_passe
        self._base = base
        self._connexion = self._connecter()

    def _connecter(self) -> Connection[DictCursor]:
        try:
            return pymysql.connect(
                host=self._hote, port=self._port, user=self._utilisateur,
                password=self._mot_de_passe, database=self._base,
                charset="utf8mb4", cursorclass=DictCursor, autocommit=False,
                client_flag=CLIENT.FOUND_ROWS,  # rowcount = lignes trouvées, même inchangées
                # Mode strict : sinon MySQL (réglage de XAMPP) tronque en silence une valeur trop
                # grande au lieu de la refuser
                sql_mode="TRADITIONAL",
            )
        except pymysql.MySQLError as e:
            raise PersistanceError(
                f"Connexion à la base MySQL « {self._base} » ({self._hote}:{self._port}) "
                f"impossible : {e}"
            ) from e

    def _verifier_connexion(self) -> None:
        """Se reconnecte si le serveur a fermé la connexion (inactivité, redémarrage)."""
        try:
            self._connexion.ping(reconnect=False)
        except pymysql.MySQLError:
            self._connexion = self._connecter()

    @contextmanager
    def _transaction(self) -> Iterator[DictCursor]:
        """Donne un curseur ; COMMIT si tout s'est bien passé, ROLLBACK sinon."""
        self._verifier_connexion()
        try:
            with self._connexion.cursor() as curseur:
                yield curseur
            self._connexion.commit()
        except BaseException as e:
            if self._connexion.open:
                self._connexion.rollback()
            if isinstance(e, pymysql.MySQLError):
                raise PersistanceError(f"Erreur de la base de données : {e}") from e
            raise

    def _lire(self, requete: str, *valeurs: object) -> list[dict[str, Any]]:
        with self._transaction() as curseur:
            curseur.execute(requete, valeurs)
            return list(curseur.fetchall())

    # ----- Utilisateurs -----

    def ajouter_user(self, user: User) -> User:
        """Enregistre un nouvel utilisateur ; la base attribue son identifiant."""
        with self._transaction() as curseur:
            curseur.execute(
                "INSERT INTO users (nom, prenom, email, telephone, adresse, date_naissance,"
                " mot_de_passe_hash, admin) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)",
                _valeurs_user(user),
            )
            id_ = curseur.lastrowid
        return _un_user({**vars(user), "id": id_})

    def trouver_user(self, user_id: int) -> User | None:
        """Renvoie l'utilisateur ayant cet identifiant, ou None."""
        lignes = self._lire("SELECT * FROM users WHERE id = %s", user_id)
        return _un_user(lignes[0]) if lignes else None

    def trouver_user_par_email(self, email: str) -> User | None:
        """Renvoie l'utilisateur ayant cet email, ou None."""
        lignes = self._lire("SELECT * FROM users WHERE email = %s", email)
        return _un_user(lignes[0]) if lignes else None

    def mettre_a_jour_user(self, user: User) -> None:
        """Remplace l'utilisateur enregistré qui a le même identifiant."""
        with self._transaction() as curseur:
            trouves = curseur.execute(
                "UPDATE users SET nom = %s, prenom = %s, email = %s, telephone = %s, adresse = %s,"
                " date_naissance = %s, mot_de_passe_hash = %s, admin = %s WHERE id = %s",
                (*_valeurs_user(user), user.id),
            )
            if not trouves:
                raise KeyError(f"Utilisateur {user.id} introuvable")

    def lister_users(self) -> list[User]:
        """Renvoie tous les utilisateurs, par identifiant croissant."""
        return [_un_user(ligne) for ligne in self._lire("SELECT * FROM users ORDER BY id")]

    def supprimer_user(self, user_id: int) -> None:
        """Supprime l'utilisateur ; ses comptes suivent grâce à ON DELETE CASCADE."""
        with self._transaction() as curseur:
            if not curseur.execute("DELETE FROM users WHERE id = %s", (user_id,)):
                raise KeyError(f"Utilisateur {user_id} introuvable")

    # ----- Comptes bancaires -----

    def ajouter_compte(self, compte: CompteBancaire) -> CompteBancaire:
        """Enregistre un nouveau compte ; la base attribue son identifiant."""
        with self._transaction() as curseur:
            curseur.execute(
                "INSERT INTO comptes_bancaires (proprietaire_id, iban, type, solde, statut,"
                " date_creation) VALUES (%s, %s, %s, %s, %s, %s)",
                (compte.proprietaire_id, compte.iban, compte.code_type, compte.solde,
                 compte.statut.value, compte.date_creation),
            )
            id_ = curseur.lastrowid
        compte.attribuer_id(id_)
        return compte

    def trouver_compte(self, compte_id: int) -> CompteBancaire | None:
        """Renvoie le compte ayant cet identifiant, ou None."""
        lignes = self._lire("SELECT * FROM comptes_bancaires WHERE id = %s", compte_id)
        return _un_compte(lignes[0]) if lignes else None

    def trouver_compte_par_iban(self, iban: str) -> CompteBancaire | None:
        """Renvoie le compte ayant cet IBAN, ou None."""
        lignes = self._lire("SELECT * FROM comptes_bancaires WHERE iban = %s", iban)
        return _un_compte(lignes[0]) if lignes else None

    def comptes_du_client(self, user_id: int) -> list[CompteBancaire]:
        """Renvoie les comptes d'un client, du plus ancien au plus récent."""
        return [_un_compte(ligne) for ligne in self._lire(
            "SELECT * FROM comptes_bancaires WHERE proprietaire_id = %s ORDER BY id", user_id
        )]

    def lister_comptes(self) -> list[CompteBancaire]:
        """Renvoie tous les comptes, par identifiant croissant."""
        return [_un_compte(ligne)
                for ligne in self._lire("SELECT * FROM comptes_bancaires ORDER BY id")]

    def mettre_a_jour_compte(self, compte: CompteBancaire) -> None:
        """Enregistre les modifications d'un compte existant."""
        with self._transaction() as curseur:
            _modifier_compte(curseur, compte)

    def supprimer_compte(self, compte_id: int) -> None:
        """Supprime le compte ; ses transactions restent dans l'historique."""
        with self._transaction() as curseur:
            if not curseur.execute("DELETE FROM comptes_bancaires WHERE id = %s", (compte_id,)):
                raise CompteIntrouvableError()

    # ----- Transactions -----

    def lister_transactions(self) -> list[Transaction]:
        """Renvoie toutes les transactions, par identifiant croissant."""
        return [_une_transaction(ligne)
                for ligne in self._lire("SELECT * FROM transactions ORDER BY id")]

    def transactions_du_compte(self, compte_id: int) -> list[Transaction]:
        """Renvoie les transactions de l'historique d'un compte."""
        candidates = [_une_transaction(ligne) for ligne in self._lire(
            "SELECT * FROM transactions WHERE compte_source_id = %s"
            " OR compte_destinataire_id = %s ORDER BY id", compte_id, compte_id,
        )]
        # Un virement a deux lignes : Transaction sait laquelle appartient à quel compte
        return [t for t in candidates if t.compte_id == compte_id]

    def enregistrer_operation(
        self, comptes: list[CompteBancaire], transactions: list[Transaction]
    ) -> list[Transaction]:
        """Enregistre comptes et transactions dans une seule transaction SQL (RG11)."""
        enregistrees: list[Transaction] = []
        with self._transaction() as curseur:
            for compte in comptes:
                _modifier_compte(curseur, compte)
            for t in transactions:
                curseur.execute(
                    "INSERT INTO transactions (compte_source_id, compte_destinataire_id, type,"
                    " montant, libelle, date, transaction_annulee_id)"
                    " VALUES (%s, %s, %s, %s, %s, %s, %s)",
                    (t.compte_source_id, t.compte_destinataire_id, t.type.value, t.montant,
                     t.libelle, t.date, t.transaction_annulee_id),
                )
                enregistrees.append(Transaction(**{**vars(t), "id": curseur.lastrowid}))
        return enregistrees


# ----- Conversions entre objets et lignes -----


def _valeurs_user(user: User) -> tuple[object, ...]:
    return (user.nom, user.prenom, user.email, user.telephone, user.adresse,
            user.date_naissance, user.mot_de_passe_hash, user.admin)


def _un_user(ligne: dict[str, Any]) -> User:
    return User(**{**ligne, "admin": bool(ligne["admin"])})  # BOOLEAN est lu comme 0 ou 1


def _un_compte(ligne: dict[str, Any]) -> CompteBancaire:
    valeurs = {**ligne, "statut": StatutCompte(ligne["statut"])}
    return creer_compte(valeurs.pop("type"), **valeurs)  # aucun « if » sur le type (EC2)


def _une_transaction(ligne: dict[str, Any]) -> Transaction:
    return Transaction(**{**ligne, "type": TypeTransaction(ligne["type"])})


def _modifier_compte(curseur: DictCursor, compte: CompteBancaire) -> None:
    trouves = curseur.execute(
        "UPDATE comptes_bancaires SET solde = %s, statut = %s WHERE id = %s",
        (compte.solde, compte.statut.value, compte.id),
    )
    if not trouves:
        raise CompteIntrouvableError(f"Compte {compte.id} introuvable")
