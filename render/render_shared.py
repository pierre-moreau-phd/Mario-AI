"""Rendu de la COURSE PARTAGÉE (plan A) : les 4 champions dans un seul monde,
ennemis partagés, vraies collisions. On voit les morts se produire SUR les mobs.

Usage : python -m render.render_shared [out.mp4] [stride]
"""
from __future__ import annotations
import sys, os, subprocess
import numpy as np
import pygame

NO_HUD = bool(os.environ.get("MARIO_NOHUD"))   # clips « propres » pour les shorts
from engine.levels import random_level
from engine.race import Race, Racer
from ai.policy import Policy
from train import VARIANTS, GEOM
from render.render_race import (_draw_world, _draw_ghost, _text,
                                SCALE, SCREEN_W, SCREEN_H, FPS, LABELS)

ORDER = ["courte", "moyenne", "longue", "longue_ennemis"]
BEST_SEED = {"courte": 1, "moyenne": 2, "longue": 2, "longue_ennemis": 2}


def _racers():
    rs = []
    for n in ORDER:
        v = VARIANTS[n]
        sk = dict(ahead=v["ahead"], see_enemies=v["see_enemies"], **GEOM)
        rs.append(Racer(n, Policy.load(f"runs/gen_champion_{n}_s{BEST_SEED[n]}.npz"), sk))
    return rs


def _run(seed):
    lv = random_level(seed)
    race = Race(lv, _racers())
    frames = race.run()
    res = {r.name: (r.won, r.reason, r.max_x / lv.flag_x) for r in race.racers}
    return lv, frames, res


def _pick(cands):
    best = None
    for s in cands:
        lv, frames, res = _run(s)
        deaths = sum(1 for n in res if res[n][1] in ("goomba", "koopa", "piranha"))
        sc = res["longue"][2] - res["courte"][2] + 0.3 * deaths + (1 if res["longue"][0] else 0)
        if best is None or sc > best[0]:
            best = (sc, s, lv, frames, res)
    return best[1], best[2], best[3], best[4]


def render(out, stride=2):
    seed, lv, frames, res = _pick(range(500000, 500020))
    print("seed", seed, "|", " ".join(
        f"{n}:{100*res[n][2]:.0f}%{'★' if res[n][0] else ''}({res[n][1] or 'vivant'})"
        for n in ORDER))

    pygame.init()
    surf = pygame.Surface((SCREEN_W, SCREEN_H))
    big = pygame.font.SysFont("Arial", 42, bold=True)
    small = pygame.font.SysFont("Arial", 20, bold=True)
    proc = subprocess.Popen(
        ["ffmpeg", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
         "-s", f"{SCREEN_W}x{SCREEN_H}", "-r", str(FPS), "-i", "-",
         "-pix_fmt", "yuv420p", "-vcodec", "libx264", "-crf", "20", out],
        stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    for i in range(0, len(frames), stride):
        racers, enemies = frames[i]
        alive_xs = [x for (_, x, _, a, _) in racers if a]
        leader = max(alive_xs) if alive_xs else max(x for (_, x, _, _, _) in racers)
        cam_x = max(0, min(leader * SCALE - SCREEN_W * 0.40,
                           lv.width_px * SCALE - SCREEN_W))

        _draw_world(surf, lv, cam_x, enemies, small)
        for (name, x, y, alive, won) in racers:
            _draw_ghost(surf, x, y, cam_x, name, alive)

        if not NO_HUD:
            _text(surf, "COURSE — niveau jamais vu", 24, 20, big)
            panel = pygame.Surface((340, 150), pygame.SRCALPHA)
            panel.fill((0, 0, 0, 130))
            surf.blit(panel, (20, 80))
            y0 = 90
            for (name, x, y, alive, won) in racers:
                col = tuple(VARIANTS[name]["color"])
                pygame.draw.rect(surf, col, (32, y0, 22, 22))
                pygame.draw.rect(surf, (0, 0, 0), (32, y0, 22, 22), 1)
                tag = "  - FINI !" if won else ("" if alive else "  - mort")
                _text(surf, LABELS[name] + tag, 62, y0 - 1, small,
                      (140, 140, 140) if (not alive and not won) else (255, 255, 255))
                y0 += 32
        proc.stdin.write(pygame.image.tostring(surf, "RGB"))

    for _ in range(FPS):
        proc.stdin.write(pygame.image.tostring(surf, "RGB"))
    proc.stdin.close(); proc.wait(); pygame.quit()
    print("écrit ->", out)


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "runs/shared_race.mp4"
    stride = int(sys.argv[2]) if len(sys.argv) > 2 else 2
    render(out, stride)
