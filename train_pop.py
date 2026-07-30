"""Sauve la POPULATION finale de chaque variante (entraînement domaine randomisé).
Sert le rendu « nuée » : chaque variante = un nuage d'individus au skill étalé
(élite au drapeau, rejetons mutés qui calent à des distances variées).
Sortie : runs/pop_<variante>.npz (poids empilés des POP individus).
"""
from __future__ import annotations
import os
import numpy as np
from engine.game import Game
from engine.levels import random_level
from ai.policy import Policy
from train import VARIANTS, GEOM, N_HID
from train_general import (score, _levels, POP, ELITE, MUT_RATE, MUT_SIGMA,
                           K_TRAIN, TRAIN_POOL, VAL_SEEDS)

GEN = 36


def train_pop(name, ga_seed=0):
    v = VARIANTS[name]
    sk = dict(ahead=v["ahead"], see_enemies=v["see_enemies"], **GEOM)
    rng = np.random.default_rng(ga_seed)
    n_in = Game(random_level(0)).obs_size(ahead=v["ahead"], **GEOM)
    pop = [Policy.random(rng, n_in, N_HID, 3) for _ in range(POP)]
    for _ in range(GEN):
        tl = _levels(rng.integers(0, TRAIN_POOL, size=K_TRAIN))
        scores = np.array([score(p, sk, tl) for p in pop])
        elite = [pop[i] for i in np.argsort(scores)[::-1][:ELITE]]
        new = [p.copy() for p in elite]
        while len(new) < POP:
            a = elite[rng.integers(len(elite))]
            b = elite[rng.integers(len(elite))]
            c = Policy.crossover(a, b, rng)
            c.mutate(rng, MUT_RATE, MUT_SIGMA)
            new.append(c)
        pop = new[:POP]
    return pop


def main():
    os.makedirs("runs", exist_ok=True)
    for name in VARIANTS:
        pop = train_pop(name)
        np.savez(f"runs/pop_{name}.npz",
                 w1=np.stack([p.w1 for p in pop]), b1=np.stack([p.b1 for p in pop]),
                 w2=np.stack([p.w2 for p in pop]), b2=np.stack([p.b2 for p in pop]))
        print(f"{name}: population de {len(pop)} sauvée", flush=True)
    print("=== populations prêtes ===", flush=True)


if __name__ == "__main__":
    main()
