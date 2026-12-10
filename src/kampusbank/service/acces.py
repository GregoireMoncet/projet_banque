"""Contrôle d'accès aux comptes, partagé par les services client."""

from kampusbank.domaine.compte_bancaire import CompteBancaire
from kampusbank.domaine.exceptions import CompteIntrouvableError, CompteNonAutoriseError
from kampusbank.domaine.user import User
from kampusbank.persistance.depot import Depot


def compte_du_client(depot: Depot, client: User, compte_id: int) -> CompteBancaire:
    """Renvoie le compte s'il existe et appartient au client connecté."""
    compte = depot.trouver_compte(compte_id)
    if compte is None:
        raise CompteIntrouvableError(f"Compte {compte_id} introuvable")
    if compte.proprietaire_id != client.id:
        raise CompteNonAutoriseError()
    return compte
