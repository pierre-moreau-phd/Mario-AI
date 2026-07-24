"""Test de GÉNÉRALISATION : les champions entraînés sur 1-1 rejouent des niveaux
JAMAIS VUS (random_level). Question : voir loin aide-t-il à transférer, alors que
sur 1-1 la vision ne sert à rien ?
"""
from __future__ import annotations
import sys
import numpy as np
from engine.game import Game
from engine.levels import level_1, random_level
from ai.policy import Policy
from train import VARIANTS, GEOM

RUNS = "runs"


def run_level(pol, sense_kw, lv):
    g = Game(lv, max_frames=lv.w * 14)
    while True:
        out = pol.forward(g.sense(**sense_kw))
        if g.step(out[0] > 0, out[1] > 0):
            break
    return g.won, g.progress()


def evaluate(name, seeds):
    v = VARIANTS[name]
    sense_kw = dict(ahead=v["ahead"], see_enemies=v["see_enemies"], **GEOM)
    pol = Policy.load(f"{RUNS}/champion_{name}.npz")
    fixed_win, _ = run_level(pol, sense_kw, level_1())
    wins, progs = 0, []
    for s in seeds:
        won, prog = run_level(pol, sense_kw, random_level(s))
        wins += int(won)
        progs.append(prog)
    return fixed_win, wins / len(seeds), float(np.mean(progs))


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 40
    seeds = list(range(1000, 1000 + n))   # seeds inédits (pas ceux d'entraînement)
    print(f"Généralisation sur {n} niveaux jamais vus :\n")
    print(f"  {'variante':16s} {'1-1':>5s} {'% gagnés':>9s} {'progrès moyen':>14s}")
    for name in VARIANTS:
        fw, wr, mp = evaluate(name, seeds)
        print(f"  {name:16s} {'OK' if fw else 'KO':>5s} "
              f"{100*wr:8.1f}% {100*mp:13.1f}%")


if __name__ == "__main__":
    main()
