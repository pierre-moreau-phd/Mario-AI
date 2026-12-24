"""Cut de l'épisode. Deux modes :
  - son pur  : `python montage/build_cut.py runs/cut_v1.mp4`
  - avec voix : `python montage/build_cut.py runs/cut_v2.mp4 --voix`
Beats : hook nuée -> les chiffres -> la course (vraies collisions) -> twist -> chute.
Voix = wavs XTTS dans runs/voice/{beat}.wav (générés depuis montage/voice_cut.py).
Musique = studio.music (duckée sous la voix). Texte rendu en pygame. Sortie 16:9.
"""
from __future__ import annotations
import sys, os, subprocess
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

W, H, FPS, SR = 1280, 720, 30, 24000
RUNS = os.path.join(os.path.dirname(__file__), "..", "runs")
VOICE = os.path.join(RUNS, "voice")
SKY, INK, COINS = (92, 148, 214), (20, 26, 38), (242, 193, 78)
V = {"courte": (220, 60, 60), "moyenne": (60, 120, 230),
     "longue": (60, 200, 90), "ennemis": (235, 200, 50)}

pygame.init()
F_BIG = pygame.font.SysFont("Arial", 74, bold=True)
F_MID = pygame.font.SysFont("Arial", 46, bold=True)
F_CAP = pygame.font.SysFont("Arial", 34, bold=True)
F_NUM = pygame.font.SysFont("Menlo", 60, bold=True)


def _clip_frames(path, w=W, h=H):
    out = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "rawvideo",
                          "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    fsz = w * h * 3
    return [np.frombuffer(out[i * fsz:(i + 1) * fsz], np.uint8).reshape(h, w, 3)
            for i in range(len(out) // fsz)]


def _surf(rgb):
    s = pygame.image.frombuffer(rgb.tobytes(), rgb.shape[1::-1], "RGB")
    return pygame.transform.smoothscale(s, (W, H))


def _text(surf, s, font, cx, y, color=(255, 255, 255)):
    surf.blit(font.render(s, True, (0, 0, 0)), font.render(s, True, color).get_rect(center=(cx + 3, y + 3)))
    t = font.render(s, True, color)
    surf.blit(t, t.get_rect(center=(cx, y)))


def _caption(surf, lines):
    h = 52 * len(lines) + 24
    bar = pygame.Surface((W, h), pygame.SRCALPHA); bar.fill((0, 0, 0, 150))
    surf.blit(bar, (0, H - h))
    for i, s in enumerate(lines):
        _text(surf, s, F_CAP, W // 2, H - h + 30 + i * 52)


def draw_hook(surf, i, n, nuee):
    surf.blit(_surf(nuee[min(i, len(nuee) - 1)]), (0, 0))
    veil = pygame.Surface((W, H), pygame.SRCALPHA); veil.fill((10, 14, 22, 150)); surf.blit(veil, (0, 0))
    _text(surf, "4 IA. Un niveau JAMAIS VU.", F_MID, W // 2, H // 2 - 40)
    _text(surf, "Une seule finira.", F_BIG, W // 2, H // 2 + 40, COINS)


def draw_ladder(surf, i, n):
    surf.fill(INK)
    _text(surf, "Niveaux jamais vus : % réussis", F_MID, W // 2, 120)
    grow = min(1.0, i / (n * 0.55))
    for k, (lab, pct, col) in enumerate([("2 cases", 27, V["courte"]),
                                         ("5 cases", 44, V["moyenne"]),
                                         ("8 cases", 71, V["longue"])]):
        y = 250 + k * 110
        pygame.draw.circle(surf, col, (250, y), 24)
        _text(surf, lab, F_MID, 400, y, (235, 235, 235))
        pygame.draw.rect(surf, (40, 48, 64), (560, y - 26, 560, 52), border_radius=8)
        pygame.draw.rect(surf, col, (560, y - 26, int(560 * pct / 100 * grow), 52), border_radius=8)
        _text(surf, f"{int(pct * grow)}%", F_NUM, 1170, y, COINS)


def draw_twist(surf, i, n):
    surf.fill((30, 18, 20))
    _text(surf, "Et si on lui montre AUSSI les ennemis ?", F_MID, W // 2, 200)
    if i > n * 0.4:
        _text(surf, "71 %  →  43 %", F_BIG, W // 2, 360, (235, 90, 90))
        _text(surf, "Trop voir, ça NUIT.", F_MID, W // 2, 460, COINS)


def draw_outro(surf, i, n):
    surf.fill(INK)
    _text(surf, "L'intelligence, ce n'est pas tout voir.", F_MID, W // 2, H // 2 - 40)
    _text(surf, "C'est voir ce qui compte.", F_BIG, W // 2, H // 2 + 40, COINS)


def _wav_dur(name):
    import scipy.io.wavfile as wav
    sr, d = wav.read(os.path.join(VOICE, f"{name}.wav"))
    return len(d) / sr


def render(out, voiced):
    surf = pygame.Surface((W, H))
    nuee = _clip_frames(os.path.join(RUNS, "nuee.mp4"))
    race = _clip_frames(os.path.join(RUNS, "shared_race.mp4"))

    # (rendu_fn, nom_voix, durée_son_pur)
    beats = [
        (lambda i, n: draw_hook(surf, i, n, nuee), "hook", 2.2),
        (lambda i, n: (surf.blit(_surf(nuee[int(i / n * len(nuee))]), (0, 0)),
                       _caption(surf, ["Seule différence : jusqu'où chacune voit.",
                                       "rouge 2 cases · bleu 5 · vert 8"])), "setup", 9.0),
        (lambda i, n: draw_ladder(surf, i, n), "ladder", 4.0),
        (lambda i, n: (surf.blit(_surf(race[int(i / n * len(race))]), (0, 0)),
                       _caption(surf, ["La myope fonce dans l'ennemi.",
                                       "la clairvoyante file au drapeau."])), "race", 6.0),
        (lambda i, n: draw_twist(surf, i, n), "twist", 4.0),
        (lambda i, n: draw_outro(surf, i, n), "outro", 2.8),
    ]

    frames, starts = [], []          # frames RGB + (nom_voix, frame_debut)
    LEAD = 0.18
    for fn, vname, sp_dur in beats:
        dur = (_wav_dur(vname) + LEAD + 0.55) if voiced else sp_dur
        n = int(dur * FPS)
        starts.append((vname, len(frames) + int(LEAD * FPS)))
        for i in range(n):
            fn(i, n)
            frames.append(pygame.image.tostring(surf, "RGB"))
    total_s = len(frames) / FPS

    audio = _build_audio(total_s, starts, voiced)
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
    print(f"écrit -> {out}  ({total_s:.1f}s, voix={'oui' if voiced else 'non'}, audio={'oui' if audio else 'non'})", flush=True)


def _build_audio(total_s, starts, voiced):
    try:
        import scipy.io.wavfile as wav
    except Exception:
        return None
    N = int(total_s * SR) + SR
    voice = np.zeros(N, np.float32)
    if voiced:
        for vname, fstart in starts:
            sr, d = wav.read(os.path.join(VOICE, f"{vname}.wav"))
            d = d.astype(np.float32) / 32768.0
            if d.ndim > 1:
                d = d.mean(1)
            st = int(fstart / FPS * SR)
            voice[st:st + len(d)] += d[:max(0, N - st)]
    music = np.zeros(N, np.float32)
    if studio_music is not None:
        try:
            m = np.asarray(studio_music.make(total_s + 0.5, SR), np.float32)
            if m.ndim > 1:
                m = m.mean(1)
            m = m / (np.abs(m).max() + 1e-9)
            music[:len(m)] = m[:N]
        except Exception as e:
            print("musique indispo:", e, flush=True)
    # ducking : baisse la musique sous la voix
    env = np.abs(voice)
    win = int(0.06 * SR); k = np.ones(win) / win
    env = np.convolve(env, k, "same")
    env = env / (env.max() + 1e-9)
    gain = (0.10 if voiced else 0.55) * (1 - 0.8 * env)
    out = voice * 0.95 + music * gain
    out = np.clip(out / (np.abs(out).max() + 1e-9) * 0.9, -1, 1)
    path = os.path.join(RUNS, "_cut_audio.wav")
    wav.write(path, SR, (out * 32767).astype(np.int16))
    return path


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    voiced = "--voix" in sys.argv
    out = args[0] if args else os.path.join(RUNS, "cut_v2.mp4" if voiced else "cut_v1.mp4")
    render(out, voiced)
