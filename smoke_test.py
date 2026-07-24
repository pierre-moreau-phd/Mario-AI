"""Smoke test : un agent SCRIPTÉ (heuristique) prouve que le moteur tourne
et que le niveau fixe est finissable. Aucun apprentissage ici.

Heuristique : toujours avancer ; sauter si trou / mur / ennemi devant.
"""
from engine.game import Game, TILE, PLAYER_W, PLAYER_H
from engine.levels import level_1


def scripted_action(g: Game):
    front = int((g.x + PLAYER_W - 1) // TILE)   # tuile sous le bord AVANT du joueur
    pr_feet = int((g.y + PLAYER_H - 1) // TILE)
    pr_head = int(g.y // TILE)
    lv = g.level

    # trou : décollage au bord ; mur : sauter 1-2 tuiles AVANT pour garder l'élan
    hole_ahead = not lv.is_solid(front + 1, pr_feet + 1)
    wall_ahead = any(lv.is_solid(front + d, r)
                     for d in (1, 2) for r in (pr_feet, pr_head))
    enemy_ahead = any(
        e.alive and 0 < (e.x - g.x) < 2.5 * TILE and abs(e.y - g.y) < 1.5 * TILE
        for e in g.enemies
    )
    # maintenir le saut tant qu'un obstacle est devant (saut variable => full height)
    jump = hole_ahead or wall_ahead or enemy_ahead
    return True, jump   # move_right, jump


def run():
    g = Game(level_1())
    while True:
        mr, jp = scripted_action(g)
        done = g.step(mr, jp)
        if done:
            break
    pct = 100 * g.progress()
    print(f"frames={g.frame}  max_x={g.max_x:.0f}/{g.level.flag_x}  "
          f"progress={pct:.1f}%  won={g.won}  reason={g.reason}")
    return g


if __name__ == "__main__":
    run()
