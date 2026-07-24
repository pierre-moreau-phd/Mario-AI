"""Act 2 (plan-preuve) : les 4 champions entraînés sur des niveaux VARIÉS sont
lâchés sur un niveau JAMAIS VU, en fantômes colorés superposés. On doit voir la
vision longue (🟩) filer pendant que la quasi-aveugle (🟥) meurt tôt.

Usage : python -m render.render_generalize [out.mp4] [stride]
"""
from __future__ import annotations
import sys, subprocess
import numpy as np
import pygame
from engine.game import Game, PLAYER_W, PLAYER_H
from engine.levels import random_level
from ai.policy import Policy
from train import VARIANTS, GEOM
from render.render_race import (_draw_world, _draw_ghost, _text,
                                SCALE, SCREEN_W, SCREEN_H, FPS, LABELS)

RUNS = "runs"
ORDER = ["courte", "moyenne", "longue", "longue_ennemis"]
BEST_SEED = {"courte": 1, "moyenne": 2, "longue": 2, "longue_ennemis": 2}


def _sk(name):
    v = VARIANTS[name]
    return dict(ahead=v["ahead"], see_enemies=v["see_enemies"], **GEOM)


def _rollout(pol, name, lv):
    g = Game(lv, max_frames=lv.w * 14)
    sk = _sk(name)
    traj = []
    while True:
        traj.append((g.x, g.y))
        done = g.step(*((pol.forward(g.sense(**sk)) > 0)[:2]))
        if done:
            traj.append((g.x, g.y))
            break
    return np.array(traj, np.float32), g.won, g.progress()


def _enemy_frames(lv, n):
    g = Game(lv)
    fr = []
    for _ in range(n):
        fr.append([(e.kind, e.x, e.y, e.w, e.h) for e in g.enemies
                   if e.alive and (e.kind != "piranha" or e.emerged)])
        g.tick_enemies()
    return fr


def _pick(champs, candidates):
    """Choisit un niveau où la vision longue va loin et la courte cale tôt."""
    best = None
    for s in candidates:
        lv = random_level(s)
        res = {n: _rollout(champs[n], n, lv) for n in ORDER}
        sc = res["longue"][2] - res["courte"][2] + (1.0 if res["longue"][1] else 0)
        if best is None or sc > best[0]:
            best = (sc, s, res, lv)
    return best[1], best[2], best[3]


def render(out, stride=3):
    champs = {n: Policy.load(f"{RUNS}/gen_champion_{n}_s{BEST_SEED[n]}.npz") for n in ORDER}
    seed, res, lv = _pick(champs, range(500000, 500020))
    trajs = {n: res[n][0] for n in ORDER}
    won = {n: res[n][1] for n in ORDER}
    print(f"niveau démo seed={seed} | " +
          " ".join(f"{n}:{100*res[n][2]:.0f}%{'★' if won[n] else ''}" for n in ORDER))

    T = max(len(t) for t in trajs.values())
    enemies = _enemy_frames(lv, T + 2)

    pygame.init()
    surf = pygame.Surface((SCREEN_W, SCREEN_H))
    big = pygame.font.SysFont("Arial", 42, bold=True)
    small = pygame.font.SysFont("Arial", 20, bold=True)

    proc = subprocess.Popen(
        ["ffmpeg", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
         "-s", f"{SCREEN_W}x{SCREEN_H}", "-r", str(FPS), "-i", "-",
         "-pix_fmt", "yuv420p", "-vcodec", "libx264", "-crf", "20", out],
        stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    for f in range(0, T, stride):
        xs = [float(trajs[n][min(f, len(trajs[n]) - 1)][0]) for n in ORDER]
        leader = max(xs)
        cam_x = max(0, min(leader * SCALE - SCREEN_W * 0.40,
                           lv.width_px * SCALE - SCREEN_W))
        _draw_world(surf, lv, cam_x, enemies[min(f, len(enemies) - 1)], small)

        for n in ORDER:
            t = trajs[n]
            active = f < len(t) - 1
            x, y = t[min(f, len(t) - 1)]
            _draw_ghost(surf, x, y, cam_x, tuple(VARIANTS[n]["color"]), active)

        _text(surf, "NIVEAU JAMAIS VU", 24, 20, big)
        # légende + statut, panneau translucide en haut à gauche (zone de ciel)
        panel = pygame.Surface((340, 150), pygame.SRCALPHA)
        panel.fill((0, 0, 0, 130))
        surf.blit(panel, (20, 80))
        y0 = 90
        for n in ORDER:
            t = trajs[n]
            dead = (f >= len(t) - 1) and not won[n]
            fin = won[n] and f >= len(t) - 1
            col = tuple(VARIANTS[n]["color"])
            pygame.draw.rect(surf, col, (32, y0, 22, 22))
            pygame.draw.rect(surf, (0, 0, 0), (32, y0, 22, 22), 1)
            tag = "  - FINI !" if fin else ("  - mort" if dead else "")
            _text(surf, LABELS[n] + tag, 62, y0 - 1, small,
                  (140, 140, 140) if dead else (255, 255, 255))
            y0 += 32

        proc.stdin.write(pygame.image.tostring(surf, "RGB"))

    for _ in range(FPS):                        # gel final 1 s
        proc.stdin.write(pygame.image.tostring(surf, "RGB"))
    proc.stdin.close(); proc.wait(); pygame.quit()
    print(f"écrit -> {out}")


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else f"{RUNS}/generalize.mp4"
    stride = int(sys.argv[2]) if len(sys.argv) > 2 else 3
    render(out, stride)
