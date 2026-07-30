"""Skin visuel = assets Kenney « Pixel Platformer » (CC0). Charge + cache les
sprites 18×18 et les fournit mis à l'échelle. Aucun asset Nintendo.

Mapping (index de tuile Kenney) :
- terrain  : sol=herbe 1 / terre 5 · tuyau=vert 17/37 · bloc « ? » 10 · drapeau 111
- mobs     : goomba=15 · koopa=0 (vert) · carapace=8 · piranha=tuile 13 (rouge)
- joueurs  : un personnage Kenney par variante (couleur assortie à la légende)
"""
from __future__ import annotations
import os
import pygame

TILES = os.path.join(os.path.dirname(__file__), "..", "assets", "kenney", "Tiles")
CHARS = os.path.join(TILES, "Characters")
_cache: dict = {}

# personnage Kenney assorti à la couleur de chaque variante
CHAR = {"courte": 4, "moyenne": 2, "longue": 0, "longue_ennemis": 6}
ENEMY = {"goomba": 15, "koopa": 0, "shell": 8}     # dossier Characters
PIRANHA_IDX = 13                                    # dossier Tiles (rouge à dents)


def _scaled(folder, idx, w, h):
    ck = (folder, idx, w, h)
    if ck not in _cache:
        img = pygame.image.load(os.path.join(folder, f"tile_{idx:04d}.png"))
        _cache[ck] = pygame.transform.scale(img, (w, h))
    return _cache[ck]


def tile(kind, top, size):
    """kind: 1 sol · 2 tuyau · 3 bloc ? · 4 brique. top = pas de solide au-dessus."""
    if kind == 3:
        idx = 10          # bloc « ? » doré
    elif kind == 4:
        idx = 26          # brique / caisse
    elif kind == 2:
        idx = 17 if top else 37
    else:
        idx = 1 if top else 5
    return _scaled(TILES, idx, size, size)


def flag(size):
    return _scaled(TILES, 111, size, size)


def enemy(kind, w, h):
    if kind == "piranha":
        return _scaled(TILES, PIRANHA_IDX, w, h)
    return _scaled(CHARS, ENEMY.get(kind, 15), w, h)


def player(name, size, alpha=255):
    spr = _scaled(CHARS, CHAR.get(name, 0), size, size)
    if alpha < 255:
        spr = spr.copy()
        spr.set_alpha(alpha)
    return spr
