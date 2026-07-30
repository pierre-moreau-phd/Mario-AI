"""« Faut creuser » : pourquoi voir les ennemis dégrade-t-il ?
Hypothèse = encodage bâclé (ennemi écrase le décor dans la grille), pas « trop
voir nuit ». On compare, à portée 8, TROIS encodages en généralisation :
  - terrain_seul         : aveugle aux ennemis (référence)
  - ennemis_meme_grille  : ennemis marqués DANS la grille décor (encodage actuel)
  - ennemis_canal_separe : décor intact + 2e grille dédiée aux ennemis (propre)
Si 'separe' >= 'terrain_seul' -> l'ancien "hurt" était l'encodage, pas la vision.
"""
from __future__ import annotations
import numpy as np
from engine.game import Game
from engine.levels import random_level
from ai.policy import Policy
from train import GEOM, N_HID
from train_general import (score, test, _levels, POP, GEN, ELITE, MUT_RATE,
                           MUT_SIGMA, K_TRAIN, TRAIN_POOL, VAL_SEEDS, TEST_SEEDS)

CONFIGS = [
    ("terrain_seul",         dict(ahead=8, see_enemies=False)),
    ("ennemis_meme_grille",  dict(ahead=8, see_enemies=True, enemy_channel="inline")),
    ("ennemis_canal_separe", dict(ahead=8, see_enemies=True, enemy_channel="separate")),
]
SEEDS = [0, 1, 2]


def train_one(cfg, ga_seed):
    sk = dict(**cfg, **GEOM)
    rng = np.random.default_rng(ga_seed)
    n_in = Game(random_level(0)).obs_size(**sk)
    pop = [Policy.random(rng, n_in, N_HID, 3) for _ in range(POP)]
    val, best, best_val = _levels(VAL_SEEDS), None, -1.0
    for _ in range(GEN):
        tl = _levels(rng.integers(0, TRAIN_POOL, size=K_TRAIN))
        sc = np.array([score(p, sk, tl) for p in pop])
        elite = [pop[i] for i in np.argsort(sc)[::-1][:ELITE]]
        v = score(elite[0], sk, val)
        if v > best_val:
            best_val, best = v, elite[0].copy()
        new = [p.copy() for p in elite] + [best.copy()]
        while len(new) < POP:
            a = elite[rng.integers(len(elite))]
            b = elite[rng.integers(len(elite))]
            c = Policy.crossover(a, b, rng)
            c.mutate(rng, MUT_RATE, MUT_SIGMA)
            new.append(c)
        pop = new[:POP]
    return best, sk


def main():
    test_lv = _levels(TEST_SEEDS)
    print(f"3 encodages à portée 8 | {len(SEEDS)} graines | test {len(TEST_SEEDS)} "
          f"niveaux inédits | n_in = "
          + ", ".join(f"{n}:{Game(random_level(0)).obs_size(**dict(**c, **GEOM))}"
                      for n, c in CONFIGS) + "\n", flush=True)
    res = {}
    for name, cfg in CONFIGS:
        wrs, mps = [], []
        for s in SEEDS:
            champ, sk = train_one(cfg, s)
            wr, mp = test(champ, sk, test_lv)
            wrs.append(wr); mps.append(mp)
            print(f"  {name:22s} graine {s} | {100*wr:5.1f}% gagnés, {100*mp:5.1f}% progrès", flush=True)
        res[name] = (np.mean(wrs), np.std(wrs), np.mean(mps), np.std(mps))
    print("\n=== VERDICT (moyenne ± σ sur graines) ===", flush=True)
    for name, (wr, wd, mp, md) in res.items():
        print(f"  {name:22s} {100*wr:5.1f}±{100*wd:.0f}% gagnés | "
              f"progrès {100*mp:5.1f}±{100*md:.0f}%", flush=True)


if __name__ == "__main__":
    main()
