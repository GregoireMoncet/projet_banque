"""Tests de la persistance : contrat commun aux dépôts et sauvegarde JSON (EC6, RG11)."""

import json
from datetime import date, datetime
from decimal import Decimal
from pathlib import Path

import pytest

from kampusbank.assemblage import creer_depot
from kampusbank.domaine import exceptions
from kampusbank.domaine.compte_bancaire import CompteBancaire
from kampusbank.domaine.enums import StatutCompte, TypeTransaction
from kampusbank.domaine.fabrique_comptes import creer_compte
from kampusbank.domaine.transaction import Transaction
from kampusbank.domaine.user import User
from kampusbank.persistance import depot_json
from kampusbank.persistance.depot import Depot
from kampusbank.persistance.depot_json import DepotJson
from kampusbank.persistance.depot_memoire import DepotMemoire

DATE = datetime(2026, 1, 2, 3, 4, 5, 678)


@pytest.fixture
def fichier(tmp_path: Path) -> Path:
    return tmp_path / "data" / "banque.json"


@pytest.fixture(params=["memoire", "json", "mysql"])
def depot_teste(request: pytest.FixtureRequest, fichier: Path) -> Depot:
    """Les tests qui l'utilisent passent sur chaque implémentation (EC6)."""
    if request.param == "mysql":
        return creer_depot(request.getfixturevalue("config_mysql"))
    return DepotMemoire() if request.param == "memoire" else DepotJson(fichier)


def un_user(email: str = "zoe@exemple.fr") -> User:
    return User("Noël", "Zoé", email, "0612345678", "1 rue Été", date(2000, 5, 17), "hash")


def un_compte(proprietaire_id: int = 1, code: str = "COURANT", numero: int = 1) -> CompteBancaire:
    return creer_compte(code, proprietaire_id=proprietaire_id,
                        iban=f"FR76-KPBK-0000-0000-0000-0000-{numero:03d}", date_creation=DATE)


def un_depot(compte: CompteBancaire, montant: str = "10.10") -> Transaction:
    return Transaction(type=TypeTransaction.DEPOT, montant=Decimal(montant), date=DATE,
                       compte_destinataire_id=compte.id, libelle="Été")


# ---------- Contrat commun à tous les dépôts ----------


def test_users(depot_teste: Depot) -> None:
    zoe = depot_teste.ajouter_user(un_user())
    max_ = depot_teste.ajouter_user(un_user("max@exemple.fr"))
    assert depot_teste.lister_users() == [zoe, max_]
    assert depot_teste.trouver_user_par_email("max@exemple.fr") == max_
    assert depot_teste.trouver_user(99) is None


def test_supprimer_user_supprime_ses_comptes_mais_pas_l_historique(depot_teste: Depot) -> None:
    zoe = depot_teste.ajouter_user(un_user())
    compte = depot_teste.ajouter_compte(un_compte(zoe.id))
    max_ = depot_teste.ajouter_user(un_user("max@exemple.fr"))
    autre = depot_teste.ajouter_compte(un_compte(max_.id, numero=2))
    depot_teste.enregistrer_operation([compte], [un_depot(compte)])

    depot_teste.supprimer_user(zoe.id)

    assert depot_teste.lister_users() == [max_]
    assert [c.id for c in depot_teste.lister_comptes()] == [autre.id]
    assert len(depot_teste.lister_transactions()) == 1


def test_operation_sur_compte_inconnu_n_enregistre_rien(depot_teste: Depot) -> None:
    compte = depot_teste.ajouter_compte(un_compte(depot_teste.ajouter_user(un_user()).id))
    compte.crediter(Decimal("10.10"))
    with pytest.raises(exceptions.CompteIntrouvableError):
        depot_teste.enregistrer_operation([compte, un_compte(numero=2)], [un_depot(compte)])
    assert depot_teste.lister_comptes()[0].solde == Decimal("0.00")
    assert depot_teste.lister_transactions() == []


def test_virement_dans_l_historique_des_deux_comptes(depot_teste: Depot) -> None:
    zoe = depot_teste.ajouter_user(un_user())
    source = depot_teste.ajouter_compte(un_compte(zoe.id))
    destinataire = depot_teste.ajouter_compte(un_compte(zoe.id, "PEL", numero=2))
    emis, recu = depot_teste.enregistrer_operation([source, destinataire], [
        Transaction(type=type_, montant=Decimal("5.00"), date=DATE, compte_source_id=source.id,
                    compte_destinataire_id=destinataire.id)
        for type_ in (TypeTransaction.VIREMENT_EMIS, TypeTransaction.VIREMENT_RECU)
    ])
    assert emis.id < recu.id
    assert depot_teste.transactions_du_compte(source.id) == [emis]
    assert depot_teste.transactions_du_compte(destinataire.id) == [recu]


def test_modifier_ou_supprimer_un_inconnu(depot_teste: Depot) -> None:
    with pytest.raises(KeyError):
        depot_teste.mettre_a_jour_user(un_user())
    with pytest.raises(KeyError):
        depot_teste.supprimer_user(99)
    with pytest.raises(exceptions.CompteIntrouvableError):
        depot_teste.mettre_a_jour_compte(un_compte())
    with pytest.raises(exceptions.CompteIntrouvableError):
        depot_teste.supprimer_compte(99)


# ---------- Sauvegarde et relecture ----------


def test_relecture_identique(fichier: Path) -> None:
    depot = DepotJson(fichier)
    zoe = depot.ajouter_user(un_user())
    comptes = [depot.ajouter_compte(un_compte(zoe.id, code, n))
               for n, code in enumerate(("COURANT", "LIVRET_A", "PEL"))]
    comptes[0].crediter(Decimal("10.10"))
    transactions = depot.enregistrer_operation([comptes[0]], [un_depot(comptes[0])])
    comptes[1].bloquer()
    depot.mettre_a_jour_compte(comptes[1])

    relu = DepotJson(fichier)

    assert relu.lister_users() == [zoe]
    assert relu.lister_transactions() == transactions
    assert [type(c) for c in relu.lister_comptes()] == [type(c) for c in comptes]
    assert [vars(c) for c in relu.lister_comptes()] == [vars(c) for c in comptes]
    assert relu.lister_comptes()[0].solde == Decimal("10.10")
    assert relu.lister_comptes()[1].statut is StatutCompte.BLOQUE


def test_modifications_et_suppressions_sauvegardees(fichier: Path) -> None:
    depot = DepotJson(fichier)
    zoe = depot.ajouter_user(un_user())
    compte = depot.ajouter_compte(un_compte(zoe.id))
    zoe.adresse = "Ailleurs"
    depot.mettre_a_jour_user(zoe)
    depot.supprimer_compte(compte.id)
    assert DepotJson(fichier).lister_users() == [zoe]
    assert DepotJson(fichier).lister_comptes() == []
    depot.supprimer_user(zoe.id)
    assert DepotJson(fichier).lister_users() == []


def test_id_d_un_compte_supprime_jamais_reutilise(fichier: Path) -> None:
    """Sinon un nouveau compte hériterait de l'historique de l'ancien."""
    depot = DepotJson(fichier)
    ancien = depot.ajouter_compte(un_compte())
    depot.supprimer_compte(ancien.id)
    nouveau = DepotJson(fichier).ajouter_compte(un_compte(numero=2))
    assert nouveau.id > ancien.id


def test_montants_enregistres_en_texte(fichier: Path) -> None:
    depot = DepotJson(fichier)
    compte = depot.ajouter_compte(un_compte())
    depot.enregistrer_operation([compte], [un_depot(compte)])
    donnees = json.loads(fichier.read_text(encoding="utf-8"))
    assert donnees["comptes"][0]["solde"] == "0.00"
    assert donnees["transactions"][0]["montant"] == "10.10"


def test_fichier_absent_depot_vide(fichier: Path) -> None:
    assert DepotJson(fichier).lister_users() == []


# ---------- Erreurs ----------


@pytest.mark.parametrize("contenu", ["", "{", "[]", "{}", '{"prochains_ids": {"user": 1}}'])
def test_fichier_illisible(fichier: Path, contenu: str) -> None:
    fichier.parent.mkdir()
    fichier.write_text(contenu, encoding="utf-8")
    with pytest.raises(exceptions.PersistanceError):
        DepotJson(fichier)
    assert fichier.read_text(encoding="utf-8") == contenu  # jamais écrasé


def test_rg11_echec_d_ecriture_rien_ne_change(fichier: Path,
                                             monkeypatch: pytest.MonkeyPatch) -> None:
    """Disque plein, fichier verrouillé... : ni la mémoire ni le fichier ne changent."""
    depot = DepotJson(fichier)
    compte = depot.ajouter_compte(un_compte())
    avant = fichier.read_text(encoding="utf-8")

    def en_panne(self: Path, cible: Path) -> Path:
        raise PermissionError("fichier verrouillé")

    monkeypatch.setattr(Path, "replace", en_panne)
    monkeypatch.setattr(depot_json, "PAUSE_ENTRE_ESSAIS", 0)
    compte.crediter(Decimal("10.10"))
    with pytest.raises(exceptions.PersistanceError):
        depot.enregistrer_operation([compte], [un_depot(compte)])

    assert depot.lister_comptes()[0].solde == Decimal("0.00")
    assert depot.lister_transactions() == []
    assert fichier.read_text(encoding="utf-8") == avant


def test_fichier_verrouille_un_instant(fichier: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """OneDrive ou un antivirus bloque parfois le fichier un court instant : on réessaie."""
    depot = DepotJson(fichier)
    vrai_replace = Path.replace
    refus = iter([PermissionError("fichier verrouillé")] * 3)

    def bloque_trois_fois(self: Path, cible: Path) -> Path:
        erreur = next(refus, None)
        if erreur is not None:
            raise erreur
        return vrai_replace(self, cible)

    monkeypatch.setattr(Path, "replace", bloque_trois_fois)
    monkeypatch.setattr(depot_json, "PAUSE_ENTRE_ESSAIS", 0)
    zoe = depot.ajouter_user(un_user())
    assert DepotJson(fichier).lister_users() == [zoe]
