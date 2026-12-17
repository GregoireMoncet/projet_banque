"""Relief imaginaire et ses courbes de niveau : calcul pur, sans Tkinter.

Le relief est un bruit de Perlin qui dérive lentement ; ses courbes de niveau sont
extraites avec l'algorithme « marching squares », puis chaînées en lignes continues.
"""

import random
from bisect import bisect_left
from collections.abc import Sequence
from itertools import pairwise
from math import floor

Point = tuple[float, float]

# Pour chaque configuration des 4 coins d'une case, les côtés que la courbe relie.
# Côtés : 0 = haut, 1 = droite, 2 = bas, 3 = gauche.
_SEGMENTS: dict[int, tuple[tuple[int, int], ...]] = {
    1: ((3, 2),), 14: ((3, 2),), 2: ((2, 1),), 13: ((2, 1),), 3: ((3, 1),), 12: ((3, 1),),
    4: ((0, 1),), 11: ((0, 1),), 6: ((0, 2),), 9: ((0, 2),), 7: ((3, 0),), 8: ((3, 0),),
    5: ((3, 0), (2, 1)), 10: ((3, 2), (0, 1)),
}


class Relief:
    """Bruit de Perlin à deux dimensions, déformé par le temps."""

    FREQUENCE = 0.0022

    def __init__(self, graine: int | None = None) -> None:
        permutation = list(range(256))
        random.Random(graine).shuffle(permutation)
        self._perm = permutation * 2

    def altitudes(self, colonnes: int, lignes: int, pas: float, temps: float) -> list[float]:
        """Altitudes (entre -1 et 1) d'une grille, rangée ligne par ligne."""
        f = self.FREQUENCE * pas
        return [
            0.75 * self._bruit(i * f + temps, j * f)
            + 0.25 * self._bruit(i * f * 2.1, j * f * 2.1 - temps)
            for j in range(lignes)
            for i in range(colonnes)
        ]

    def _bruit(self, x: float, y: float) -> float:
        perm = self._perm
        colonne, ligne = floor(x), floor(y)
        x -= colonne
        y -= ligne
        colonne &= 255
        ligne &= 255
        u = x * x * x * (x * (x * 6 - 15) + 10)
        v = y * y * y * (y * (y * 6 - 15) + 10)
        a, b = perm[colonne] + ligne, perm[colonne + 1] + ligne
        h1, h2, h3, h4 = perm[a], perm[b], perm[a + 1], perm[b + 1]
        n1 = (-x if h1 & 1 else x) + (-y if h1 & 2 else y)
        n2 = (1 - x if h2 & 1 else x - 1) + (-y if h2 & 2 else y)
        n3 = (-x if h3 & 1 else x) + (1 - y if h3 & 2 else y - 1)
        n4 = (1 - x if h4 & 1 else x - 1) + (1 - y if h4 & 2 else y - 1)
        haut = n1 + u * (n2 - n1)
        return haut + v * (n3 + u * (n4 - n3) - haut)


def courbes_de_niveau(altitudes: Sequence[float], colonnes: int,
                      niveaux: Sequence[float]) -> list[list[Point]]:
    """Lignes continues où l'altitude vaut un des `niveaux` (triés), en unités de grille."""
    # Un côté de case est identifié par 2 * noeud (horizontal) ou 2 * noeud + 1 (vertical).
    # Chaque côté touche au plus deux cases, donc a au plus deux voisins par niveau.
    voisins: list[dict[int, list[int]]] = [{} for _ in niveaux]
    lignes = len(altitudes) // colonnes
    for j in range(lignes - 1):
        for n in range(j * colonnes, (j + 1) * colonnes - 1):
            a, b = altitudes[n], altitudes[n + 1]
            d, c = altitudes[n + colonnes], altitudes[n + colonnes + 1]
            premier = bisect_left(niveaux, min(a, b, c, d))
            dernier = bisect_left(niveaux, max(a, b, c, d))
            for k in range(premier, dernier):
                niveau = niveaux[k]
                cas = ((a > niveau) << 3 | (b > niveau) << 2 | (c > niveau) << 1
                       | (d > niveau))
                cotes = (2 * n, 2 * n + 3, 2 * (n + colonnes), 2 * n + 1)
                for p, q in _SEGMENTS[cas]:
                    voisins[k].setdefault(cotes[p], []).append(cotes[q])
                    voisins[k].setdefault(cotes[q], []).append(cotes[p])

    def position(cote: int, niveau: float) -> Point:
        n, vertical = divmod(cote, 2)
        j, i = divmod(n, colonnes)
        debut, fin = altitudes[n], altitudes[n + (colonnes if vertical else 1)]
        t = (niveau - debut) / (fin - debut)
        return (i, j + t) if vertical else (i + t, j)

    return [
        [position(cote, niveau) for cote in chaine]
        for niveau, liens in zip(niveaux, voisins, strict=True)
        for chaine in _chainer(liens)
    ]


def adoucir(courbe: list[Point]) -> list[Point]:
    """Remplace les points par les milieux des segments, ce qui efface les pointes."""
    milieux = [((x1 + x2) / 2, (y1 + y2) / 2)
               for (x1, y1), (x2, y2) in pairwise(courbe)]
    if courbe[0] == courbe[-1]:
        return [*milieux, milieux[0]]
    return [courbe[0], *milieux, courbe[-1]]


def _chainer(voisins: dict[int, list[int]]) -> list[list[int]]:
    """Relie les côtés voisins en chaînes : d'abord les lignes ouvertes, puis les boucles."""
    chaines: list[list[int]] = []
    vus: set[int] = set()
    extremites = [cote for cote, liens in voisins.items() if len(liens) == 1]
    for depart in (*extremites, *voisins):
        if depart in vus:
            continue
        chaine = [depart]
        vus.add(depart)
        suivant: int | None = depart
        while suivant is not None:
            suivant = next((v for v in voisins[chaine[-1]] if v not in vus), None)
            if suivant is not None:
                chaine.append(suivant)
                vus.add(suivant)
        if len(voisins[depart]) == 2:
            chaine.append(depart)  # boucle : on revient au point de départ
        chaines.append(chaine)
    return chaines
