"""LONG (~10 min) SON PUR : la narration complète (voice_long.py) affichée en
sous-titres, calée sur un temps de lecture, + cartes d'actes/stats + clips +
musique. AUCUNE voix (mode « voir la structure/rythme »).

Usage : python montage/build_long.py [out.mp4]
"""
from __future__ import annotations
import sys, os, subprocess
import numpy as np
import pygame

sys.path.insert(0, os.path.dirname(__file__))
from build_cut import (W, H, FPS, INK, COINS, V, F_BIG, F_MID, F_CAP, F_NUM,
                       _clip_frames, _surf, _text, draw_ladder, draw_twist, _build_audio)
from voice_long import SEGMENTS

SEG = dict(SEGMENTS)
RUNS = os.path.join(os.path.dirname(__file__), "..", "runs")
WPS = 2.7                    # mots/seconde (rythme de lecture ≈ narration)


def wdur(t):
    return len(t.split()) / WPS + 1.0


def _wrap(text, font, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if font.size(t)[0] <= maxw:
            cur = t
        else:
            lines.append(cur); cur = w
    if cur:
        lines.append(cur)
    return lines


def _pages(text, font, maxw, per=2):
    lines = _wrap(text, font, maxw)
    return [lines[i:i + per] for i in range(0, len(lines), per)] or [[""]]


def _sub_bottom(surf, pages, i, n):
    pg = pages[min(len(pages) - 1, int(i / n * len(pages)))]
    h = 52 * len(pg) + 24
    bar = pygame.Surface((W, h), pygame.SRCALPHA); bar.fill((0, 0, 0, 160))
    surf.blit(bar, (0, H - h))
    for j, s in enumerate(pg):
        _text(surf, s, F_CAP, W // 2, H - h + 30 + j * 52)


def _sub_center(surf, pages, i, n):
    pg = pages[min(len(pages) - 1, int(i / n * len(pages)))]
    y = H // 2 - (len(pg) - 1) * 34
    for s in pg:
        _text(surf, s, F_MID, W // 2, y); y += 68


def build(out):
    surf = pygame.Surface((W, H))
    clips = {"nuee": _clip_frames(os.path.join(RUNS, "nuee.mp4")),
             "race": _clip_frames(os.path.join(RUNS, "shared_race.mp4")),
             "act1": _clip_frames(os.path.join(RUNS, "act1_learn.mp4"))}

    # beat = (kind, payload, texte_narration, durée)
    beats = [
        ("clip", "nuee", SEG["cold_open"], wdur(SEG["cold_open"])),
        ("title", ("ACTE 1", "Sur le niveau appris, la vision ne décide rien"), None, 2.8),
        ("narr", None, SEG["dispositif"], wdur(SEG["dispositif"])),
        ("clip", "act1", SEG["acte1_1"], wdur(SEG["acte1_1"])),
        ("clip", "act1", SEG["acte1_2"], wdur(SEG["acte1_2"])),
        ("title", ("ACTE 2", "L'inconnu change tout"), None, 2.8),
        ("narr", None, SEG["acte2_1"], wdur(SEG["acte2_1"])),
        ("clip", "nuee", SEG["acte2_2"], wdur(SEG["acte2_2"])),
        ("ladder", None, SEG["acte2_3"], max(wdur(SEG["acte2_3"]), 7.0)),
        ("clip", "race", "En vrai : la myope se jette sur le Goomba ; la clairvoyante file au drapeau.",
         wdur("En vrai la myope se jette sur le Goomba la clairvoyante file au drapeau") + 2),
        ("title", ("ACTE 3", "Mais trop voir nuit"), None, 2.8),
        ("narr", None, SEG["acte3_1"], wdur(SEG["acte3_1"])),
        ("twist", None, SEG["acte3_2"], max(wdur(SEG["acte3_2"]), 7.0)),
        ("outro", None, SEG["cloture"], wdur(SEG["cloture"])),
    ]

    frames = []
    maxw = W - 160
    for kind, payload, text, dur in beats:
        n = int(dur * FPS)
        pages = _pages(text, F_CAP, maxw) if (text and kind in ("clip", "ladder", "twist")) else None
        cpages = _pages(text, F_MID, maxw - 80) if (text and kind in ("narr", "outro")) else None
        for i in range(n):
            if kind == "clip":
                fr = clips[payload]
                surf.blit(_surf(fr[i % len(fr)]), (0, 0))
                if pages:
                    _sub_bottom(surf, pages, i, n)
            elif kind == "title":
                surf.fill(INK)
                _text(surf, payload[0], F_BIG, W // 2, H // 2 - 50, COINS)
                _text(surf, payload[1], F_MID, W // 2, H // 2 + 40)
            elif kind == "narr":
                surf.fill(INK)
                _sub_center(surf, cpages, i, n)
            elif kind == "ladder":
                draw_ladder(surf, i, n)
                if pages:
                    _sub_bottom(surf, pages, i, n)
            elif kind == "twist":
                draw_twist(surf, i, n)
                if pages:
                    _sub_bottom(surf, pages, i, n)
            elif kind == "outro":
                surf.fill(INK)
                _sub_center(surf, cpages, i, n)
                _text(surf, "👉 tout capter, ou apprendre à ignorer ?", F_CAP, W // 2, H - 70, COINS)
            frames.append(pygame.image.tostring(surf, "RGB"))

    total_s = len(frames) / FPS
    audio = _build_audio(total_s, [], False)         # musique seule (son pur)
    cmd = ["ffmpeg", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
           "-r", str(FPS), "-i", "-"]
    if audio:
        cmd += ["-i", audio]
    cmd += ["-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20"]
    if audio:
        cmd += ["-c:a", "aac", "-shortest"]
    cmd += [out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for fr in frames:
        p.stdin.write(fr)
    p.stdin.close(); p.wait()
    print(f"écrit -> {out}  ({total_s:.0f}s = {total_s/60:.1f} min, son pur)", flush=True)


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(RUNS, "long_v1.mp4")
    build(out)
