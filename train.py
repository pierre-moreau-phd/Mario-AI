"""Entraînement par neuroévolution d'une variante de PERCEPTION.

L'axe de variation de la vidéo = ce que l'IA VOIT (portée de vision + ennemis).
Chaque variante a sa couleur et sa taille d'entrée (donc son propre réseau).
"""
from __future__ import annotations
import sys
import numpy as np
from engine.game import Game
from engine.levels import level_1
from ai.policy import Policy
from ai.evolve import EvoCfg, evolve

# --- les 4 variantes (axe perception) ---
# Axe = PROFONDEUR de vision du TERRAIN (2/5/8), toutes aveugles aux ennemis :
# c'est là que le signal est propre (ignorer les Goombas = les écraser en passant).
# 4e = sonde « et si on lui donne AUSSI la vue des ennemis ? » -> ça GÊNE.
VARIANTS = {
    "courte":         dict(ahead=2, see_enemies=False, color=(220, 60, 60)),   # 🟥 voit près (terrain)
    "moyenne":        dict(ahead=5, see_enemies=False, color=(60, 120, 230)),  # 🟦
    "longue":         dict(ahead=8, see_enemies=False, color=(60, 200, 90)),   # 🟩 voit loin (terrain) — meilleure
    "longue_ennemis": dict(ahead=8, see_enemies=True,  color=(235, 200, 50)),  # 🟨 8 + ennemis (sonde : ça gêne)
}
GEOM = dict(back=1, up=2, down=2)     # géométrie commune (hauteur de vision)
N_HID = 12
MAX_FRAMES = 1800

LEVEL = level_1()                     # niveau fixe partagé (immutable côté solides)


def make_fitness(ahead, see_enemies):
    sense_kw = dict(ahead=ahead, see_enemies=see_enemies, **GEOM)

    def fitness(policy: Policy) -> float:
        g = Game(LEVEL, max_frames=MAX_FRAMES)
        while True:
            out = policy.forward(g.sense(**sense_kw))
            done = g.step(move_right=out[0] > 0, jump=out[1] > 0)
            if done:
                break
        return g.fitness()
    return fitness


def run_variant(name, pop=60, n_gen=40, seed=0, hidden=N_HID):
    v = VARIANTS[name]
    rng = np.random.default_rng(seed)
    g0 = Game(LEVEL)
    n_in = g0.obs_size(ahead=v["ahead"], **GEOM)
    fitness = make_fitness(v["ahead"], v["see_enemies"])
    flag_x = LEVEL.flag_x

    def log(gen, best, mean, _bp):
        pct = 100 * min(best, flag_x) / flag_x
        tag = "  <<< DRAPEAU !" if best > flag_x else ""
        print(f"  gen {gen:3d}  best={best:8.0f} ({pct:5.1f}%)  "
              f"mean={mean:8.0f}{tag}")

    print(f"[{name}] vision ahead={v['ahead']} ennemis={v['see_enemies']} "
          f"| n_in={n_in} hid={hidden} | pop={pop} gen={n_gen}")
    cfg = EvoCfg(pop=pop, n_gen=n_gen)
    champ, hist = evolve(cfg, lambda: Policy.random(rng, n_in, hidden, 2),
                         fitness, rng, on_gen=log)
    best = hist[-1][0]
    print(f"[{name}] terminé — meilleur score {best:.0f} "
          f"({100*min(best,flag_x)/flag_x:.1f}%)")
    return champ, hist


if __name__ == "__main__":
    name = sys.argv[1] if len(sys.argv) > 1 else "moyenne"
    pop = int(sys.argv[2]) if len(sys.argv) > 2 else 24
    gen = int(sys.argv[3]) if len(sys.argv) > 3 else 12
    run_variant(name, pop=pop, n_gen=gen, seed=0)
