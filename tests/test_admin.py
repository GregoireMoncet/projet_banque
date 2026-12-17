"""Tests de l'espace administrateur (RG2, RG6, RG7, RG13)."""

from collections.abc import Callable
from datetime import date
from decimal import Decimal

import pytest

from kampusbank.domaine import exceptions
from kampusbank.domaine.compte_bancaire import CompteBancaire
from kampusbank.domaine.enums import TypeTransaction
from kampusbank.domaine.user import User
from kampusbank.persistance.depot_memoire import DepotMemoire
from kampusbank.service.admin_service import AdminService
from kampusbank.service.auth_service import AuthService
from kampusbank.service.compte_service import CompteService
from kampusbank.service.operation_service import OperationService
from kampusbank.service.session import Session
from tests.conftest import FausseHorloge

T = TypeTransaction


@pytest.fixture
def administrateur(auth: AuthService) -> User:
    return auth.creer_admin_si_absent("Admin", "Kampus", "admin@kampusbank.fr", "0100000000",
                                      "1 place de la Banque", date(1990, 1, 1), "Admin1234")


@pytest.fixture
def admin(depot: DepotMemoire, session: Session, horloge: FausseHorloge) -> AdminService:
    """Le service seul : l'utilisateur connecté dépend des autres fixtures."""
    return AdminService(depot, session, horloge)


@pytest.fixture
def en_admin(session: Session, administrateur: User) -> Callable[[], None]:
    """À appeler après les opérations d'Alice pour passer en administrateur."""
    return lambda: session.ouvrir(administrateur)


def solde(depot: DepotMemoire, compte: CompteBancaire) -> Decimal:
    relu = depot.trouver_compte(compte.id)
    assert relu is not None
    return relu.solde


# ---------- RG2 : accès ----------

APPELS: list[Callable[[AdminService], object]] = [
    lambda a: a.lister_clients(),
    lambda a: a.detail_client(1),
    lambda a: a.modifier_client(1, "A", "B", "a@b.fr", "0600000000", "ici", date(2000, 1, 1)),
    lambda a: a.supprimer_client(1),
    lambda a: a.rechercher_clients(),
    lambda a: a.lister_comptes(),
    lambda a: a.comptes_du_client(1),
    lambda a: a.bloquer_compte(1),
    lambda a: a.debloquer_compte(1),
    lambda a: a.historique_compte(1),
    lambda a: a.annuler_derniere_operation(1),
    lambda a: a.statistiques(),
]


def test_rg2_toutes_les_methodes_publiques_sont_verifiees() -> None:
    publiques = [n for n in vars(AdminService) if not n.startswith("_")]
    assert len(publiques) == len(APPELS)


@pytest.mark.parametrize("appel", APPELS)
def test_rg2_refuse_a_un_client(admin: AdminService, client_connecte: User,
                                appel: Callable[[AdminService], object]) -> None:
    with pytest.raises(exceptions.AccesRefuseError):
        appel(admin)


@pytest.mark.parametrize("appel", APPELS)
def test_rg2_refuse_sans_connexion(admin: AdminService,
                                   appel: Callable[[AdminService], object]) -> None:
    with pytest.raises(exceptions.NonConnecteError):
        appel(admin)


# ---------- Clients ----------


def test_lister_clients_sans_les_admins(admin: AdminService, client: User, autre_client: User,
                                        en_admin: Callable[[], None]) -> None:
    en_admin()
    assert admin.lister_clients() == [client, autre_client]


def test_detail_client(admin: AdminService, client: User, courant: CompteBancaire,
                       livret: CompteBancaire, en_admin: Callable[[], None]) -> None:
    en_admin()
    trouve, comptes = admin.detail_client(client.id)
    assert trouve == client
    assert [c.id for c in comptes] == [courant.id, livret.id]


def test_client_inconnu_ou_administrateur(admin: AdminService, administrateur: User,
                                          en_admin: Callable[[], None]) -> None:
    en_admin()
    for id_ in (999, administrateur.id):
        with pytest.raises(exceptions.ClientIntrouvableError):
            admin.detail_client(id_)
        with pytest.raises(exceptions.ClientIntrouvableError):
            admin.supprimer_client(id_)


def test_modifier_client(admin: AdminService, depot: DepotMemoire, session: Session,
                         client: User, administrateur: User,
                         en_admin: Callable[[], None]) -> None:
    en_admin()
    modifie = admin.modifier_client(client.id, "Durand", "Alice", "A.D@exemple.fr",
                                    "0700000000", "Lyon", date(2000, 5, 17))
    assert modifie.email == "a.d@exemple.fr"
    assert depot.trouver_user(client.id) == modifie
    assert session.utilisateur == administrateur  # l'admin reste connecté


def test_modifier_client_memes_regles(admin: AdminService, client: User, autre_client: User,
                                      en_admin: Callable[[], None]) -> None:
    en_admin()
    with pytest.raises(exceptions.EmailDejaUtiliseError):
        admin.modifier_client(client.id, "D", "A", autre_client.email, "0700000000", "Lyon",
                              date(2000, 5, 17))
    with pytest.raises(exceptions.TelephoneInvalideError):
        admin.modifier_client(client.id, "D", "A", client.email, "07", "Lyon",
                              date(2000, 5, 17))


def test_supprimer_client_et_ses_comptes(admin: AdminService, depot: DepotMemoire, client: User,
                                         livret: CompteBancaire,
                                         en_admin: Callable[[], None]) -> None:
    en_admin()
    admin.supprimer_client(client.id)
    assert depot.trouver_user(client.id) is None
    assert depot.trouver_compte(livret.id) is None


def test_rg6_supprimer_client_avec_de_l_argent_refuse(admin: AdminService, depot: DepotMemoire,
                                                      client: User, livret: CompteBancaire,
                                                      courant: CompteBancaire,
                                                      en_admin: Callable[[], None]) -> None:
    en_admin()
    with pytest.raises(exceptions.SoldeNonNulError):
        admin.supprimer_client(client.id)
    assert depot.trouver_user(client.id) == client
    assert len(depot.comptes_du_client(client.id)) == 2


@pytest.mark.parametrize(
    ("criteres", "attendus"),
    [
        ({}, ["Alice", "Bob"]),
        ({"nom": "DUP"}, ["Alice"]),
        ({"nom": "bob martin"}, ["Bob"]),
        ({"nom": "martin bob"}, ["Bob"]),
        ({"email": "exemple.fr"}, ["Alice", "Bob"]),
        ({"nom": "dupont", "email": "alice@"}, ["Alice"]),
        ({"nom": "dupont", "email": "bob@"}, []),  # les critères se combinent avec ET
        ({"numero_compte": "0000"}, []),
    ],
)
def test_rechercher_clients(admin: AdminService, client: User, autre_client: User,
                            en_admin: Callable[[], None], criteres: dict[str, str],
                            attendus: list[str]) -> None:
    en_admin()
    assert [c.prenom for c in admin.rechercher_clients(**criteres)] == attendus


def test_rechercher_par_numero_de_compte(admin: AdminService, courant: CompteBancaire,
                                         compte_de_bob: CompteBancaire,
                                         en_admin: Callable[[], None]) -> None:
    en_admin()
    iban = compte_de_bob.iban
    for saisie in (iban, iban.lower(), iban.replace("-", " "), iban.replace("-", "")):
        assert [c.prenom for c in admin.rechercher_clients(numero_compte=saisie)] == ["Bob"]
    assert admin.rechercher_clients(nom="Dupont", numero_compte=iban) == []


# ---------- Comptes ----------


def test_lister_comptes(admin: AdminService, client: User, courant: CompteBancaire,
                        compte_de_bob: CompteBancaire, en_admin: Callable[[], None]) -> None:
    en_admin()
    assert {c.id for c in admin.lister_comptes()} == {courant.id, compte_de_bob.id}
    assert [c.id for c in admin.comptes_du_client(client.id)] == [courant.id]


def test_rg7_bloquer_puis_debloquer(admin: AdminService, depot: DepotMemoire, session: Session,
                                    operations: OperationService, client: User,
                                    courant: CompteBancaire,
                                    en_admin: Callable[[], None]) -> None:
    en_admin()
    admin.bloquer_compte(courant.id)
    session.ouvrir(client)
    with pytest.raises(exceptions.CompteBloqueError):
        operations.retirer(courant.id, Decimal(10))
    en_admin()
    admin.debloquer_compte(courant.id)
    session.ouvrir(client)
    operations.retirer(courant.id, Decimal(10))
    assert solde(depot, courant) == Decimal("490.00")


def test_historique_compte(admin: AdminService, operations: OperationService,
                           courant: CompteBancaire, en_admin: Callable[[], None]) -> None:
    operations.retirer(courant.id, Decimal(10))
    en_admin()
    assert [t.type for t in admin.historique_compte(courant.id)] == [T.RETRAIT, T.DEPOT]


def test_compte_inconnu(admin: AdminService, en_admin: Callable[[], None]) -> None:
    en_admin()
    for appel in (admin.bloquer_compte, admin.debloquer_compte, admin.historique_compte,
                  admin.annuler_derniere_operation):
        with pytest.raises(exceptions.CompteIntrouvableError):
            appel(999)


# ---------- RG13 : annulation ----------


def test_rg13_annuler_un_depot(admin: AdminService, depot: DepotMemoire,
                               courant: CompteBancaire, en_admin: Callable[[], None]) -> None:
    en_admin()
    (annulation,) = admin.annuler_derniere_operation(courant.id)
    assert solde(depot, courant) == Decimal("0.00")
    assert annulation.type is T.ANNULATION
    assert annulation.montant_signe == Decimal("-500.00")
    assert admin.historique_compte(courant.id)[0] == annulation
    assert annulation.transaction_annulee_id == admin.historique_compte(courant.id)[1].id


def test_rg13_annuler_un_retrait(admin: AdminService, depot: DepotMemoire,
                                 operations: OperationService, courant: CompteBancaire,
                                 en_admin: Callable[[], None]) -> None:
    operations.retirer(courant.id, Decimal(120))
    en_admin()
    (annulation,) = admin.annuler_derniere_operation(courant.id)
    assert solde(depot, courant) == Decimal("500.00")
    assert annulation.montant_signe == Decimal(120)


@pytest.mark.parametrize("depuis_la_source", [True, False])
def test_rg13_annuler_un_virement_restaure_les_deux_comptes(
    admin: AdminService, depot: DepotMemoire, operations: OperationService,
    courant: CompteBancaire, compte_de_bob: CompteBancaire, en_admin: Callable[[], None],
    depuis_la_source: bool,
) -> None:
    emis, recu = operations.virer(courant.id, compte_de_bob.iban, Decimal(75))
    en_admin()
    annulations = admin.annuler_derniere_operation(
        courant.id if depuis_la_source else compte_de_bob.id
    )
    assert solde(depot, courant) == Decimal("500.00")
    assert solde(depot, compte_de_bob) == Decimal("0.00")
    assert {(a.compte_id, a.transaction_annulee_id) for a in annulations} == {
        (courant.id, emis.id), (compte_de_bob.id, recu.id)
    }


def test_rg13_virements_identiques_au_meme_instant(
    admin: AdminService, operations: OperationService, courant: CompteBancaire,
    compte_de_bob: CompteBancaire, en_admin: Callable[[], None],
) -> None:
    operations.virer(courant.id, compte_de_bob.iban, Decimal(10))
    emis, recu = operations.virer(courant.id, compte_de_bob.iban, Decimal(10))
    en_admin()
    annulations = admin.annuler_derniere_operation(courant.id)
    assert [a.transaction_annulee_id for a in annulations] == [emis.id, recu.id]


def test_rg13_sans_operation(admin: AdminService, livret: CompteBancaire,
                             en_admin: Callable[[], None]) -> None:
    en_admin()
    with pytest.raises(exceptions.AucuneOperationError):
        admin.annuler_derniere_operation(livret.id)


def test_rg13_ne_pas_annuler_une_annulation(admin: AdminService, depot: DepotMemoire,
                                            courant: CompteBancaire,
                                            en_admin: Callable[[], None]) -> None:
    en_admin()
    admin.annuler_derniere_operation(courant.id)
    with pytest.raises(exceptions.AnnulationImpossibleError):
        admin.annuler_derniere_operation(courant.id)
    assert solde(depot, courant) == Decimal("0.00")


def test_rg13_argent_deja_depense_rien_ne_change(
    admin: AdminService, depot: DepotMemoire, session: Session, operations: OperationService,
    courant: CompteBancaire, compte_de_bob: CompteBancaire, autre_client: User,
    en_admin: Callable[[], None],
) -> None:
    operations.virer(courant.id, compte_de_bob.iban, Decimal(75))
    session.ouvrir(autre_client)
    operations.retirer(compte_de_bob.id, Decimal(50))
    en_admin()
    with pytest.raises(exceptions.SoldeInsuffisantError):
        admin.annuler_derniere_operation(courant.id)
    assert solde(depot, courant) == Decimal("425.00")
    assert solde(depot, compte_de_bob) == Decimal("25.00")


def test_rg7_annulation_refusee_si_un_compte_est_bloque(
    admin: AdminService, depot: DepotMemoire, operations: OperationService,
    courant: CompteBancaire, compte_de_bob: CompteBancaire, en_admin: Callable[[], None],
) -> None:
    operations.virer(courant.id, compte_de_bob.iban, Decimal(75))
    en_admin()
    admin.bloquer_compte(compte_de_bob.id)
    with pytest.raises(exceptions.CompteBloqueError):
        admin.annuler_derniere_operation(courant.id)
    assert solde(depot, courant) == Decimal("425.00")


def test_rg13_autre_compte_du_virement_supprime(
    admin: AdminService, comptes: CompteService, operations: OperationService,
    courant: CompteBancaire, livret: CompteBancaire, en_admin: Callable[[], None],
) -> None:
    operations.virer_entre_mes_comptes(courant.id, livret.id, Decimal(10))
    operations.retirer(livret.id, Decimal(10))
    comptes.supprimer_compte(livret.id)
    en_admin()
    with pytest.raises(exceptions.AnnulationImpossibleError):
        admin.annuler_derniere_operation(courant.id)


# ---------- Statistiques ----------


def test_statistiques(admin: AdminService, operations: OperationService,
                      courant: CompteBancaire, livret: CompteBancaire,
                      compte_de_bob: CompteBancaire, en_admin: Callable[[], None]) -> None:
    operations.deposer(livret.id, Decimal("20.50"))
    operations.retirer(courant.id, Decimal(100))
    operations.virer(courant.id, compte_de_bob.iban, Decimal(50))
    en_admin()
    stats = admin.statistiques()
    assert (stats.nb_clients, stats.nb_comptes) == (2, 3)
    assert stats.total_depots == Decimal("520.50")  # ni les retraits ni les virements


def test_statistiques_sans_les_depots_annules(admin: AdminService, courant: CompteBancaire,
                                              en_admin: Callable[[], None]) -> None:
    en_admin()
    admin.annuler_derniere_operation(courant.id)
    assert admin.statistiques().total_depots == Decimal("0.00")
