"""Moteur de plateforme façon Super Mario Bros (recréation fidèle, assets maison).

Headless-friendly : logique pure, aucune dépendance écran pour l'entraînement.
Physique Mario : élan horizontal (momentum), saut à hauteur variable (relâcher
coupe le saut), stomp. Bestiaire typé : Goomba, Koopa (+ carapace), Piranha.
"""
from __future__ import annotations
import numpy as np

TILE = 16
GRAVITY = 0.6
# élan horizontal : accélérer prend du temps, la vitesse au décollage détermine
# la portée du saut -> franchir un large trou exige de l'élan (donc d'anticiper).
ACCEL = 0.5
AIR_ACCEL = 0.20
GROUND_FRICTION = 0.72
AIR_FRICTION = 0.99
MAX_VX = 3.2
JUMP_V = -9.8
JUMP_CUT = 0.45           # relâcher le saut en montée le coupe (saut variable)
MAX_FALL = 10.0
STOMP_BOUNCE = -6.0

ENEMY_SPEED = 1.0
KOOPA_SPEED = 1.0
SHELL_SPEED = 5.0
PIRANHA_SPEED = 0.6

PLAYER_W, PLAYER_H = 12, 14
ENEMY_W, ENEMY_H = 14, 14
PIRANHA_W, PIRANHA_H = 14, 22

STALL_FRAMES = 200


def _aabb(ax, ay, aw, ah, bx, by, bw, bh) -> bool:
    return ax < bx + bw and ax + aw > bx and ay < by + bh and ay + ah > by


# ------------------------------------------------------------------ entités
class Entity:
    kind = "entity"

    def __init__(self, x, y, w, h):
        self.x, self.y, self.w, self.h = x, y, w, h
        self.vx = self.vy = 0.0
        self.alive = True

    hittable = True          # le joueur peut-il entrer en collision ?
    def update(self, g): ...
    def on_stomp(self, g): ...
    def on_side(self, g): ...

    def _walk(self, g, speed_sign):
        prev = self.vx
        self.x, self.vx = g._collide_x(self.x, self.y, self.w, self.h, self.vx)
        if self.vx == 0.0:                     # mur -> demi-tour
            self.vx = -prev if prev != 0 else speed_sign
        self.vy = min(self.vy + GRAVITY, MAX_FALL)
        self.y, self.vy, _ = g._collide_y(self.x, self.y, self.w, self.h, self.vy)
        if self.y > g.level.death_y:
            self.alive = False


class Goomba(Entity):
    kind = "goomba"

    def __init__(self, x, y):
        super().__init__(x, y, ENEMY_W, ENEMY_H)
        self.vx = -ENEMY_SPEED

    def update(self, g):
        self._walk(g, -ENEMY_SPEED)

    def on_stomp(self, g):
        self.alive = False
        g.vy = STOMP_BOUNCE

    def on_side(self, g):
        g._kill("goomba")


class Koopa(Entity):
    """Koopa : marche ; stomp -> carapace immobile ; poussée -> carapace lancée
    (tue les autres ennemis et le joueur au contact latéral) ; re-stomp -> stop."""
    def __init__(self, x, y):
        super().__init__(x, y, ENEMY_W, ENEMY_H)
        self.vx = -KOOPA_SPEED
        self.shell = 0        # 0 marche, 1 carapace immobile, 2 carapace lancée

    @property
    def kind(self):
        return "koopa" if self.shell == 0 else "shell"

    def _kick(self, g):
        self.shell = 2
        self.vx = SHELL_SPEED if g.x < self.x else -SHELL_SPEED

    def update(self, g):
        if self.shell == 1:
            self.vy = min(self.vy + GRAVITY, MAX_FALL)
            self.y, self.vy, _ = g._collide_y(self.x, self.y, self.w, self.h, self.vy)
            return
        self._walk(g, -KOOPA_SPEED if self.shell == 0 else -SHELL_SPEED)
        if self.shell == 2:                    # la carapace fauche les autres
            for o in g.enemies:
                if o is not self and o.alive and _aabb(
                        self.x, self.y, self.w, self.h, o.x, o.y, o.w, o.h):
                    o.alive = False

    def on_stomp(self, g):
        if self.shell == 0:
            self.shell = 1
            self.vx = 0.0
        elif self.shell == 2:
            self.shell = 1
            self.vx = 0.0
        else:                                  # stomp d'une carapace immobile -> lancée
            self._kick(g)
        g.vy = STOMP_BOUNCE

    def on_side(self, g):
        if self.shell == 0 or self.shell == 2:
            g._kill(self.kind)
        else:                                  # pousser la carapace immobile
            self._kick(g)


class Piranha(Entity):
    """Plante piranha : sort/rentre d'un tuyau ; mortelle quand sortie ; ne sort
    pas si le joueur est juste à côté du tuyau (comme dans Mario)."""
    kind = "piranha"

    def __init__(self, x, pipe_top_y, period=130, offset=0):
        super().__init__(x, pipe_top_y, PIRANHA_W, PIRANHA_H)
        self.down_y = pipe_top_y               # cachée (dans le tuyau)
        self.up_y = pipe_top_y - PIRANHA_H      # sortie
        self.y = self.down_y
        self.period = period
        self.offset = offset
        self.emerged = False

    @property
    def hittable(self):
        return self.emerged

    def update(self, g):
        phase = (g.frame + self.offset) % self.period
        want = phase < self.period * 0.5
        if abs((g.x + PLAYER_W / 2) - (self.x + self.w / 2)) < 2.2 * TILE:
            want = False                        # le joueur est trop près
        target = self.up_y if want else self.down_y
        self.y += float(np.clip(target - self.y, -PIRANHA_SPEED, PIRANHA_SPEED))
        self.emerged = self.y < self.down_y - self.h * 0.5

    def on_stomp(self, g):
        g._kill("piranha")

    def on_side(self, g):
        g._kill("piranha")


# ------------------------------------------------------------------ niveau
class Level:
    def __init__(self, w_cols, h_rows, ground_top):
        self.w, self.h = w_cols, h_rows
        self.ground_top = ground_top
        self.solid = np.zeros((h_rows, w_cols), dtype=bool)
        self.tkind = np.zeros((h_rows, w_cols), dtype=np.uint8)  # 0 vide · 1 sol · 2 tuyau · 3 bloc
        self.spawns = []                        # (kind, col, row/extra)
        self.start = (3 * TILE, (ground_top - 3) * TILE)
        self.flag_col = w_cols - 4

    def fill_solid(self, c0, c1, r0, r1, kind=1):
        self.solid[r0:r1 + 1, c0:c1 + 1] = True
        self.tkind[r0:r1 + 1, c0:c1 + 1] = kind

    def carve(self, c0, c1, r0, r1):
        self.solid[r0:r1 + 1, c0:c1 + 1] = False
        self.tkind[r0:r1 + 1, c0:c1 + 1] = 0

    def add_goomba(self, col, row=None):
        self.spawns.append(("goomba", col, row if row is not None else self.ground_top - 1))

    def add_koopa(self, col, row=None):
        self.spawns.append(("koopa", col, row if row is not None else self.ground_top - 1))

    def add_piranha(self, col, pipe_top_row, offset=0):
        self.spawns.append(("piranha", col, pipe_top_row, offset))

    def build_entities(self):
        ents = []
        for s in self.spawns:
            kind, col = s[0], s[1]
            if kind == "goomba":
                ents.append(Goomba(col * TILE, s[2] * TILE))
            elif kind == "koopa":
                ents.append(Koopa(col * TILE, s[2] * TILE))
            elif kind == "piranha":
                x = col * TILE + TILE - PIRANHA_W // 2
                ents.append(Piranha(x, s[2] * TILE, offset=s[3]))
        return ents

    def is_solid(self, col, row):
        if col < 0 or col >= self.w or row < 0 or row >= self.h:
            return False
        return bool(self.solid[row, col])

    @property
    def width_px(self): return self.w * TILE
    @property
    def height_px(self): return self.h * TILE
    @property
    def flag_x(self): return self.flag_col * TILE
    @property
    def death_y(self): return self.h * TILE + 4 * TILE


# ------------------------------------------------------------------ jeu
class Game:
    def __init__(self, level, max_frames=None):
        self.level = level
        self.max_frames = max_frames or (level.w * 14)
        self.reset()

    def reset(self):
        self.x, self.y = self.level.start
        self.vx = self.vy = 0.0
        self.on_ground = False
        self.alive = True
        self.won = False
        self.reason = ""
        self.frame = 0
        self.max_x = self.x
        self.stall = 0
        self.enemies = self.level.build_entities()
        return self

    def _kill(self, reason):
        self.alive = False
        self.reason = reason

    # --- collisions tuiles ---
    def _tiles_span(self, x, y, w, h):
        return (int(x // TILE), int((x + w - 1) // TILE),
                int(y // TILE), int((y + h - 1) // TILE))

    def _collide_x(self, x, y, w, h, vx):
        nx = x + vx
        c0, c1, r0, r1 = self._tiles_span(nx, y, w, h)
        if vx > 0:
            for r in range(r0, r1 + 1):
                if self.level.is_solid(c1, r):
                    return c1 * TILE - w, 0.0
        elif vx < 0:
            for r in range(r0, r1 + 1):
                if self.level.is_solid(c0, r):
                    return (c0 + 1) * TILE, 0.0
        return nx, vx

    def _collide_y(self, x, y, w, h, vy):
        ny = y + vy
        c0, c1, r0, r1 = self._tiles_span(x, ny, w, h)
        landed = False
        if vy > 0:
            for c in range(c0, c1 + 1):
                if self.level.is_solid(c, r1):
                    ny = r1 * TILE - h
                    vy = 0.0
                    landed = True
                    break
        elif vy < 0:
            for c in range(c0, c1 + 1):
                if self.level.is_solid(c, r0):
                    ny = (r0 + 1) * TILE
                    vy = 0.0
                    break
        return ny, vy, landed

    def tick_enemies(self):
        """Avance uniquement les ennemis (pour le rendu de référence)."""
        for e in self.enemies:
            if e.alive:
                e.update(self)
        self.frame += 1

    def step(self, move_right, jump, move_left=False):
        if not self.alive or self.won:
            return True

        # élan horizontal
        accel = ACCEL if self.on_ground else AIR_ACCEL
        if move_right:
            self.vx += accel
        if move_left:
            self.vx -= accel
        if not (move_right or move_left):
            self.vx *= GROUND_FRICTION if self.on_ground else AIR_FRICTION
        self.vx = float(np.clip(self.vx, -MAX_VX, MAX_VX))

        # saut (variable : relâcher en montée coupe l'ascension)
        if jump and self.on_ground:
            self.vy = JUMP_V
            self.on_ground = False
        if (not jump) and self.vy < 0:
            self.vy *= JUMP_CUT
        self.vy = min(self.vy + GRAVITY, MAX_FALL)

        # collisions joueur/tuiles
        self.x, self.vx = self._collide_x(self.x, self.y, PLAYER_W, PLAYER_H, self.vx)
        self.y, self.vy, landed = self._collide_y(self.x, self.y, PLAYER_W, PLAYER_H, self.vy)
        self.on_ground = landed

        # ennemis
        for e in self.enemies:
            if e.alive:
                e.update(self)

        # collisions joueur/ennemis (stomp vs contact)
        for e in self.enemies:
            if not e.alive or not e.hittable:
                continue
            if _aabb(self.x, self.y, PLAYER_W, PLAYER_H, e.x, e.y, e.w, e.h):
                if self.vy > 0 and (self.y + PLAYER_H) - e.y < e.h * 0.6:
                    e.on_stomp(self)
                else:
                    e.on_side(self)
                if not self.alive:
                    break

        # progression / anti-boucle
        if self.x > self.max_x + 0.5:
            self.max_x = self.x
            self.stall = 0
        else:
            self.stall += 1
            if self.stall > STALL_FRAMES:
                self._kill("stall")

        if self.y > self.level.death_y:
            self._kill("fall")
        if self.x + PLAYER_W >= self.level.flag_x:
            self.won = True
            self.reason = "win"

        self.frame += 1
        if self.frame >= self.max_frames and not self.won:
            self._kill(self.reason or "timeout")

        return (not self.alive) or self.won

    # --- perception (l'axe de variation des IA) ---
    def sense(self, ahead, back=1, up=2, down=2, see_enemies=False, enemy_channel="inline"):
        """enemy_channel: 'inline' = l'ennemi écrase le décor dans la grille
        (encodage d'origine, ambigu) ; 'separate' = décor intact + une 2e grille
        dédiée aux ennemis (encodage propre)."""
        pc = int((self.x + PLAYER_W / 2) // TILE)
        pr = int((self.y + PLAYER_H / 2) // TILE)
        danger = set()
        if see_enemies:
            for e in self.enemies:
                if e.alive and e.hittable:
                    danger.add((int((e.x + e.w / 2) // TILE),
                                int((e.y + e.h / 2) // TILE)))
        sep = see_enemies and enemy_channel == "separate"
        terrain, enemies = [], []
        for dr in range(-up, down + 1):
            for dc in range(-back, ahead + 1):
                c, r = pc + dc, pr + dr
                is_en = see_enemies and (c, r) in danger
                if see_enemies and not sep and is_en:
                    terrain.append(-1.0)
                elif self.level.is_solid(c, r):
                    terrain.append(1.0)
                else:
                    terrain.append(0.0)
                if sep:
                    enemies.append(1.0 if is_en else 0.0)
        extra = np.array([np.clip(self.vx / MAX_VX, -1, 1),
                          self.vy / MAX_FALL,
                          1.0 if self.on_ground else 0.0], dtype=np.float32)
        parts = [np.array(terrain, dtype=np.float32)]
        if sep:
            parts.append(np.array(enemies, dtype=np.float32))
        parts.append(extra)
        return np.concatenate(parts)

    def obs_size(self, ahead, back=1, up=2, down=2, see_enemies=False, enemy_channel="inline"):
        grid = (back + ahead + 1) * (up + down + 1)
        return grid + 3 + (grid if (see_enemies and enemy_channel == "separate") else 0)

    def fitness(self):
        f = self.max_x
        if self.won:
            f += self.level.width_px + max(0, self.max_frames - self.frame)
        return float(f)

    def progress(self):
        return self.max_x / self.level.flag_x
