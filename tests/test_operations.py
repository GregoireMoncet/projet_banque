"""Tests des opérations bancaires (RG7 à RG12, RG17)."""

from decimal import Decimal

import pytest

from kampusbank.domaine import exceptions
from kampusbank.domaine.compte_bancaire import CompteBancaire
from kampusbank.domaine.enums import TypeTransaction
from kampusbank.persistance.depot_memoire import DepotMemoire
from kampusbank.service.compte_service import CompteService
from kampusbank.service.operation_service import OperationService
from kampusbank.service.session import Session


def solde(depot: DepotMemoire, compte: CompteBancaire) -> Decimal:
    relu = depot.trouver_compte(compte.id)
    assert relu is not None
    return relu.solde


def bloquer(depot: DepotMemoire, compte: CompteBancaire) -> None:
    """En attendant l'espace administrateur (jalon 3), on bloque via le dépôt."""
    relu = depot.trouver_compte(compte.id)
    assert relu is not None
    relu.bloquer()
    depot.mettre_a_jour_compte(relu)


# ---------- RG8 : dépôt ----------


def test_rg8_depot(operations: OperationService, depot: DepotMemoire,
                   courant: CompteBancaire) -> None:
    transaction = operations.deposer(courant.id, Decimal("1.00"), "Espèces")
    assert solde(depot, courant) == Decimal("501.00")
    assert transaction.type is TypeTransaction.DEPOT
    assert transaction.compte_destinataire_id == courant.id
    assert transaction.compte_source_id is None
    assert transaction.libelle == "Espèces"
    assert transaction.id > 0


def test_rg8_depot_inferieur_au_minimum(operations: OperationService, depot: DepotMemoire,
                                        courant: CompteBancaire) -> None:
    with pytest.raises(exceptions.MontantMinimumError):
        operations.deposer(courant.id, Decimal("0.99"))
    assert solde(depot, courant) == Decimal("500.00")


def test_rg8_depot_sur_compte_bloque(operations: OperationService, depot: DepotMemoire,
                                     courant: CompteBancaire) -> None:
    bloquer(depot, courant)
    with pytest.raises(exceptions.CompteBloqueError):
        operations.deposer(courant.id, Decimal(10))


# ---------- RG9 : retrait ----------


def test_rg9_retrait(operations: OperationService, depot: DepotMemoire,
                     courant: CompteBancaire) -> None:
    transaction = operations.retirer(courant.id, Decimal("120.50"))
    assert solde(depot, courant) == Decimal("379.50")
    assert transaction.type is TypeTransaction.RETRAIT
    assert transaction.compte_source_id == courant.id
    assert transaction.compte_destinataire_id is None


@pytest.mark.parametrize("montant", ["1.00", "1000.00"])
def test_rg9_retrait_aux_bornes(operations: OperationService, depot: DepotMemoire,
                                courant: CompteBancaire, montant: str) -> None:
    operations.deposer(courant.id, Decimal(1000))
    operations.retirer(courant.id, Decimal(montant))
    assert solde(depot, courant) == Decimal("1500.00") - Decimal(montant)


def test_rg9_retrait_au_dessus_du_plafond(operations: OperationService, depot: DepotMemoire,
                                          courant: CompteBancaire) -> None:
    operations.deposer(courant.id, Decimal(2000))
    with pytest.raises(exceptions.PlafondDepasseError):
        operations.retirer(courant.id, Decimal("1000.01"))
    assert solde(depot, courant) == Decimal("2500.00")


def test_rg9_retrait_inferieur_au_minimum(operations: OperationService,
                                          courant: CompteBancaire) -> None:
    with pytest.raises(exceptions.MontantMinimumError):
        operations.retirer(courant.id, Decimal("0.50"))


def test_rg9_solde_jamais_negatif(operations: OperationService, depot: DepotMemoire,
                                  courant: CompteBancaire) -> None:
    with pytest.raises(exceptions.SoldeInsuffisantError):
        operations.retirer(courant.id, Decimal("500.01"))
    assert solde(depot, courant) == Decimal("500.00")


def test_rg9_retrait_de_tout_le_solde(operations: OperationService, depot: DepotMemoire,
                                      courant: CompteBancaire) -> None:
    operations.retirer(courant.id, Decimal("500.00"))
    assert solde(depot, courant) == Decimal("0.00")


def test_rg7_retrait_sur_compte_bloque(operations: OperationService, depot: DepotMemoire,
                                       courant: CompteBancaire) -> None:
    bloquer(depot, courant)
    with pytest.raises(exceptions.CompteBloqueError):
        operations.retirer(courant.id, Decimal(10))
    assert solde(depot, courant) == Decimal("500.00")


# ---------- RG17 : format des montants ----------


@pytest.mark.parametrize("montant", ["10.555", "-10", "0"])
def test_rg17_montant_mal_forme(operations: OperationService, courant: CompteBancaire,
                                montant: str) -> None:
    with pytest.raises(exceptions.MontantInvalideError):
        operations.deposer(courant.id, Decimal(montant))


# ---------- RG10 et RG11 : virements ----------


def test_rg10_virement_entre_mes_comptes(operations: OperationService, depot: DepotMemoire,
                                         courant: CompteBancaire,
                                         livret: CompteBancaire) -> None:
    emis, recu = operations.virer_entre_mes_comptes(courant.id, livret.id, Decimal(200))
    assert solde(depot, courant) == Decimal("300.00")
    assert solde(depot, livret) == Decimal("200.00")
    assert emis.type is TypeTransaction.VIREMENT_EMIS
    assert recu.type is TypeTransaction.VIREMENT_RECU


def test_rg10_virement_vers_un_autre_client_par_iban(operations: OperationService,
                                                     depot: DepotMemoire,
                                                     courant: CompteBancaire,
                                                     compte_de_bob: CompteBancaire) -> None:
    saisie = "  " + compte_de_bob.iban.lower() + " "  # saisie approximative acceptée
    operations.virer(courant.id, saisie, Decimal("75.25"), "Remboursement")
    assert solde(depot, courant) == Decimal("424.75")
    assert solde(depot, compte_de_bob) == Decimal("75.25")


def test_rg11_virement_produit_deux_transactions(operations: OperationService,
                                                 depot: DepotMemoire,
                                                 courant: CompteBancaire,
                                                 compte_de_bob: CompteBancaire) -> None:
    emis, recu = operations.virer(courant.id, compte_de_bob.iban, Decimal(10), "Loyer")
    for t in (emis, recu):
        assert t.compte_source_id == courant.id
        assert t.compte_destinataire_id == compte_de_bob.id
        assert t.montant == Decimal(10)
        assert t.libelle == "Loyer"
    assert emis in depot.transactions_du_compte(courant.id)
    assert recu in depot.transactions_du_compte(compte_de_bob.id)
    assert emis not in depot.transactions_du_compte(compte_de_bob.id)


def test_rg10_virement_solde_insuffisant(operations: OperationService, depot: DepotMemoire,
                                         courant: CompteBancaire,
                                         compte_de_bob: CompteBancaire) -> None:
    with pytest.raises(exceptions.SoldeInsuffisantError):
        operations.virer(courant.id, compte_de_bob.iban, Decimal("500.01"))
    assert solde(depot, courant) == Decimal("500.00")
    assert solde(depot, compte_de_bob) == Decimal("0.00")


def test_rg10_virement_inferieur_au_minimum(operations: OperationService,
                                            courant: CompteBancaire,
                                            compte_de_bob: CompteBancaire) -> None:
    with pytest.raises(exceptions.MontantMinimumError):
        operations.virer(courant.id, compte_de_bob.iban, Decimal("0.99"))


def test_rg10_iban_inconnu(operations: OperationService, courant: CompteBancaire) -> None:
    with pytest.raises(exceptions.CompteIntrouvableError):
        operations.virer(courant.id, "FR76-KPBK-0000-0000-0000-0000-000", Decimal(10))


def test_rg10_iban_mal_forme(operations: OperationService, courant: CompteBancaire) -> None:
    with pytest.raises(exceptions.IbanInvalideError):
        operations.virer(courant.id, "FR76 1234", Decimal(10))


def test_virement_vers_le_meme_compte(operations: OperationService,
                                      courant: CompteBancaire) -> None:
    with pytest.raises(exceptions.VirementInvalideError):
        operations.virer(courant.id, courant.iban, Decimal(10))


def test_virement_depuis_le_compte_d_un_autre(operations: OperationService,
                                              courant: CompteBancaire,
                                              compte_de_bob: CompteBancaire) -> None:
    with pytest.raises(exceptions.CompteNonAutoriseError):
        operations.virer(compte_de_bob.id, courant.iban, Decimal(10))


def test_rg11_virement_vers_compte_bloque_aucun_solde_modifie(
    operations: OperationService, depot: DepotMemoire, courant: CompteBancaire,
    compte_de_bob: CompteBancaire,
) -> None:
    bloquer(depot, compte_de_bob)
    with pytest.raises(exceptions.CompteBloqueError):
        operations.virer(courant.id, compte_de_bob.iban, Decimal(100))
    assert solde(depot, courant) == Decimal("500.00")  # le débit n'a pas eu lieu
    assert solde(depot, compte_de_bob) == Decimal("0.00")
    assert len(depot.transactions_du_compte(courant.id)) == 1  # seul le dépôt initial


def test_rg11_virement_depuis_compte_bloque(operations: OperationService, depot: DepotMemoire,
                                            courant: CompteBancaire,
                                            livret: CompteBancaire) -> None:
    bloquer(depot, courant)
    with pytest.raises(exceptions.CompteBloqueError):
        operations.virer_entre_mes_comptes(courant.id, livret.id, Decimal(10))
    assert solde(depot, livret) == Decimal("0.00")


def test_rg11_echec_au_credit_rien_n_est_enregistre(
    operations: OperationService, depot: DepotMemoire, courant: CompteBancaire,
    compte_de_bob: CompteBancaire, monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Même si le crédit échoue après le débit, aucun des deux n'est enregistré."""

    def credit_en_panne(self: CompteBancaire, montant: Decimal) -> None:
        raise exceptions.KampusBankError("Panne simulée")

    monkeypatch.setattr(CompteBancaire, "crediter", credit_en_panne)
    with pytest.raises(exceptions.KampusBankError, match="Panne simulée"):
        operations.virer(courant.id, compte_de_bob.iban, Decimal(100))
    assert solde(depot, courant) == Decimal("500.00")
    assert solde(depot, compte_de_bob) == Decimal("0.00")


# ---------- RG12 et RG2 ----------


def test_rg12_chaque_operation_reussie_est_historisee(operations: OperationService,
                                                      depot: DepotMemoire,
                                                      courant: CompteBancaire,
                                                      livret: CompteBancaire) -> None:
    operations.retirer(courant.id, Decimal(10))
    operations.virer_entre_mes_comptes(courant.id, livret.id, Decimal(20))
    with pytest.raises(exceptions.SoldeInsuffisantError):
        operations.retirer(courant.id, Decimal(999))  # échec : pas historisé
    types = [t.type for t in depot.transactions_du_compte(courant.id)]
    assert types == [TypeTransaction.DEPOT, TypeTransaction.RETRAIT,
                     TypeTransaction.VIREMENT_EMIS]


def test_rg2_operations_sans_connexion(operations: OperationService, session: Session,
                                       courant: CompteBancaire) -> None:
    session.fermer()
    with pytest.raises(exceptions.NonConnecteError):
        operations.deposer(courant.id, Decimal(10))


def test_operation_sur_compte_supprime(operations: OperationService, comptes: CompteService,
                                       livret: CompteBancaire) -> None:
    comptes.supprimer_compte(livret.id)
    with pytest.raises(exceptions.CompteIntrouvableError):
        operations.deposer(livret.id, Decimal(10))
