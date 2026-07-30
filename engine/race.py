"""Course PARTAGÉE : N Marios dans UN SEUL monde, ennemis partagés, VRAIES
collisions (contact latéral = mort, saut sur l'ennemi = stomp partagé). Sert le
plan « A » de la vidéo — on voit enfin l'aveugle se manger le Goomba et mourir.

⚠️ Différence honnête avec l'expérience mesurée : ici les IA partagent les ennemis
(une qui écrase un Goomba le retire pour les autres). Les CHIFFRES (27/44/71 %)
viennent des runs séparés ; ceci est une mise en scène.
"""
from __future__ import annotations
import numpy as np
from .game import (Game, TILE, GRAVITY, ACCEL, AIR_ACCEL, GROUND_FRICTION,
                   AIR_FRICTION, MAX_VX, JUMP_V, JUMP_CUT, MAX_FALL, STOMP_BOUNCE,
                   PLAYER_W, PLAYER_H, STALL_FRAMES, _aabb)
from ai.policy import action


class Racer:
    __slots__ = ("name", "policy", "sense_kw", "x", "y", "vx", "vy",
                 "on_ground", "alive", "won", "reason", "max_x", "stall")

    def __init__(self, name, policy, sense_kw):
        self.name, self.policy, self.sense_kw = name, policy, sense_kw

    def reset(self, start):
        self.x, self.y = start
        self.vx = self.vy = 0.0
        self.on_ground = False
        self.alive = True
        self.won = False
        self.reason = ""
        self.max_x = self.x
        self.stall = 0


class Race:
    def __init__(self, level, racers, max_frames=None):
        self.level = level
        self.racers = racers
        self.max_frames = max_frames or level.w * 14
        self.g = Game(level)          # réutilisé pour collisions + ennemis + perception
        for r in racers:
            r.reset(level.start)
        self.frame = 0

    def _leader(self):
        alive = [r for r in self.racers if r.alive]
        return max(alive, key=lambda r: r.x) if alive else self.racers[0]

    def _step_racer(self, r):
        g = self.g
        # perception depuis la position de CE racer (monde/ennemis partagés)
        g.x, g.y, g.vx, g.vy, g.on_ground = r.x, r.y, r.vx, r.vy, r.on_ground
        move_right, jump, move_left = action(r.policy.forward(g.sense(**r.sense_kw)))
        # physique Mario (élan + saut variable) — contrôle complet G/D
        accel = ACCEL if r.on_ground else AIR_ACCEL
        if move_right:
            r.vx += accel
        if move_left:
            r.vx -= accel
        if not (move_right or move_left):
            r.vx *= GROUND_FRICTION if r.on_ground else AIR_FRICTION
        r.vx = float(np.clip(r.vx, -MAX_VX, MAX_VX))
        if jump and r.on_ground:
            r.vy = JUMP_V
            r.on_ground = False
        if (not jump) and r.vy < 0:
            r.vy *= JUMP_CUT
        r.vy = min(r.vy + GRAVITY, MAX_FALL)
        r.x, r.vx = g._collide_x(r.x, r.y, PLAYER_W, PLAYER_H, r.vx)
        r.y, r.vy, landed = g._collide_y(r.x, r.y, PLAYER_W, PLAYER_H, r.vy)
        r.on_ground = landed

    def _collide_enemies(self, r):
        for e in self.g.enemies:
            if not e.alive or not e.hittable:
                continue
            if _aabb(r.x, r.y, PLAYER_W, PLAYER_H, e.x, e.y, e.w, e.h):
                stomp = r.vy > 0 and (r.y + PLAYER_H) - e.y < e.h * 0.6
                if e.kind == "piranha":            # jamais stompable
                    r.alive = False
                    r.reason = "piranha"
                elif stomp:
                    e.alive = False                # kill partagé
                    r.vy = STOMP_BOUNCE
                else:
                    r.alive = False
                    r.reason = e.kind

    def step(self):
        # 1) tous les racers agissent (même état d'ennemis pour la perception)
        for r in self.racers:
            if r.alive and not r.won:
                self._step_racer(r)
        # 2) ennemis partagés avancent une fois (piranha se cache près du meneur)
        self.g.x = self._leader().x
        for e in self.g.enemies:
            if e.alive:
                e.update(self.g)
        self.frame += 1
        # 3) collisions + progression par racer
        for r in self.racers:
            if not r.alive or r.won:
                continue
            self._collide_enemies(r)
            if r.x > r.max_x + 0.5:
                r.max_x = r.x
                r.stall = 0
            else:
                r.stall += 1
                if r.stall > STALL_FRAMES:
                    r.alive = False
                    r.reason = "stall"
            if r.y > self.level.death_y:
                r.alive = False
                r.reason = "fall"
            if r.x + PLAYER_W >= self.level.flag_x:
                r.won = True
        return all((not r.alive) or r.won for r in self.racers) or self.frame >= self.max_frames

    def enemy_snapshot(self):
        return [(e.kind, e.x, e.y, e.w, e.h) for e in self.g.enemies
                if e.alive and (e.kind != "piranha" or e.emerged)]

    def racer_snapshot(self):
        return [(r.name, r.x, r.y, r.alive, r.won) for r in self.racers]

    def run(self):
        """Joue la course, renvoie la liste des frames (racers, ennemis)."""
        frames = []
        while True:
            frames.append((self.racer_snapshot(), self.enemy_snapshot()))
            if self.step():
                frames.append((self.racer_snapshot(), self.enemy_snapshot()))
                break
        return frames
