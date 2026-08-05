"""Neuroévolution sur le VRAI Mario 1-1 (émulateur). Observation = grille de
tuiles RAM centrée sur Mario ; action = argmax du réseau sur les 7 commandes.
Fitness = distance atteinte (+ bonus drapeau). But : voir l'IA APPRENDRE
(gén 0 échoue → s'améliore → finit) — l'arc qui manquait au Mario maison.

Usage : python -m emu.train_mario [pop] [gen]
"""
from __future__ import annotations
import sys
import numpy as np
from ai.policy import Policy
from ai.evolve import EvoCfg, evolve
from emu.marioenv import make_env, rollout
from emu.obs import observe, obs_size

SENSE = dict(ahead=8, back=2, up=5, down=4, see_enemies=True)
N_HID, N_ACT = 16, 7
MAX_DEC, SKIP = 500, 4


def act_of(policy):
    def f(obs, info, ram):
        return int(np.argmax(policy.forward(observe(ram, **SENSE))))
    return f


def evaluate(policy, env):
    r = rollout(act_of(policy), env=env, max_decisions=MAX_DEC, skip=SKIP)
    return r["x_max"] + (5000 if r["flag"] else 0), r


def main():
    pop = int(sys.argv[1]) if len(sys.argv) > 1 else 24
    gen = int(sys.argv[2]) if len(sys.argv) > 2 else 20
    rng = np.random.default_rng(0)
    n_in = obs_size(**SENSE)
    env = make_env(1, 1)
    print(f"n_in={n_in} hid={N_HID} act={N_ACT} | pop={pop} gen={gen}", flush=True)

    def fit(policy):
        return evaluate(policy, env)[0]

    def log(g, best, mean, champ):
        _, r = evaluate(champ, env)
        print(f"gen {g:3d}  best={best:7.0f}  mean={mean:7.0f}  |  champion "
              f"x_max={r['x_max']}  flag={r['flag']}", flush=True)

    cfg = EvoCfg(pop=pop, n_gen=gen)
    champ, hist = evolve(cfg, lambda: Policy.random(rng, n_in, N_HID, N_ACT),
                         fit, rng, on_gen=log)
    champ.save("runs/mario_champ.npz")
    env.close()
    print("=== champion sauvé -> runs/mario_champ.npz ===", flush=True)


if __name__ == "__main__":
    main()
