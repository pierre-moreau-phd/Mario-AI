"""Rendu NUÉE : toute la population des 4 variantes lâchée sur un niveau jamais
vu. Chaque IA = une pastille de sa couleur ; quand elle meurt, elle RESTE là où
elle a calé (elle se fane). La caméra recule (zoom-to-fit) pour tout garder à
l'écran → on lit le « cimetière » : le nuage 2-cases meurt tôt, le nuage 8-cases
atteint le drapeau. La thèse en un seul plan.

Usage : python -m render.render_nuee [out.mp4] [seed] [stride]
"""
from __future__ import annotations
import sys, subprocess
import numpy as np
import pygame
from engine.game import Game, TILE, PLAYER_W
from engine.levels import random_level
from ai.policy import Policy, action
from train import VARIANTS, GEOM
from render.render_race import SCREEN_W, SCREEN_H, FPS, LABELS
from render import skin

ORDER = ["courte", "moyenne", "longue", "longue_ennemis"]
SKY = (92, 148, 214)
GROUND_Y = int(SCREEN_H * 0.80)
MAX_S, MARGIN_W = 2.2, 3 * TILE
BIG = None


def _load_pop(name):
    d = np.load(f"runs/pop_{name}.npz")
    return [Policy(d["w1"][i], d["b1"][i], d["w2"][i], d["b2"][i])
            for i in range(d["w1"].shape[0])]


def _rollout(pol, sk, lv):
    g = Game(lv, max_frames=lv.w * 14)
    traj = []
    while True:
        traj.append((g.x, g.y))
        if g.step(*action(pol.forward(g.sense(**sk)))):
            traj.append((g.x, g.y))
            break
    return np.array(traj, np.float32), g.won


def _enemy_frames(lv, n):
    g = Game(lv)
    fr = []
    for _ in range(n):
        fr.append([(e.kind, e.x, e.y, e.w, e.h) for e in g.enemies
                   if e.alive and (e.kind != "piranha" or e.emerged)])
        g.tick_enemies()
    return fr


def render(out, seed=500002, stride=2):
    lv = random_level(seed)
    agents = []          # (variant, traj, won)
    for name in ORDER:
        v = VARIANTS[name]
        sk = dict(ahead=v["ahead"], see_enemies=v["see_enemies"], **GEOM)
        for pol in _load_pop(name):
            traj, won = _rollout(pol, sk, lv)
            agents.append((name, traj, won))
    T = max(len(t) for _, t, _ in agents)
    enemies = _enemy_frames(lv, T + 2)
    print(f"seed {seed} | {len(agents)} IA | T={T}", flush=True)

    pygame.init()
    surf = pygame.Surface((SCREEN_W, SCREEN_H))
    big = pygame.font.SysFont("Arial", 40, bold=True)
    small = pygame.font.SysFont("Arial", 22, bold=True)
    ground_world = lv.ground_top * TILE
    min_s = SCREEN_W / lv.width_px
    proc = subprocess.Popen(
        ["ffmpeg", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
         "-s", f"{SCREEN_W}x{SCREEN_H}", "-r", str(FPS), "-i", "-",
         "-pix_fmt", "yuv420p", "-vcodec", "libx264", "-crf", "20", out],
        stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    cam_left = float(lv.start[0]); scale = MAX_S      # état caméra lissé
    for f in range(0, T, stride):
        pos = [(name, t[min(f, len(t) - 1)], (f < len(t) - 1), won)
               for (name, t, won) in agents]
        xs = [p[1][0] for p in pos]
        lo, hi = min(xs), max(xs)
        half = max((hi - lo) / 2 + MARGIN_W, SCREEN_W / (2 * MAX_S))
        tgt_scale = max(min_s, min(MAX_S, SCREEN_W / (2 * half)))
        center = (lo + hi) / 2
        tgt_left = center - (SCREEN_W / tgt_scale) / 2
        scale += (tgt_scale - scale) * 0.12         # lissage
        cam_left += (tgt_left - cam_left) * 0.12

        def sx(wx):
            return int((wx - cam_left) * scale)

        def sy(wy):
            return int(GROUND_Y + (wy - ground_world) * scale)

        surf.fill(SKY)
        ts = max(1, int(round(TILE * scale)))
        c0 = max(0, int(cam_left // TILE) - 1)
        c1 = min(lv.w, int((cam_left + SCREEN_W / scale) // TILE) + 2)
        for col in range(c0, c1):
            if not lv.is_solid(col, lv.ground_top):        # fosse
                pygame.draw.rect(surf, (34, 40, 58),
                                 (sx(col * TILE), sy(ground_world), ts + 1, SCREEN_H))
        for col in range(c0, c1):
            for row in range(lv.h):
                if lv.solid[row, col]:
                    top = (row == 0) or (not lv.solid[row - 1, col])
                    surf.blit(skin.tile(int(lv.tkind[row, col]), top, ts),
                              (sx(col * TILE), sy(row * TILE)))
        # drapeau
        surf.blit(skin.flag(ts), (sx(lv.flag_x), sy((lv.ground_top - 1) * TILE)))
        # mobs de référence
        for (kind, ex, ey, ew, eh) in enemies[min(f, len(enemies) - 1)]:
            surf.blit(skin.enemy(kind, max(2, int(ew / TILE * ts)), max(2, int(eh / TILE * ts))),
                      (sx(ex), sy(ey)))
        # pastilles : morts d'abord (fanées), vivantes au-dessus
        r = max(7, int(PLAYER_W * scale * 0.6))
        alive_count = {n: 0 for n in ORDER}
        for draw_alive in (False, True):
            for (name, (x, y), alive, won) in pos:
                if alive != draw_alive:
                    continue
                if alive:
                    alive_count[name] += 1
                col = VARIANTS[name]["color"]
                cx, cy = sx(x) + r, sy(y) + r
                if alive or won:
                    pygame.draw.circle(surf, col, (cx, cy), r)
                    pygame.draw.circle(surf, (255, 255, 255), (cx, cy), r, 1)
                else:                                      # morte : figée, couleur atténuée mais lisible
                    dim = tuple(min(255, int(c * 0.5 + 70)) for c in col)
                    pygame.draw.circle(surf, dim, (cx, cy), r)

        # HUD
        surf.blit(big.render("NIVEAU JAMAIS VU", True, (0, 0, 0)), (26, 22))
        surf.blit(big.render("NIVEAU JAMAIS VU", True, (255, 255, 255)), (24, 20))
        panel = pygame.Surface((330, 150), pygame.SRCALPHA); panel.fill((0, 0, 0, 130))
        surf.blit(panel, (20, 78))
        y0 = 90
        for name in ORDER:
            col = VARIANTS[name]["color"]
            pygame.draw.circle(surf, col, (40, y0 + 11), 10)
            txt = f"{LABELS[name]}  ·  {alive_count[name]} en vie"
            surf.blit(small.render(txt, True, (255, 255, 255)), (60, y0))
            y0 += 32
        proc.stdin.write(pygame.image.tostring(surf, "RGB"))

    for _ in range(FPS):
        proc.stdin.write(pygame.image.tostring(surf, "RGB"))
    proc.stdin.close(); proc.wait(); pygame.quit()
    print("écrit ->", out, flush=True)


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "runs/nuee.mp4"
    seed = int(sys.argv[2]) if len(sys.argv) > 2 else 500002
    stride = int(sys.argv[3]) if len(sys.argv) > 3 else 2
    render(out, seed, stride)
