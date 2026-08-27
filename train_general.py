"""Expérience « vision = assurance contre l'inconnu » — version DOMAINE RANDOMISÉ.

Chaque génération voit des niveaux FRAIS (ré-échantillonnés) : impossible de
mémoriser un niveau, la seule façon de scorer est d'apprendre le Mario GÉNÉRIQUE.
On teste ensuite sur des niveaux tenus à l'écart, sur PLUSIEURS graines.
Question : voir loin (surtout voir les ennemis) aide-t-il à généraliser ?

Champion sélectionné sur un set de VALIDATION fixe (≠ train, ≠ test).
"""
from __future__ import annotations
import json, os
import numpy as np
from engine.game import Game
from engine.levels import random_level
from ai.policy import Policy, action
from train import VARIANTS, GEOM, N_HID

RUNS = "runs"
POP, GEN, ELITE = 36, 36, 9
K_TRAIN = 6                      # niveaux frais échantillonnés à CHAQUE génération
MUT_RATE, MUT_SIGMA = 0.12, 0.25
MAX_FRAMES = 1600

GA_SEEDS = [0, 1, 2, 3, 4, 5]                     # 6 entraînements / variante (robustesse)
VAL_SEEDS = [200000, 200001, 200002, 200003, 200004]
TEST_SEEDS = list(range(500000, 500040))          # 40 niveaux jamais vus
TRAIN_POOL = 100000                               # plage de tirage des niveaux d'entraînement


def _levels(seeds):
    return [random_level(int(s)) for s in seeds]


def _play(pol, sense_kw, lv):
    g = Game(lv, max_frames=MAX_FRAMES)
    while not g.step(*action(pol.forward(g.sense(**sense_kw)))):
        pass
    return g


def score(pol, sense_kw, levels):
    tot = 0.0
    for lv in levels:
        g = _play(pol, sense_kw, lv)
        tot += g.progress() + (1.0 if g.won else 0.0)
    return tot / len(levels)


def test(pol, sense_kw, levels):
    wins, progs = 0, []
    for lv in levels:
        g = _play(pol, sense_kw, lv)
        wins += int(g.won); progs.append(g.progress())
    return wins / len(levels), float(np.mean(progs))


def train_variant(name, ga_seed, val_lv):
    v = VARIANTS[name]
    sense_kw = dict(ahead=v["ahead"], see_enemies=v["see_enemies"], **GEOM)
    rng = np.random.default_rng(ga_seed)
    n_in = Game(random_level(0)).obs_size(ahead=v["ahead"], **GEOM)
    pop = [Policy.random(rng, n_in, N_HID, 3) for _ in range(POP)]
    best_champ, best_val = None, -1.0

    for gen in range(GEN):
        train_lv = _levels(rng.integers(0, TRAIN_POOL, size=K_TRAIN))  # frais
        scores = np.array([score(p, sense_kw, train_lv) for p in pop])
        elite = [pop[i] for i in np.argsort(scores)[::-1][:ELITE]]
        val = score(elite[0], sense_kw, val_lv)
        if val > best_val:
            best_val, best_champ = val, elite[0].copy()
        new = [p.copy() for p in elite] + [best_champ.copy()]
        while len(new) < POP:
            a = elite[rng.integers(len(elite))]
            b = elite[rng.integers(len(elite))]
            c = Policy.crossover(a, b, rng)
            c.mutate(rng, MUT_RATE, MUT_SIGMA)
            new.append(c)
        pop = new[:POP]
    return best_champ, best_val, sense_kw


def main():
    os.makedirs(RUNS, exist_ok=True)
    val_lv, test_lv = _levels(VAL_SEEDS), _levels(TEST_SEEDS)
    print(f"Domaine randomisé : {K_TRAIN} niveaux frais/génération | pop {POP} gen {GEN} "
          f"| {len(GA_SEEDS)} graines | test sur {len(TEST_SEEDS)} niveaux inédits\n", flush=True)
    summary = {}
    for name in VARIANTS:
        wrs, mps = [], []
        for s in GA_SEEDS:
            champ, val, sense_kw = train_variant(name, s, val_lv)
            wr, mp = test(champ, sense_kw, test_lv)
            champ.save(f"{RUNS}/gen_champion_{name}_s{s}.npz")
            wrs.append(wr); mps.append(mp)
            print(f"  {name:16s} graine {s} | val {val:.2f} | "
                  f"test {100*wr:5.1f}% gagnés, {100*mp:5.1f}% progrès", flush=True)
        summary[name] = dict(ahead=VARIANTS[name]["ahead"],
                             see_enemies=VARIANTS[name]["see_enemies"],
                             win_rate=float(np.mean(wrs)), win_std=float(np.std(wrs)),
                             progress=float(np.mean(mps)), prog_std=float(np.std(mps)))
    with open(f"{RUNS}/general_summary.json", "w") as f:
        json.dump(summary, f, indent=1)
    print("\n=== GÉNÉRALISATION (moyenne ± écart-type sur graines) ===", flush=True)
    print(f"  {'variante':16s} {'vis':>4s} {'% gagnés':>14s} {'progrès':>14s}", flush=True)
    for name, s in summary.items():
        print(f"  {name:16s} {s['ahead']:>4d} "
              f"{100*s['win_rate']:6.1f}±{100*s['win_std']:.0f}%  "
              f"{100*s['progress']:6.1f}±{100*s['prog_std']:.0f}%", flush=True)


if __name__ == "__main__":
    main()
