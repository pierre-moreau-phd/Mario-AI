"""SHORT 9:16 (1080x1920) AVEC VOIX. Bande gameplay propre au centre, gros titre
en haut, sous-titres/stats en bas. Voix XTTS (runs/voice/s*.wav) + musique duckée.

Usage : python montage/build_short.py [out.mp4]
"""
from __future__ import annotations
import sys, os, subprocess
import numpy as np
import pygame

sys.path.insert(0, os.path.dirname(__file__))
from build_cut import _clip_frames, _build_audio, SR, FPS, COINS, V, INK  # noqa

W, H = 1080, 1920
BAND_W, BAND_H, BAND_Y = 1080, 608, 600
RUNS = os.path.join(os.path.dirname(__file__), "..", "runs")

pygame.init()
F_TITLE = pygame.font.SysFont("Arial", 72, bold=True)
F_MID = pygame.font.SysFont("Arial", 54, bold=True)
F_CAP = pygame.font.SysFont("Arial", 44, bold=True)
F_NUM = pygame.font.SysFont("Menlo", 62, bold=True)
F_SMALL = pygame.font.SysFont("Arial", 36, bold=True)


def _text(surf, s, font, cx, y, color=(255, 255, 255)):
    surf.blit(font.render(s, True, (0, 0, 0)), font.render(s, True, color).get_rect(center=(cx + 3, y + 3)))
    t = font.render(s, True, color)
    surf.blit(t, t.get_rect(center=(cx, y)))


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


def _band(surf, frame):
    b = pygame.image.frombuffer(frame.tobytes(), frame.shape[1::-1], "RGB")
    b = pygame.transform.smoothscale(b, (BAND_W, BAND_H))
    surf.blit(b, (0, BAND_Y))
    pygame.draw.rect(surf, (10, 14, 22), (0, BAND_Y - 4, W, 4))
    pygame.draw.rect(surf, (10, 14, 22), (0, BAND_Y + BAND_H, W, 4))


def _caption(surf, text, ytop):
    lines = _wrap(text, F_CAP, W - 120)
    for j, s in enumerate(lines):
        _text(surf, s, F_CAP, W // 2, ytop + j * 58)


def _ladder(surf, i, n, ytop):
    grow = min(1.0, i / (n * 0.5))
    for k, (lab, pct, col) in enumerate([("2 cases", 27, V["courte"]),
                                         ("5 cases", 44, V["moyenne"]),
                                         ("8 cases", 71, V["longue"])]):
        y = ytop + k * 130
        pygame.draw.circle(surf, col, (110, y), 30)
        _text(surf, lab, F_MID, 300, y, (240, 240, 240))
        pygame.draw.rect(surf, (40, 48, 64), (470, y - 32, 480, 64), border_radius=10)
        pygame.draw.rect(surf, col, (470, y - 32, int(480 * pct / 100 * grow), 64), border_radius=10)
        _text(surf, f"{int(pct * grow)}%", F_NUM, 1010, y, COINS)


def _wav_dur(name):
    import scipy.io.wavfile as wav
    sr, d = wav.read(os.path.join(RUNS, "voice", f"{name}.wav"))
    return len(d) / sr


def build(out):
    surf = pygame.Surface((W, H))
    race = _clip_frames(os.path.join(RUNS, "race_clean.mp4"))

    # (headline, bas, nom_voix)
    beats = [
        ("UNE SEULE FINIRA", "cap", "s1_hook"),
        ("La seule différence : la VUE", "cap", "s2_setup"),
        ("NIVEAUX JAMAIS VUS", "ladder", "s3_reveal"),
        ("LE PIÈGE", "twist", "s4_twist"),
        (None, "cta", "s5_cta"),
    ]

    frames, starts = [], []
    LEAD = 0.18
    for headline, bas, vname in beats:
        dur = _wav_dur(vname) + LEAD + 0.55
        n = int(dur * FPS)
        starts.append((vname, len(frames) + int(LEAD * FPS)))
        # texte du sous-titre courant
        cap_text = dict(s1_hook="Le 1er niveau de Mario. Une seule le finira.",
                        s2_setup="Deux cases, ou huit.")
        for i in range(n):
            if bas == "cta":
                surf.fill(INK)
                _text(surf, "L'intelligence,", F_MID, W // 2, 780)
                _text(surf, "ce n'est pas tout voir.", F_MID, W // 2, 850)
                _text(surf, "Voir ce qui compte.", F_TITLE, W // 2, 990, COINS)
                _text(surf, "Abonne-toi", F_MID, W // 2, 1180)
                tw = F_MID.size("Abonne-toi")[0]      # triangle « play » dessiné (pas d'emoji)
                tx = W // 2 - tw // 2 - 48
                pygame.draw.polygon(surf, COINS, [(tx, 1158), (tx, 1202), (tx + 36, 1180)])
                frames.append(pygame.image.tostring(surf, "RGB"))
                continue
            surf.fill(INK)
            _band(surf, race[i % len(race)])
            if headline:
                _text(surf, headline, F_TITLE, W // 2, 300,
                      (235, 90, 90) if bas == "twist" else (255, 255, 255))
            if bas == "cap":
                _caption(surf, cap_text.get(vname, ""), 1360)
            elif bas == "ladder":
                _ladder(surf, i, n, 1330)
            elif bas == "twist":
                if i > n * 0.35:
                    _text(surf, "71 %   →   43 %", F_TITLE, W // 2, 1380, (235, 90, 90))
                    _text(surf, "Trop voir, ça NUIT.", F_MID, W // 2, 1500, COINS)
            frames.append(pygame.image.tostring(surf, "RGB"))

    total_s = len(frames) / FPS
    audio = _build_audio(total_s, starts, True)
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
    print(f"écrit -> {out}  ({total_s:.1f}s, 9:16, voix)", flush=True)


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(RUNS, "short1.mp4")
    build(out)
