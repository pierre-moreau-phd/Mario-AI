"""Wrapper minimal autour de gym-super-mario-bros (vraie ROM) : création d'env,
rollout d'un agent, capture des frames du VRAI jeu.

L'observation (grille de tuiles RAM façon MarI/O) sera branchée via `obs_fn`.
Actions = SIMPLE_MOVEMENT (7) : [NOOP, →, →A, →B, →AB, A, ←].
"""
from __future__ import annotations
import numpy as np
import gym_super_mario_bros
from nes_py.wrappers import JoypadSpace
from gym_super_mario_bros.actions import SIMPLE_MOVEMENT


def make_env(world=1, stage=1):
    env = gym_super_mario_bros.make(f"SuperMarioBros-{world}-{stage}-v0")
    return JoypadSpace(env, SIMPLE_MOVEMENT)


def _reset(env):
    r = env.reset()
    return r[0] if isinstance(r, tuple) else r


def _step(env, a):
    s = env.step(int(a))
    if len(s) == 5:
        obs, rew, term, trunc, info = s
        return obs, rew, (term or trunc), info
    obs, rew, done, info = s
    return obs, rew, done, info


def rollout(act_fn, env=None, world=1, stage=1, max_decisions=600, skip=4,
            capture=False, stall=60):
    """act_fn(obs, info, ram) -> action (0..6). Chaque décision est tenue `skip`
    frames (standard Mario, accélère). Renvoie dict(x_max, flag, decisions, [frames])."""
    own = env is None
    if own:
        env = make_env(world, stage)
    obs = _reset(env)
    frames, info = [], {}
    x_max, s, d = 0, 0, 0
    score_max, pw_max = 0, 0
    for d in range(max_decisions):
        ram = env.unwrapped.ram
        a = act_fn(obs, info, ram)
        done = False
        for _ in range(skip):
            if capture:
                frames.append(np.asarray(obs, dtype=np.uint8).copy())
            obs, rew, done, info = _step(env, a)
            if done or info.get("flag_get"):
                break
        x = info.get("x_pos", 0)
        if x > x_max:
            x_max, s = x, 0
        else:
            s += 1
        score_max = max(score_max, int(info.get("score", 0)))   # kills + pièces
        pw_max = max(pw_max, int(info.get("powerup_level", 0)))  # champignon/fleur
        if done or info.get("flag_get") or s > stall:
            break
    if own:
        env.close()
    res = dict(x_max=int(x_max), flag=bool(info.get("flag_get", False)),
               score=score_max, powerup=pw_max, decisions=d)
    if capture:
        res["frames"] = frames
    return res
