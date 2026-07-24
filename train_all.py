"""Entraîne les 4 variantes de perception et SAUVE tout pour le rendu.

Pour chaque variante : champion final (poids) + trajectoire du champion de
CHAQUE génération (pour filmer l'arc génération→drapeau) + courbes.
Sorties dans runs/ :
  champion_<nom>.npz     — poids du champion all-time
  traj_<nom>.npz         — trajectoires (gen0000, gen0001, ...) du champion/gén
  meta_<nom>.json        — par gén : won / max_x / frames + géométrie de vision
  summary.json           — courbes best/mean + 1re génération gagnante par variante
"""
from __future__ import annotations
import sys, json, os
import numpy as np
from engine.game import Game
from ai.policy import Policy
from ai.evolve import EvoCfg, evolve
from train import VARIANTS, GEOM, N_HID, LEVEL, MAX_FRAMES

RUNS = os.path.join(os.path.dirname(__file__), "runs")


def play(policy, sense_kw, record=False):
    g = Game(LEVEL, max_frames=MAX_FRAMES)
    traj = []
    while True:
        if record:
            traj.append((g.x, g.y))
        out = policy.forward(g.sense(**sense_kw))
        done = g.step(move_right=out[0] > 0, jump=out[1] > 0)
        if done:
            if record:
                traj.append((g.x, g.y))
            break
    res = dict(fitness=g.fitness(), max_x=float(g.max_x),
               won=bool(g.won), frames=int(g.frame), reason=g.reason)
    if record:
        res["traj"] = np.array(traj, dtype=np.float32)
    return res


def train_variant(name, cfg, seed=0):
    v = VARIANTS[name]
    sense_kw = dict(ahead=v["ahead"], see_enemies=v["see_enemies"], **GEOM)
    rng = np.random.default_rng(seed)
    n_in = Game(LEVEL).obs_size(ahead=v["ahead"], **GEOM)
    flag_x = LEVEL.flag_x

    trajs, meta, first_win = {}, {}, None

    def on_gen(gen, best, mean, best_policy):
        nonlocal first_win
        r = play(best_policy, sense_kw, record=True)
        trajs[f"gen{gen:04d}"] = r["traj"]
        meta[gen] = dict(won=r["won"], max_x=r["max_x"], frames=r["frames"])
        if r["won"] and first_win is None:
            first_win = gen
        pct = 100 * min(best, flag_x) / flag_x
        flag = "  <<< DRAPEAU" if r["won"] else ""
        print(f"  [{name}] gen {gen:3d}  best={best:8.0f} ({pct:5.1f}%)  "
              f"mean={mean:8.0f}{flag}", flush=True)

    print(f"=== {name} | vision ahead={v['ahead']} ennemis={v['see_enemies']} "
          f"| n_in={n_in} | pop={cfg.pop} gen={cfg.n_gen} ===", flush=True)
    champ, hist = evolve(cfg, lambda: Policy.random(rng, n_in, N_HID, 2),
                         lambda p: play(p, sense_kw)["fitness"], rng, on_gen=on_gen)

    champ.save(os.path.join(RUNS, f"champion_{name}.npz"))
    np.savez(os.path.join(RUNS, f"traj_{name}.npz"), **trajs)
    with open(os.path.join(RUNS, f"meta_{name}.json"), "w") as f:
        json.dump(dict(variant=name, color=v["color"], ahead=v["ahead"],
                       see_enemies=v["see_enemies"], geom=GEOM, flag_x=flag_x,
                       first_win=first_win, per_gen=meta), f, indent=1)
    best = hist[-1][0]
    print(f"=== {name} FINI — best {best:.0f} "
          f"({100*min(best,flag_x)/flag_x:.1f}%) | 1re victoire gén {first_win} ===",
          flush=True)
    return name, hist, first_win


def main():
    pop = int(sys.argv[1]) if len(sys.argv) > 1 else 60
    n_gen = int(sys.argv[2]) if len(sys.argv) > 2 else 50
    os.makedirs(RUNS, exist_ok=True)
    cfg = EvoCfg(pop=pop, n_gen=n_gen)
    summary = {}
    for name in VARIANTS:
        _, hist, first_win = train_variant(name, cfg, seed=0)
        summary[name] = dict(history=hist, first_win=first_win,
                             color=VARIANTS[name]["color"], ahead=VARIANTS[name]["ahead"])
    with open(os.path.join(RUNS, "summary.json"), "w") as f:
        json.dump(summary, f, indent=1)
    print("\n=== TOUTES LES VARIANTES ENTRAÎNÉES ===", flush=True)
    for name, s in summary.items():
        fw = s["first_win"]
        print(f"  {name:16s} 1re victoire : "
              f"{'gén '+str(fw) if fw is not None else 'JAMAIS'}", flush=True)


if __name__ == "__main__":
    main()
