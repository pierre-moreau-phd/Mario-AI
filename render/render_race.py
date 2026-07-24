"""Rendu multi-fantômes : les champions des 4 variantes rejouent le niveau,
superposés en fantômes colorés, une génération après l'autre. Le visuel
signature du concept (« laquelle va le plus loin »).

Sortie 16:9 (format long). Habillage placeholder (blocs) — les assets Kenney CC0
viendront à l'étape montage. Export MP4 via ffmpeg (frames rawvideo).

Usage : python -m render.render_race [gens] [out.mp4] [stride]
  gens = liste séparée par des virgules, ou "auto" (0 + paliers + 1re victoire).
"""
from __future__ import annotations
import sys, os, json, subprocess
import numpy as np
import pygame
from engine.game import Game, TILE, PLAYER_W, PLAYER_H, ENEMY_W, ENEMY_H
from engine.levels import level_1

SCALE = 3
SCREEN_W, SCREEN_H = 1280, 720
FPS = 30
RUNS = os.path.join(os.path.dirname(__file__), "..", "runs")

VARIANTS = ["courte", "moyenne", "longue", "longue_ennemis"]
LABELS = {
    "courte": "Vision courte",
    "moyenne": "Vision moyenne",
    "longue": "Vision longue",
    "longue_ennemis": "Vision longue + ennemis",
}

SKY = (92, 148, 214)
GROUND = (150, 92, 52)
GROUND_TOP = (108, 66, 36)
PIT = (34, 40, 58)
ENEMY_COLORS = {"goomba": (150, 75, 45), "koopa": (60, 175, 70),
                "shell": (28, 120, 50), "piranha": (210, 70, 95)}


def _load():
    metas, trajs = {}, {}
    for name in VARIANTS:
        with open(os.path.join(RUNS, f"meta_{name}.json")) as f:
            metas[name] = json.load(f)
        d = np.load(os.path.join(RUNS, f"traj_{name}.npz"))
        trajs[name] = {k: d[k] for k in d.files}
    return metas, trajs


def _enemy_frames(n_frames):
    """États déterministes des mobs de référence, frame par frame."""
    g = Game(level_1())
    frames = []
    for _ in range(n_frames):
        frames.append([(e.kind, e.x, e.y, e.w, e.h) for e in g.enemies
                       if e.alive and (e.kind != "piranha" or e.emerged)])
        g.tick_enemies()
    return frames


def _draw_world(surf, lv, cam_x, enemies, font):
    surf.fill(SKY)
    ts = TILE * SCALE
    c0 = max(0, int(cam_x // ts) - 1)
    c1 = min(lv.w, int((cam_x + SCREEN_W) // ts) + 2)
    ground_baseline = lv.ground_top * ts
    # fosses (là où il n'y a pas de sol, on assombrit sous la ligne de sol)
    for col in range(c0, c1):
        sx = col * ts - cam_x
        if not lv.is_solid(col, lv.ground_top):
            pygame.draw.rect(surf, PIT, (sx, ground_baseline, ts, SCREEN_H - ground_baseline))
    # blocs solides
    for col in range(c0, c1):
        sx = col * ts - cam_x
        for row in range(lv.h):
            if lv.solid[row, col]:
                sy = row * ts
                pygame.draw.rect(surf, GROUND, (sx, sy, ts, ts))
                pygame.draw.rect(surf, GROUND_TOP, (sx, sy, ts, 4))
    # drapeau
    fx = lv.flag_x * SCALE - cam_x
    if -20 < fx < SCREEN_W + 20:
        pygame.draw.rect(surf, (240, 240, 240), (fx, 3 * ts, 4, 8 * ts))
        pygame.draw.polygon(surf, (230, 60, 60),
                            [(fx + 4, 3 * ts), (fx + 4 + 34, 3 * ts + 14), (fx + 4, 3 * ts + 28)])
    # mobs
    for (kind, ex, ey, ew, eh) in enemies:
        pygame.draw.rect(surf, ENEMY_COLORS.get(kind, (70, 40, 30)),
                         (int(ex * SCALE - cam_x), int(ey * SCALE),
                          int(ew * SCALE), int(eh * SCALE)))


def _draw_ghost(surf, x, y, cam_x, color, active):
    w, h = PLAYER_W * SCALE, PLAYER_H * SCALE
    g = pygame.Surface((w, h), pygame.SRCALPHA)
    a = 230 if active else 70
    g.fill((*color, a))
    pygame.draw.rect(g, (255, 255, 255, a), (0, 0, w, h), 2)
    surf.blit(g, (int(x * SCALE - cam_x), int(y * SCALE)))


def _legend(surf, font):
    x0, y0 = 24, SCREEN_H - 34
    x = x0
    for name in VARIANTS:
        col = tuple(META[name]["color"])
        pygame.draw.rect(surf, col, (x, y0, 22, 22))
        pygame.draw.rect(surf, (0, 0, 0), (x, y0, 22, 22), 1)
        t = font.render(LABELS[name], True, (20, 20, 20))
        surf.blit(t, (x + 28, y0 + 2))
        x += 28 + t.get_width() + 26


def _text(surf, s, x, y, font, color=(255, 255, 255), shadow=True):
    if shadow:
        surf.blit(font.render(s, True, (0, 0, 0)), (x + 2, y + 2))
    surf.blit(font.render(s, True, color), (x, y))


def render(gens, out, stride=1, freeze=12):
    global META
    META, TRAJ = _load()
    lv = level_1()
    flag_x = lv.flag_x

    pygame.init()
    surf = pygame.Surface((SCREEN_W, SCREEN_H))
    big = pygame.font.SysFont("Arial", 46, bold=True)
    mid = pygame.font.SysFont("Arial", 26, bold=True)
    small = pygame.font.SysFont("Arial", 20, bold=True)

    proc = subprocess.Popen(
        ["ffmpeg", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
         "-s", f"{SCREEN_W}x{SCREEN_H}", "-r", str(FPS), "-i", "-",
         "-pix_fmt", "yuv420p", "-vcodec", "libx264", "-crf", "20", out],
        stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    record_x = 0.0
    for gen in gens:
        key = f"gen{gen:04d}"
        paths = {n: TRAJ[n][key] for n in VARIANTS if key in TRAJ[n]}
        if not paths:
            continue
        T = max(len(p) for p in paths.values())
        enemies = _enemy_frames(T + 2)

        for f in range(0, T, stride):
            # caméra = suit le meneur
            xs = [float(p[min(f, len(p) - 1)][0]) for p in paths.values()]
            leader = max(xs)
            record_x = max(record_x, leader)
            cam_x = max(0, min(leader * SCALE - SCREEN_W * 0.38,
                               lv.width_px * SCALE - SCREEN_W))

            _draw_world(surf, lv, cam_x, enemies[min(f, len(enemies) - 1)], small)
            # ligne de record
            rx = record_x * SCALE - cam_x
            if 0 < rx < SCREEN_W:
                pygame.draw.line(surf, (255, 230, 90), (rx, 0), (rx, SCREEN_H), 2)
                _text(surf, "record", rx + 4, 6, small, (255, 230, 90))
            # fantômes
            for name, p in paths.items():
                active = f < len(p) - 1
                x, y = p[min(f, len(p) - 1)]
                _draw_ghost(surf, x, y, cam_x, tuple(META[name]["color"]), active)
            # HUD
            _text(surf, f"Génération {gen}", 24, 20, big)
            pct = 100 * min(leader, flag_x) / flag_x
            _text(surf, f"{pct:4.0f}%", SCREEN_W - 120, 24, big, (255, 230, 90))
            _legend(surf, small)

            proc.stdin.write(pygame.image.tostring(surf, "RGB"))

        # petit gel de fin de génération
        for _ in range(freeze):
            proc.stdin.write(pygame.image.tostring(surf, "RGB"))

    proc.stdin.close()
    proc.wait()
    pygame.quit()
    print(f"écrit -> {out}")


def _auto_gens():
    """0 + quelques paliers + la 1re génération gagnante (toutes variantes)."""
    with open(os.path.join(RUNS, "summary.json")) as f:
        summ = json.load(f)
    wins = [s["first_win"] for s in summ.values() if s["first_win"] is not None]
    n = len(next(iter(summ.values()))["history"])
    gens = sorted(set([0, n // 8, n // 4, n // 2, (3 * n) // 4] +
                      ([min(wins)] if wins else [n - 1])))
    return [g for g in gens if g < n]


if __name__ == "__main__":
    arg = sys.argv[1] if len(sys.argv) > 1 else "auto"
    out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(RUNS, "race.mp4")
    stride = int(sys.argv[3]) if len(sys.argv) > 3 else 1
    gens = _auto_gens() if arg == "auto" else [int(x) for x in arg.split(",")]
    print("générations rendues :", gens)
    render(gens, out, stride=stride)
