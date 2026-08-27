"""Rejoue tous les checkpoints d'un run : stats + un clip par etape.

C'est la matiere de la video : on voit l'IA passer de "meurt sur le premier
Goomba" a "finit le niveau". Chaque checkpoint est evalue sur plusieurs graines
pour que le chiffre affiche soit une moyenne, pas un coup de chance.

Usage : python -m rl.arc runs/ppo/v1 --episodes 5
"""
import argparse
import glob
import json
import os
import re
import warnings

warnings.filterwarnings("ignore")

import numpy as np

from rl.play import play


def ckpt_steps(path):
    m = re.search(r"_(\d+)_steps", os.path.basename(path))
    return int(m.group(1)) if m else 0


def main():
    p = argparse.ArgumentParser()
    p.add_argument("run_dir")
    p.add_argument("--episodes", type=int, default=5, help="evaluations par checkpoint")
    p.add_argument("--out", default=None)
    args = p.parse_args()

    out_dir = args.out or os.path.join(args.run_dir, "arc")
    os.makedirs(out_dir, exist_ok=True)

    ckpts = sorted(glob.glob(os.path.join(args.run_dir, "ckpt_*_steps.zip")), key=ckpt_steps)
    for extra in ("first_flag.zip", "best.zip", "final.zip"):
        f = os.path.join(args.run_dir, extra)
        if os.path.exists(f):
            ckpts.append(f)

    rows = []
    for c in ckpts:
        name = os.path.splitext(os.path.basename(c))[0]
        xs, flags, best = [], 0, None
        for ep in range(args.episodes):
            tmp = os.path.join(out_dir, f"_{name}_s{ep}.mp4")
            r = play(c, tmp, seed=ep, deterministic=False)
            xs.append(r["x_max"])
            flags += int(r["flag"])
            if best is None or r["x_max"] > best[0]:
                best = (r["x_max"], tmp)
        # on ne garde que le meilleur episode comme clip
        keep = os.path.join(out_dir, f"{name}.mp4")
        os.replace(best[1], keep)
        for junk in glob.glob(os.path.join(out_dir, f"_{name}_s*.mp4")):
            os.remove(junk)
        row = {
            "checkpoint": name,
            "steps": ckpt_steps(c),
            "x_moyen": float(np.mean(xs)),
            "x_max": int(np.max(xs)),
            "drapeaux": flags,
            "episodes": args.episodes,
            "clip": keep,
        }
        rows.append(row)
        print(
            f"{name:>24} | x moyen {row['x_moyen']:7.0f} | x max {row['x_max']:>5} "
            f"| drapeaux {flags}/{args.episodes}",
            flush=True,
        )

    with open(os.path.join(out_dir, "arc.json"), "w") as f:
        json.dump(rows, f, indent=2)
    print(f"\n-> {os.path.join(out_dir, 'arc.json')}")


if __name__ == "__main__":
    main()
