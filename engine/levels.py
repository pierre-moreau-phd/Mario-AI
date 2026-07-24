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


def _staircase(lv, col0, steps):
    """Escalier ascendant (façon fin de 1-1)."""
    for i in range(steps):
        lv.fill_solid(col0 + i, col0 + i, GROUND_TOP - 1 - i, GROUND_TOP - 1)


def level_1():
    W = 224
    lv = _base(W)

    # rangées de blocs (briques / blocs ?) à hauteur de saut
    _blocks(lv, 16, 16, GROUND_TOP - 4)
    _blocks(lv, 20, 24, GROUND_TOP - 4)
    _blocks(lv, 77, 79, GROUND_TOP - 4)
    _blocks(lv, 118, 122, GROUND_TOP - 4)
    _blocks(lv, 168, 170, GROUND_TOP - 4)

    # 4 tuyaux de hauteur croissante (les 3 derniers avec plante piranha)
    _pipe(lv, 28, 2)
    t2 = _pipe(lv, 38, 3)
    t3 = _pipe(lv, 46, 3)
    t4 = _pipe(lv, 57, 3)
    lv.add_piranha(38, t2, offset=0)
    lv.add_piranha(46, t3, offset=45)
    lv.add_piranha(57, t4, offset=90)

    # 2 trous (largeur 3) — franchissables seulement avec de l'élan
    lv.carve(86, 88, GROUND_TOP, H - 1)
    lv.carve(150, 152, GROUND_TOP, H - 1)

    # bestiaire
    lv.add_goomba(22)
    lv.add_goomba(51)                    # entre les tuyaux
    lv.add_goomba(80); lv.add_goomba(82)  # paire
    lv.add_koopa(100)
    lv.add_goomba(112)
    lv.add_goomba(135)
    lv.add_goomba(160); lv.add_goomba(162)  # paire
    lv.add_goomba(185)

    # escalier de fin + mât d'arrivée
    _staircase(lv, 196, 8)
    lv.flag_col = 214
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
