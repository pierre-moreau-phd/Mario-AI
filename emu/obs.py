"""Observation façon MarI/O : grille de tuiles de collision lue dans la RAM SMB
+ position des ennemis. Fenêtre CENTRÉE sur Mario (croppable en portée = l'axe
de l'expérience « jusqu'où faut-il voir »).

Adresses RAM SMB (datacrystal / Chrispresso) :
  $006D page joueur · $0086 x joueur (dans la page) · $03B8 y joueur (viewport)
  $071A/$071C page/x du bord GAUCHE de l'écran (scroll)
  $0500.. buffer de tuiles de COLLISION (2 pages de 16 col × 13 lignes)
  ennemis : $000F.. actif · $006E.. page · $0087.. x · $00CF.. y (5 slots)
"""
from __future__ import annotations
import numpy as np

A_PAGE, A_X, A_Y = 0x6D, 0x86, 0x03B8
SCR_PAGE, SCR_X = 0x071A, 0x071C
E_FLAG, E_PAGE, E_X, E_Y = 0x0F, 0x6E, 0x87, 0xCF
TILE_BASE, PAGE_SZ = 0x0500, 16 * 13


def mario_level(ram):
    return int(ram[A_PAGE]) * 256 + int(ram[A_X]), int(ram[A_Y])


def screen_left(ram):
    return int(ram[SCR_PAGE]) * 256 + int(ram[SCR_X])


def tile_at(col, row, ram):
    """Tuile de collision à la colonne de NIVEAU `col`, ligne écran `row` (0..12)."""
    if row < 0 or row > 12:
        return 0
    page = (col // 16) % 2
    return int(ram[TILE_BASE + page * PAGE_SZ + row * 16 + (col % 16)])


def mario_rc(ram):
    mx, my = mario_level(ram)
    return mx // 16, (my - 32) // 16


def enemies_level(ram):
    out = []
    for i in range(5):
        if ram[E_FLAG + i]:
            out.append((int(ram[E_PAGE + i]) * 256 + int(ram[E_X + i]),
                        int(ram[E_Y + i])))
    return out


def enemy_cells(ram):
    return {(ex // 16, (ey - 32) // 16) for ex, ey in enemies_level(ram)}


def observe(ram, ahead=8, back=2, up=5, down=4, see_enemies=False, enemy_channel="inline"):
    """Fenêtre centrée sur Mario -> vecteur d'obs (décor + éventuel canal ennemis)."""
    mc, mr = mario_rc(ram)
    danger = enemy_cells(ram) if see_enemies else set()
    sep = see_enemies and enemy_channel == "separate"
    terrain, enem = [], []
    for dr in range(-up, down + 1):
        for dc in range(-back, ahead + 1):
            c, r = mc + dc, mr + dr
            is_en = see_enemies and (c, r) in danger
            solid = tile_at(c, r, ram) != 0
            if see_enemies and not sep and is_en:
                terrain.append(-1.0)
            else:
                terrain.append(1.0 if solid else 0.0)
            if sep:
                enem.append(1.0 if is_en else 0.0)
    parts = [np.array(terrain, np.float32)]
    if sep:
        parts.append(np.array(enem, np.float32))
    return np.concatenate(parts)


def obs_size(ahead=8, back=2, up=5, down=4, see_enemies=False, enemy_channel="inline"):
    grid = (back + ahead + 1) * (up + down + 1)
    return grid + (grid if (see_enemies and enemy_channel == "separate") else 0)
