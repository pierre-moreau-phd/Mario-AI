"""Fait jouer un modele PPO et capture la partie en MP4 (60 fps, vitesse reelle).

Usage : python -m rl.play runs/ppo/v1/best.zip --out runs/ppo/v1/best.mp4
"""
import argparse
import os
import subprocess
import warnings

warnings.filterwarnings("ignore")

import numpy as np
from stable_baselines3 import PPO
from stable_baselines3.common.vec_env import DummyVecEnv, VecFrameStack

from rl.env import SkipFrame, make_env

SCALE = 3


def find_skip(env):
    while env is not None:
        if isinstance(env, SkipFrame):
            return env
        env = getattr(env, "env", None)
    raise RuntimeError("SkipFrame introuvable")


def play(model_path, out_path, seed=0, deterministic=True, max_steps=4000):
    """Joue une partie et la filme.

    NB : l'emulateur NES est deterministe, donc la seule source de variation
    entre deux parties est l'echantillonnage de la politique. PPO.load restaure
    la graine enregistree a l'entrainement -> il FAUT la reforcer par partie,
    sinon les N evaluations rejouent toutes la meme trajectoire.
    """
    frames = []
    base = make_env(seed=seed, render_mode="rgb_array")
    # .copy() indispensable : nes_py reecrit le MEME buffer a chaque frame,
    # sans copie on n'empile que des references vers une seule image.
    find_skip(base).frame_hook = lambda f: frames.append(f.copy())

    venv = VecFrameStack(DummyVecEnv([lambda: base]), n_stack=4)
    model = PPO.load(model_path, device="cpu")
    if not deterministic:
        model.set_random_seed(seed)

    obs = venv.reset()
    best_x, flag, steps = 0, False, 0
    for _ in range(max_steps):
        action, _ = model.predict(obs, deterministic=deterministic)
        obs, _, dones, infos = venv.step(action)
        steps += 1
        info = infos[0]
        best_x = max(best_x, int(info.get("x_pos_max", 0)))
        if info.get("flag_get"):
            flag = True
        if dones[0]:
            break
    venv.close()

    h, w, _ = frames[0].shape
    cmd = [
        "ffmpeg", "-y", "-loglevel", "error",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", "60",
        "-i", "-",
        "-vf", f"scale={w * SCALE}:{h * SCALE}:flags=neighbor",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", out_path,
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for f in frames:
        proc.stdin.write(np.ascontiguousarray(f, dtype=np.uint8).tobytes())
    proc.stdin.close()
    proc.wait()
    return {"x_max": best_x, "flag": flag, "steps": steps, "frames": len(frames), "out": out_path}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("model")
    p.add_argument("--out", default=None)
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--stochastic", action="store_true")
    args = p.parse_args()
    out = args.out or os.path.splitext(args.model)[0] + ".mp4"
    res = play(args.model, out, seed=args.seed, deterministic=not args.stochastic)
    print(f"x_max={res['x_max']} drapeau={res['flag']} frames={res['frames']} -> {res['out']}")


if __name__ == "__main__":
    main()
