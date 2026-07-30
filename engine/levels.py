"""Niveaux. `level_1()` = recréation fidèle de World 1-1 (tracé + bestiaire),
avec NOS primitives (habillage Kenney/maison au montage, aucun asset Nintendo).
`random_level(seed)` = niveaux « jamais vus » pour le test de généralisation.
"""
from __future__ import annotations
import numpy as np
from .game import Level, TILE

H = 15
GROUND_TOP = 13           # sol = rangées 13,14


def _base(w_cols):
    lv = Level(w_cols, H, GROUND_TOP)
    lv.fill_solid(0, w_cols - 1, GROUND_TOP, H - 1)
    return lv


def _pipe(lv, col, height):
    """Tuyau large de 2 tuiles. Retourne la rangée du haut du tuyau."""
    top = GROUND_TOP - height
    lv.fill_solid(col, col + 1, top, GROUND_TOP - 1, kind=2)   # 2 = tuyau
    return top


def _blocks(lv, c0, c1, row):
    lv.fill_solid(c0, c1, row, row, kind=3)                    # 3 = bloc « ? »


def _staircase(lv, col0, steps, kind=1):
    """Escalier ascendant (façon fin de 1-1)."""
    for i in range(steps):
        lv.fill_solid(col0 + i, col0 + i, GROUND_TOP - 1 - i, GROUND_TOP - 1, kind=kind)


def _row(lv, c0, pattern, row):
    """Rangée de blocs : pattern = liste de kinds (3=?, 4=brique)."""
    for j, k in enumerate(pattern):
        lv.fill_solid(c0 + j, c0 + j, row, row, kind=k)


def level_1():
    W = 224
    lv = _base(W)

    # début : 1er Goomba ; bloc ? isolé, rangée brique/?/brique/?/brique, ? haut
    lv.add_goomba(22)
    _row(lv, 16, [3], GROUND_TOP - 4)
    _row(lv, 20, [4, 3, 4, 3, 4], GROUND_TOP - 4)
    _row(lv, 22, [3], GROUND_TOP - 8)

    # 4 tuyaux croissants 2/3/4/4 (piranhas ; ils se rétractent quand on approche)
    _pipe(lv, 28, 2)
    t2 = _pipe(lv, 38, 3); lv.add_piranha(38, t2, offset=0)
    t3 = _pipe(lv, 46, 4); lv.add_piranha(46, t3, offset=50)
    t4 = _pipe(lv, 57, 4); lv.add_piranha(57, t4, offset=100)

    # paire de Goombas après les tuyaux, puis 1er trou (espacé pour l'élan)
    lv.add_goomba(62); lv.add_goomba(64)
    lv.carve(74, 76, GROUND_TOP, H - 1)

    # section briques (+ coin) + paire de Goombas + Koopa
    _row(lv, 80, [4, 4, 3, 4], GROUND_TOP - 4)
    lv.add_goomba(88); lv.add_goomba(90)
    lv.add_koopa(100)

    # briques à deux niveaux + 2e trou
    _row(lv, 104, [4, 4, 4, 4], GROUND_TOP - 4)
    _row(lv, 106, [3, 4, 3], GROUND_TOP - 8)
    lv.carve(118, 120, GROUND_TOP, H - 1)

    # ligne droite + paire de Goombas + pyramide de briques (montée/descente)
    lv.add_goomba(130); lv.add_goomba(132)
    for i in range(4):
        lv.fill_solid(148 + i, 148 + i, GROUND_TOP - 1 - i, GROUND_TOP - 1, kind=4)
    for i in range(4):
        lv.fill_solid(152 + i, 152 + i, GROUND_TOP - 1 - (3 - i), GROUND_TOP - 1, kind=4)
    lv.add_goomba(170)

    # 3e trou court + escalier final (briques) montant vers le mât d'arrivée
    lv.carve(182, 183, GROUND_TOP, H - 1)
    _staircase(lv, 198, 8, kind=4)
    lv.flag_col = 220
    return lv


def random_level(seed, w_cols=210):
    rng = np.random.default_rng(seed)
    lv = _base(w_cols)
    col = 14
    while col < w_cols - 16:
        r = rng.random()
        if r < 0.3:
            width = int(rng.integers(2, 4))
            lv.carve(col, col + width - 1, GROUND_TOP, H - 1)
            col += width + int(rng.integers(3, 6))
        elif r < 0.5:
            h = int(rng.integers(2, 4))         # tuyaux ≤3 (faisables comme 1-1)
            top = _pipe(lv, col, h)
            if h >= 3:
                lv.add_piranha(col, top, offset=int(rng.integers(0, 120)))
            col += int(rng.integers(5, 9))
        elif r < 0.7:
            (lv.add_koopa if rng.random() < 0.3 else lv.add_goomba)(col)
            col += int(rng.integers(4, 8))
        else:
            col += int(rng.integers(3, 6))
    _staircase(lv, w_cols - 14, 6)
    lv.flag_col = w_cols - 5
    return lv
