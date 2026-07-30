"""Cerveau des IA : petit MLP numpy à dimensions paramétrables.

Générique (aucun couplage au jeu) : `forward(obs)` renvoie le vecteur de sorties
brut, c'est l'appelant qui décode (ex. seuil 0 -> avancer / sauter).
Inspiré de PaletFoot `pf/policy.py` (dims libres, save/load) + Petri/Football
(tanh caché, mutation gaussienne masquée, crossover uniforme).
"""
from __future__ import annotations
import numpy as np


class Policy:
    __slots__ = ("w1", "b1", "w2", "b2", "n_in", "n_hid", "n_out")

    def __init__(self, w1, b1, w2, b2):
        self.w1, self.b1, self.w2, self.b2 = w1, b1, w2, b2
        self.n_in = w1.shape[0]
        self.n_hid = w1.shape[1]
        self.n_out = w2.shape[1]

    @classmethod
    def random(cls, rng: np.random.Generator, n_in: int, n_hid: int, n_out: int):
        s1 = np.sqrt(1.0 / n_in)
        s2 = np.sqrt(1.0 / n_hid)
        return cls(
            rng.normal(0, s1, (n_in, n_hid)).astype(np.float32),
            np.zeros(n_hid, np.float32),
            rng.normal(0, s2, (n_hid, n_out)).astype(np.float32),
            np.zeros(n_out, np.float32),
        )

    def forward(self, x: np.ndarray) -> np.ndarray:
        h = np.tanh(x @ self.w1 + self.b1)
        return h @ self.w2 + self.b2

    # --- opérateurs génétiques ---
    def mutate(self, rng, rate: float, sigma: float):
        for a in (self.w1, self.b1, self.w2, self.b2):
            mask = rng.random(a.shape) < rate
            a += mask * rng.normal(0, sigma, a.shape).astype(np.float32)

    @classmethod
    def crossover(cls, a: "Policy", b: "Policy", rng) -> "Policy":
        def mix(x, y):
            mask = rng.random(x.shape) < 0.5
            return np.where(mask, x, y).astype(np.float32)
        return cls(mix(a.w1, b.w1), mix(a.b1, b.b1),
                   mix(a.w2, b.w2), mix(a.b2, b.b2))

    def copy(self) -> "Policy":
        return Policy(self.w1.copy(), self.b1.copy(),
                      self.w2.copy(), self.b2.copy())

    # --- sérialisation ---
    def save(self, path: str):
        np.savez(path, w1=self.w1, b1=self.b1, w2=self.w2, b2=self.b2)

    @classmethod
    def load(cls, path: str) -> "Policy":
        d = np.load(path)
        return cls(d["w1"], d["b1"], d["w2"], d["b2"])


# --- décodage d'action : le réseau a 3 sorties [gauche, droite, saut] ---
# L'IA pilote VRAIMENT son déplacement (plus d'auto-avance).
def action(out):
    """out (3 valeurs) -> (move_right, jump, move_left) pour Game.step()."""
    return out[1] > 0, out[2] > 0, out[0] > 0
