"""Tests de l'historique filtrable (RG12)."""

from datetime import date
from decimal import Decimal

import pytest

from kampusbank.domaine import exceptions
from kampusbank.domaine.compte_bancaire import CompteBancaire
from kampusbank.domaine.enums import TypeTransaction
from kampusbank.service.historique_service import HistoriqueService
from kampusbank.service.operation_service import OperationService
from tests.conftest import FausseHorloge

T = TypeTransaction


@pytest.fixture
def activite(operations: OperationService, horloge: FausseHorloge,
             courant: CompteBancaire, livret: CompteBancaire,
             compte_de_bob: CompteBancaire) -> None:
    """Une opération par jour, du 1er au 5 janvier 2026 (le dépôt initial est le 1er)."""
    horloge.avancer(jours=1)  # 2 janvier
    operations.retirer(courant.id, Decimal(50))
    horloge.avancer(jours=1)  # 3 janvier
    operations.virer_entre_mes_comptes(courant.id, livret.id, Decimal(100))
    horloge.avancer(jours=1)  # 4 janvier
    operations.virer(courant.id, compte_de_bob.iban, Decimal(20))
    horloge.avancer(jours=1)  # 5 janvier
    operations.deposer(livret.id, Decimal(30))


@pytest.mark.usefixtures("activite")
def test_rg12_tout_l_historique_du_plus_recent_au_plus_ancien(
    historique: HistoriqueService,
) -> None:
    types = [t.type for t in historique.historique()]
    assert types == [T.DEPOT, T.VIREMENT_EMIS, T.VIREMENT_RECU, T.VIREMENT_EMIS,
                     T.RETRAIT, T.DEPOT]


@pytest.mark.usefixtures("activite")
def test_rg12_filtre_par_compte(historique: HistoriqueService,
                                livret: CompteBancaire) -> None:
    types = [t.type for t in historique.historique(compte_id=livret.id)]
    assert types == [T.DEPOT, T.VIREMENT_RECU]


@pytest.mark.usefixtures("activite")
def test_rg12_filtre_par_type(historique: HistoriqueService) -> None:
    resultat = historique.historique(type_=T.VIREMENT_EMIS)
    assert [t.montant for t in resultat] == [Decimal("20.00"), Decimal("100.00")]


@pytest.mark.usefixtures("activite")
def test_rg12_filtre_par_periode_bornes_incluses(historique: HistoriqueService) -> None:
    resultat = historique.historique(debut=date(2026, 1, 2), fin=date(2026, 1, 3))
    # même heure pour les deux lignes du virement : la plus récemment créée d'abord
    assert [t.type for t in resultat] == [T.VIREMENT_RECU, T.VIREMENT_EMIS, T.RETRAIT]


@pytest.mark.usefixtures("activite")
def test_rg12_filtre_debut_seul(historique: HistoriqueService) -> None:
    assert len(historique.historique(debut=date(2026, 1, 5))) == 1


@pytest.mark.usefixtures("activite")
def test_rg12_filtres_combines(historique: HistoriqueService,
                               courant: CompteBancaire) -> None:
    resultat = historique.historique(compte_id=courant.id, type_=T.DEPOT,
                                     debut=date(2026, 1, 1), fin=date(2026, 1, 1))
    assert len(resultat) == 1
    assert resultat[0].montant == Decimal("500.00")


@pytest.mark.usefixtures("activite")
def test_rg12_ne_montre_pas_l_historique_des_autres(historique: HistoriqueService,
                                                    livret: CompteBancaire) -> None:
    # Le VIREMENT_RECU du compte de Bob n'apparaît pas dans l'historique d'Alice :
    # seul reste celui du virement interne vers son livret.
    recus = historique.historique(type_=T.VIREMENT_RECU)
    assert [t.compte_destinataire_id for t in recus] == [livret.id]


def test_historique_compte_d_un_autre_refuse(historique: HistoriqueService,
                                             compte_de_bob: CompteBancaire) -> None:
    with pytest.raises(exceptions.CompteNonAutoriseError):
        historique.historique(compte_id=compte_de_bob.id)


def test_periode_inversee(historique: HistoriqueService, courant: CompteBancaire) -> None:
    with pytest.raises(exceptions.DateInvalideError):
        historique.historique(debut=date(2026, 2, 1), fin=date(2026, 1, 1))


def test_historique_sans_connexion(historique: HistoriqueService) -> None:
    with pytest.raises(exceptions.NonConnecteError):
        historique.historique()
