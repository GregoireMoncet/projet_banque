"""Tests du fond topographique (calcul pur, sans fenêtre)."""

import pytest

from kampusbank.ihm.vues.relief import Relief, courbes_de_niveau


def test_une_bosse_donne_une_boucle_fermee() -> None:
    altitudes = [0, 0, 0, 0, 1, 0, 0, 0, 0]
    (courbe,) = courbes_de_niveau(altitudes, colonnes=3, niveaux=[0.5])
    assert courbe[0] == courbe[-1]
    assert set(courbe) == {(1, 0.5), (1.5, 1), (1, 1.5), (0.5, 1)}


def test_une_pente_donne_une_ligne_ouverte_par_niveau() -> None:
    altitudes = [0, 1, 2] * 3
    courbes = courbes_de_niveau(altitudes, colonnes=3, niveaux=[0.5, 1.5])
    assert [sorted(c) for c in courbes] == [
        [(0.5, 0), (0.5, 1), (0.5, 2)], [(1.5, 0), (1.5, 1), (1.5, 2)],
    ]


def test_un_terrain_plat_n_a_pas_de_courbe() -> None:
    assert courbes_de_niveau([0.5] * 9, colonnes=3, niveaux=[0.5]) == []


def test_relief_reproductible_et_borne() -> None:
    altitudes = Relief(graine=7).altitudes(30, 20, pas=26, temps=1.5)
    assert len(altitudes) == 600
    assert altitudes == Relief(graine=7).altitudes(30, 20, pas=26, temps=1.5)
    assert all(-1 <= a <= 1 for a in altitudes)


def test_les_courbes_suivent_le_niveau_demande() -> None:
    colonnes = 30
    altitudes = Relief(graine=7).altitudes(colonnes, 20, pas=26, temps=0)
    courbes = courbes_de_niveau(altitudes, colonnes, [0.05])
    assert courbes
    for x, y in (point for courbe in courbes for point in courbe):
        i, j = int(x), int(y)
        n = j * colonnes + i
        voisin = n + 1 if x != i else n + colonnes if y != j else n
        t = (x - i) + (y - j)
        altitude = altitudes[n] + t * (altitudes[voisin] - altitudes[n])
        assert altitude == pytest.approx(0.05)
