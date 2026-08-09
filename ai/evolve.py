"""Boucle de neuroévolution générationnelle (numpy pur).

Structure reprise de Football `episode-5-maroc/evo.py` (évaluer -> trier -> élite
-> crossover -> repeupler) + hall-of-fame & réinjection du champion all-time
(anti-régression) de PaletFoot `train.py`. Générique : on lui passe une fabrique
de policy et une fonction de fitness.
"""
from __future__ import annotations
from dataclasses import dataclass
import numpy as np
from .policy import Policy


@dataclass
class EvoCfg:
    pop: int = 60
    n_gen: int = 40
    elite_frac: float = 0.25
    mutation_rate: float = 0.12
    mutation_sigma: float = 0.25
    hof_size: int = 8


def evolve(cfg: EvoCfg, make_policy, fitness_fn, rng, on_gen=None, init_pop=None):
    """make_policy() -> Policy ; fitness_fn(Policy) -> float.

    on_gen(gen, best_score, mean_score, best_policy) : callback de log optionnel.
    init_pop : population initiale (warm-start) ; complétée/tronquée à cfg.pop.
    Retourne (champion, history) avec history = liste de (best, mean).
    """
    if init_pop:
        pop = list(init_pop)[:cfg.pop]
        while len(pop) < cfg.pop:
            pop.append(make_policy())
    else:
        pop = [make_policy() for _ in range(cfg.pop)]
    n_elite = max(2, int(cfg.pop * cfg.elite_frac))
    hof: list[tuple[float, Policy]] = []       # (score, policy)
    champion = None
    champion_score = -np.inf
    history = []

    for gen in range(cfg.n_gen):
        scores = np.array([fitness_fn(p) for p in pop], dtype=np.float64)
        order = np.argsort(scores)[::-1]
        elite = [pop[i] for i in order[:n_elite]]
        best_score = float(scores[order[0]])
        mean_score = float(scores.mean())

        if best_score > champion_score:
            champion_score = best_score
            champion = elite[0].copy()

        # hall-of-fame glissant
        hof.append((best_score, elite[0].copy()))
        hof.sort(key=lambda t: t[0], reverse=True)
        del hof[cfg.hof_size:]

        history.append((best_score, mean_score))
        if on_gen:
            on_gen(gen, best_score, mean_score, elite[0])

        # nouvelle génération : élitisme + champion all-time + descendance
        new = [p.copy() for p in elite]
        if champion is not None:
            new.append(champion.copy())
        breeders = elite + [p for _, p in hof]
        while len(new) < cfg.pop:
            a = breeders[rng.integers(len(breeders))]
            b = breeders[rng.integers(len(breeders))]
            child = Policy.crossover(a, b, rng)
            child.mutate(rng, cfg.mutation_rate, cfg.mutation_sigma)
            new.append(child)
        pop = new[:cfg.pop]

    return champion, history
