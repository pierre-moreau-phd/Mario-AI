"""Premier cut SANS VOIX (son pur : musique + gros texte), pour voir le montage.
Enchaîne : hook nuée -> les chiffres -> la course (vraies collisions) -> le twist.
Sortie 16:9. Musique = studio.music (libre de droits). Texte rendu en pygame.

Usage : python montage/build_cut.py [out.mp4]
"""
from __future__ import annotations
import sys, os, subprocess
import numpy as np
import pygame

sys.path.insert(0, os.path.expanduser("~/Projets/tiktok-ia-playbook"))
try:
    from studio import music as studio_music
except Exception:
    studio_music = None

W, H, FPS = 1280, 720, 30
RUNS = os.path.join(os.path.dirname(__file__), "..", "runs")
SKY = (92, 148, 214)
INK = (20, 26, 38)
COINS = (242, 193, 78)
V = {"courte": (220, 60, 60), "moyenne": (60, 120, 230),
     "longue": (60, 200, 90), "ennemis": (235, 200, 50)}

pygame.init()
F_BIG = pygame.font.SysFont("Arial", 74, bold=True)
F_MID = pygame.font.SysFont("Arial", 46, bold=True)
F_CAP = pygame.font.SysFont("Arial", 34, bold=True)
F_NUM = pygame.font.SysFont("Menlo", 60, bold=True)


def _clip_frames(path, w=W, h=H):
    """Décode un mp4 en frames RGB via ffmpeg (pas de dépendance imageio-vidéo)."""
    out = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", path, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
        capture_output=True).stdout
    fsz = w * h * 3
    return [np.frombuffer(out[i * fsz:(i + 1) * fsz], np.uint8).reshape(h, w, 3)
            for i in range(len(out) // fsz)]


def _surf_from(rgb):
    s = pygame.image.frombuffer(rgb.tobytes(), rgb.shape[1::-1], "RGB")
    return pygame.transform.smoothscale(s, (W, H))


def _text(surf, s, font, cx, y, color=(255, 255, 255), shadow=True):
    t = font.render(s, True, color)
    r = t.get_rect(center=(cx, y))
    if shadow:
        sh = font.render(s, True, (0, 0, 0))
        surf.blit(sh, sh.get_rect(center=(cx + 3, y + 3)))
    surf.blit(t, r)
    return r


def _caption_bar(surf, lines):
    h = 52 * len(lines) + 24
    bar = pygame.Surface((W, h), pygame.SRCALPHA)
    bar.fill((0, 0, 0, 150))
    surf.blit(bar, (0, H - h))
    for i, s in enumerate(lines):
        _text(surf, s, F_CAP, W // 2, H - h + 30 + i * 52)


def render(out):
    surf = pygame.Surface((W, H))
    nuee = _clip_frames(os.path.join(RUNS, "nuee.mp4"))
    race = _clip_frames(os.path.join(RUNS, "shared_race.mp4"))

    frames_out = []   # on accumule les frames (RGB bytes) puis ffmpeg

    def hold(draw, dur):
        for i in range(int(dur * FPS)):
            draw(i, int(dur * FPS))
            frames_out.append(pygame.image.tostring(surf, "RGB"))

    def clip(frames, dur, caption):
        n = int(dur * FPS)
        for i in range(n):
            surf.blit(_surf_from(frames[int(i / n * len(frames))]), (0, 0))
            _caption_bar(surf, caption)
            frames_out.append(pygame.image.tostring(surf, "RGB"))

    # 1) HOOK
    def hook(i, n):
        surf.blit(_surf_from(nuee[min(i, len(nuee) - 1)]), (0, 0))
        veil = pygame.Surface((W, H), pygame.SRCALPHA); veil.fill((10, 14, 22, 150))
        surf.blit(veil, (0, 0))
        _text(surf, "4 IA. Un niveau JAMAIS VU.", F_MID, W // 2, H // 2 - 40)
        _text(surf, "Une seule finira.", F_BIG, W // 2, H // 2 + 40, COINS)
    hold(hook, 2.2)

    # 2) NUÉE
    clip(nuee, 9.0, ["Seule différence : jusqu'où chacune voit.",
                     "rouge 2 cases · bleu 5 · vert 8"])

    # 3) LES CHIFFRES
    def ladder(i, n):
        surf.fill(INK)
        _text(surf, "Niveaux jamais vus : % réussis", F_MID, W // 2, 120)
        rows = [("2 cases", 27, V["courte"]), ("5 cases", 44, V["moyenne"]),
                ("8 cases", 71, V["longue"])]
        grow = min(1.0, i / (n * 0.6))
        for k, (lab, pct, col) in enumerate(rows):
            y = 250 + k * 110
            pygame.draw.circle(surf, col, (250, y), 24)
            _text(surf, lab, F_MID, 400, y, (235, 235, 235), shadow=False)
            bw = int(560 * (pct / 100) * grow)
            pygame.draw.rect(surf, (40, 48, 64), (560, y - 26, 560, 52), border_radius=8)
            pygame.draw.rect(surf, col, (560, y - 26, bw, 52), border_radius=8)
            _text(surf, f"{int(pct*grow)}%", F_NUM, 1170, y, COINS, shadow=False)
    hold(ladder, 4.0)

    # 4) LA COURSE (vraies collisions)
    clip(race, 6.0, ["En vrai : la myope se mange le Goomba.",
                     "la clairvoyante file jusqu'au drapeau."])

    # 5) LE TWIST
    def twist(i, n):
        surf.fill((30, 18, 20))
        _text(surf, "Et si on lui montre AUSSI les ennemis ?", F_MID, W // 2, 200)
        show = i > n * 0.4
        if show:
            _text(surf, "71 %  →  43 %", F_BIG, W // 2, 360, (235, 90, 90))
            _text(surf, "Trop voir, ça NUIT.", F_MID, W // 2, 460, COINS)
    hold(twist, 4.0)

    # 6) OUTRO
    def outro(i, n):
        surf.fill(INK)
        _text(surf, "L'intelligence, ce n'est pas tout voir.", F_MID, W // 2, H // 2 - 40)
        _text(surf, "C'est voir ce qui compte.", F_BIG, W // 2, H // 2 + 40, COINS)
    hold(outro, 2.8)

    total_s = len(frames_out) / FPS
    # --- audio : musique studio (sinon silence) ---
    audio_path = os.path.join(RUNS, "_cut_music.wav")
    have_audio = False
    if studio_music is not None:
        try:
            import scipy.io.wavfile as wav
            sr = 44100
            m = np.asarray(studio_music.make(total_s + 0.5, sr), dtype=np.float32)
            if m.ndim > 1:
                m = m.mean(axis=1)
            m = np.clip(m / (np.abs(m).max() + 1e-9) * 0.7, -1, 1)
            wav.write(audio_path, sr, (m * 32767).astype(np.int16))
            have_audio = True
        except Exception as e:
            print("musique indisponible:", e, flush=True)

    cmd = ["ffmpeg", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-"]
    if have_audio:
        cmd += ["-i", audio_path]
    cmd += ["-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20"]
    if have_audio:
        cmd += ["-c:a", "aac", "-shortest"]
    cmd += [out]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE,
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for fr in frames_out:
        proc.stdin.write(fr)
    proc.stdin.close(); proc.wait()
    print(f"écrit -> {out}  ({total_s:.1f}s, audio={'oui' if have_audio else 'non'})", flush=True)


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(RUNS, "cut_v1.mp4")
    render(out)
