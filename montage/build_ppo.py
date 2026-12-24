"""SHORT 9:16 « une IA apprend a finir Mario » — SANS VOIX (texte + musique).

Source = les clips d'arc PPO (runs/ppo/v1/arc/*.mp4) et leurs chiffres mesures
(arc.json). Recit : elle bloque -> elle passe -> elle rechute -> elle maitrise.

Les frames sont ecrites au fil de l'eau dans ffmpeg : accumuler 40 s de
1080x1920 en RAM ferait ~8 Go.

Usage : python montage/build_ppo.py [out.mp4]
"""
from __future__ import annotations

import json
import os
import subprocess
import sys

import numpy as np
import pygame

# Musique : bibliothèque `studio` facultative (variable STUDIO_PATH, sinon dossier voisin
# ../tiktok-ia-playbook). Sans elle, le montage se fait sans musique.
sys.path.insert(0, os.environ.get("STUDIO_PATH", os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "..", "..", "tiktok-ia-playbook")))
try:
    from studio import music as studio_music
except Exception:
    studio_music = None

W, H, FPS, SR = 1080, 1920, 30, 24000
INK, COINS = (20, 26, 38), (242, 193, 78)
RED, GREEN, GREY = (235, 90, 90), (60, 200, 90), (70, 80, 98)
FLAG_X = 3161

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ARC = os.path.join(ROOT, "runs", "ppo", "v1", "arc")

# bande gameplay : le NES est en 256x240, on garde le ratio exact
BAND_W = 1080
BAND_H = int(BAND_W * 720 / 768)
BAND_Y = 520

pygame.init()
F_TITLE = pygame.font.SysFont("Arial", 78, bold=True)
F_SUB = pygame.font.SysFont("Arial", 46, bold=True)
F_STAT = pygame.font.SysFont("Arial", 40, bold=True)
F_NUM = pygame.font.SysFont("Menlo", 58, bold=True)


def text(surf, s, font, cx, y, color=(255, 255, 255)):
    """Texte centre avec ombre portee (lisible sur n'importe quel fond)."""
    sh = font.render(s, True, (0, 0, 0))
    surf.blit(sh, sh.get_rect(center=(cx + 3, y + 3)))
    t = font.render(s, True, color)
    surf.blit(t, t.get_rect(center=(cx, y)))


def clip_duration(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                          "-of", "csv=p=0", path], capture_output=True, text=True).stdout
    return float(out.strip())


def load_segment(clip, start=0.0, dur=None, speed=1.0, tail=False):
    """Decode un segment d'un clip a 30 fps (et accelere si speed > 1).

    tail=True : prend les dernieres secondes -> on tombe sur la mort (ou sur le
    drapeau), pas sur un moment quelconque du parcours.
    """
    path = os.path.join(ARC, clip)
    if tail and dur:
        start = max(0.0, clip_duration(path) - dur * speed)
    vf = f"setpts=PTS/{speed},fps={FPS}" if speed != 1.0 else f"fps={FPS}"
    cmd = ["ffmpeg", "-v", "error"]
    if start:
        cmd += ["-ss", str(start)]
    cmd += ["-i", path]
    if dur:
        cmd += ["-t", str(dur * speed)]
    cmd += ["-vf", vf, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    raw = subprocess.run(cmd, capture_output=True).stdout
    fsz = 768 * 720 * 3
    return [np.frombuffer(raw[i * fsz:(i + 1) * fsz], np.uint8).reshape(720, 768, 3)
            for i in range(len(raw) // fsz)]


def draw_band(surf, frame):
    img = pygame.image.frombuffer(frame.tobytes(), frame.shape[1::-1], "RGB")
    img = pygame.transform.smoothscale(img, (BAND_W, BAND_H))
    surf.blit(img, (0, BAND_Y))


def draw_bar(surf, x_val, grow, label, color):
    """Barre de progression dans le niveau (0 -> drapeau)."""
    bx, by, bw, bh = 100, 1650, 880, 56
    pygame.draw.rect(surf, (40, 48, 64), (bx, by, bw, bh), border_radius=12)
    frac = min(1.0, x_val / FLAG_X) * grow
    if frac > 0:
        pygame.draw.rect(surf, color, (bx, by, int(bw * frac), bh), border_radius=12)
    # marqueur du drapeau
    pygame.draw.rect(surf, COINS, (bx + bw - 6, by - 14, 6, bh + 28))
    text(surf, label, F_STAT, W // 2, 1590)
    text(surf, f"{int(x_val * grow / FLAG_X * 100)} % du niveau en moyenne", F_NUM, W // 2, 1780, COINS)


def beats():
    """(clip, start, duree_ecran, vitesse, titre, sous-titre, x mesure, couleur, stat)"""
    return [
        dict(clip="ckpt_199992_steps.mp4", fade=True, hold=0.6, dur=5.0, speed=1.0, tail=True,
             title="ELLE MEURT ICI", sub="presque toujours au même endroit",
             x=934, color=RED, label="1 600 parties jouées"),
        dict(clip="hasard.mp4", fade=True, hold=0.6, dur=5.5, speed=1.0, tail=True,
             title="UNE IA APPREND MARIO", sub="une seule consigne : avancer",
             note="rien pour tuer un ennemi, rien pour un power-up",
             x=683, color=RED, label="partie 1 : elle tâtonne"),
        dict(clip=["ckpt_99996_steps.mp4", "ckpt_199992_steps.mp4",
                   "ckpt_299988_steps.mp4", "ckpt_399984_steps.mp4"],
             fade=True, hold=0.6, dur=7.0, speed=1.0, tail=True,
             title="LE MUR", sub="6 réussites en 3 300 parties",
             x=962, color=RED, label="3 300 parties jouées"),
        dict(clip="ckpt_499980_steps.mp4", fade=True, hold=0.6, dur=5.5, speed=1.0, tail=True,
             title="ELLE PASSE", sub="mais elle cale plus loin",
             x=1967, color=COINS, label="3 800 parties jouées"),
        dict(clip="ckpt_599976_steps.mp4", hold=1.2, dur=5.5, speed=1.0, tail=True,
             title="ELLE TOUCHE LE DRAPEAU", sub="1 partie sur 5",
             x=2143, color=COINS, label="4 200 parties jouées"),
        dict(clip="ckpt_699972_steps.mp4", hold=1.2, dur=5.0, speed=1.0, tail=True,
             title="PUIS TOUT S'ENCHAÎNE", sub="5 parties sur 5",
             x=FLAG_X, color=GREEN, label="4 700 parties jouées"),
        dict(clip="rechute.mp4", fade=True, hold=0.6, dur=5.0, speed=1.0, tail=True,
             title="ELLE RÉGRESSE", sub="2 parties sur 5 échouent",
             x=2696, color=RED, label="5 000 parties jouées"),
        dict(clip="ckpt_1299948_steps.mp4", dur=13.0, speed=18.0 / 13.0, tail=True, hold=1.2,
             title="LE NIVEAU EN ENTIER", sub="18 secondes, du début au drapeau",
             note="elle écrase les ennemis sans y être récompensée",
             x=FLAG_X, color=GREEN, label="6 900 parties jouées"),
    ]


def render(out):
    tmp_video = os.path.join(ROOT, "runs", "_ppo_video.mp4")
    proc = subprocess.Popen(
        ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
         "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
         "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "19", tmp_video],
        stdin=subprocess.PIPE,
    )
    surf = pygame.Surface((W, H))
    total = 0

    for b in beats():
        clips = b["clip"] if isinstance(b["clip"], list) else [b["clip"]]
        if len(clips) > 1:
            # rafale : la fin de chaque partie, bout a bout (le mur, encore et encore)
            part = b["dur"] / len(clips)
            frames = []
            for c in clips:
                seg = load_segment(c, 0.0, part, b["speed"], True)
                k = max(1, int(part * FPS))
                frames.extend(seg[-k:] if len(seg) > k else seg)
        else:
            frames = load_segment(clips[0], b.get("start", 0.0), b["dur"], b["speed"], b.get("tail", False))
        n = max(1, int(b["dur"] * FPS))
        # ffmpeg -ss cale sur une image-cle anterieure : le segment peut contenir
        # PLUS d'images que le beat. Garder les DERNIERES, sinon on coupe juste
        # avant l'evenement qu'on annonce (la mort, le drapeau).
        if len(frames) > n:
            frames = frames[-n:] if b.get("tail") else frames[:n]
        hold = int(b.get("hold", 0.0) * FPS)  # arret sur image pour voir l'evenement
        for i in range(n + hold):
            surf.fill(INK)
            draw_band(surf, frames[min(i, len(frames) - 1)])
            # L'emulateur coupe l'episode a l'instant du contact, AVANT l'animation
            # de mort : figer tel quel donne l'illusion que Mario traverse le mob.
            # -> sur un echec, on fond au noir pendant l'arret sur image.
            if b.get("fade") and i >= n and hold:
                a = int(200 * (i - n + 1) / hold)
                veil = pygame.Surface((BAND_W, BAND_H), pygame.SRCALPHA)
                veil.fill((0, 0, 0, a))
                surf.blit(veil, (0, BAND_Y))
            text(surf, b["title"], F_TITLE, W // 2, 300, b["color"])
            text(surf, b["sub"], F_SUB, W // 2, 390)
            if b.get("note"):
                text(surf, b["note"], F_STAT, W // 2, 458, (190, 200, 215))
            draw_bar(surf, b["x"], min(1.0, (i + 1) / (n * 0.22)), b["label"], b["color"])
            proc.stdin.write(pygame.image.tostring(surf, "RGB"))
            total += 1
        del frames

    # carte de fin : question directe (nos videos font 0 commentaire,
    # la parade documentee dans studio/STRATEGY.md = finir sur une question)
    for i in range(int(2.5 * FPS)):
        surf.fill(INK)
        text(surf, "Elle a fini Mario.", F_SUB, W // 2, 850)
        text(surf, "Quel jeu je lui fais", F_TITLE, W // 2, 990, COINS)
        text(surf, "apprendre ensuite ?", F_TITLE, W // 2, 1070, COINS)
        text(surf, "Abonne-toi", F_SUB, W // 2, 1280)
        tw = F_SUB.size("Abonne-toi")[0]
        tx = W // 2 - tw // 2 - 44
        pygame.draw.polygon(surf, COINS, [(tx, 1258), (tx, 1302), (tx + 34, 1280)])
        proc.stdin.write(pygame.image.tostring(surf, "RGB"))
        total += 1

    proc.stdin.close()
    proc.wait()

    dur_s = total / FPS
    audio = build_music(dur_s)
    if audio:
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", tmp_video, "-i", audio,
                        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", out], check=True)
    else:
        os.replace(tmp_video, out)
    print(f"{out}  {dur_s:.1f} s  ({total} frames)")


def build_music(dur_s):
    if studio_music is None:
        print("studio.music indisponible -> video muette", flush=True)
        return None
    try:
        import scipy.io.wavfile as wav

        m = np.asarray(studio_music.make(dur_s + 0.5, SR), np.float32)
        if m.ndim > 1:
            m = m.mean(1)
        m = m / (np.abs(m).max() + 1e-9) * 0.55
        path = os.path.join(ROOT, "runs", "_ppo_audio.wav")
        wav.write(path, SR, (m * 32767).astype(np.int16))
        return path
    except Exception as e:
        print("musique indispo:", e, flush=True)
        return None


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    render(args[0] if args else os.path.join(ROOT, "runs", "mario_ppo_short.mp4"))
