"""Entrainement PPO sur le vrai Super Mario Bros 1-1.

Remplace la neuroevolution maison (plafonnait a 64 % du niveau).
Usage : python -m rl.train --steps 3000000 --envs 12
"""
import argparse
import warnings

warnings.filterwarnings("ignore")

import os
import time

import numpy as np
from stable_baselines3 import PPO
from stable_baselines3.common.callbacks import BaseCallback, CheckpointCallback
from stable_baselines3.common.monitor import Monitor
from stable_baselines3.common.vec_env import SubprocVecEnv, VecFrameStack

from rl.env import make_env

RUNS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "runs", "ppo")


def env_fn(rank, seed):
    def _init():
        env = make_env(seed=seed + rank)
        return Monitor(env, info_keywords=("x_pos_max", "flag_get"))

    return _init


class Progress(BaseCallback):
    """Suit la distance parcourue et sauve des le premier drapeau atteint."""

    def __init__(self, out_dir, verbose=0):
        super().__init__(verbose)
        self.out_dir = out_dir
        self.best_x = 0
        self.flags = 0
        self.episodes = 0
        self.t0 = time.time()
        self.recent = []

    def _on_step(self):
        for info in self.locals.get("infos", []):
            ep = info.get("episode")
            if ep is None:
                continue
            self.episodes += 1
            x = int(info.get("x_pos_max", 0))
            self.recent.append(x)
            if info.get("flag_get"):
                self.flags += 1
                if self.flags == 1:
                    self.model.save(os.path.join(self.out_dir, "first_flag"))
                    print(f"*** DRAPEAU (episode {self.episodes}, {self.num_timesteps} steps) ***", flush=True)
            if x > self.best_x:
                self.best_x = x
                self.model.save(os.path.join(self.out_dir, "best"))
        if self.episodes and self.n_calls % 500 == 0 and self.recent:
            win = self.recent[-50:]
            fps = self.num_timesteps / max(1e-9, time.time() - self.t0)
            print(
                f"{self.num_timesteps:>9} steps | ep {self.episodes:>5} | "
                f"x moyen {np.mean(win):7.0f} | x max {self.best_x:>5} | "
                f"drapeaux {self.flags:>3} | {fps:5.0f} fps",
                flush=True,
            )
        return True


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--steps", type=int, default=3_000_000)
    p.add_argument("--envs", type=int, default=12)
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--device", default="cpu")
    p.add_argument("--name", default="run1")
    p.add_argument("--resume", default=None, help="chemin d'un .zip a reprendre")
    args = p.parse_args()

    out_dir = os.path.join(RUNS, args.name)
    os.makedirs(out_dir, exist_ok=True)

    venv = SubprocVecEnv([env_fn(i, args.seed) for i in range(args.envs)], start_method="spawn")
    venv = VecFrameStack(venv, n_stack=4)

    if args.resume:
        model = PPO.load(args.resume, env=venv, device=args.device)
        print(f"reprise depuis {args.resume}", flush=True)
    else:
        model = PPO(
            "CnnPolicy",
            venv,
            learning_rate=1e-4,
            n_steps=512,
            batch_size=512,
            n_epochs=10,
            gamma=0.9,
            gae_lambda=0.95,
            clip_range=0.2,
            ent_coef=0.01,
            vf_coef=0.5,
            max_grad_norm=0.5,
            seed=args.seed,
            device=args.device,
            verbose=0,
        )

    cbs = [
        Progress(out_dir),
        CheckpointCallback(save_freq=max(1, 100_000 // args.envs), save_path=out_dir, name_prefix="ckpt"),
    ]
    model.learn(total_timesteps=args.steps, callback=cbs, progress_bar=False)
    model.save(os.path.join(out_dir, "final"))
    venv.close()


if __name__ == "__main__":
    main()
