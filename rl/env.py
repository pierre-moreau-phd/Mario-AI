"""Environnement Mario pour le RL : vrai NES (gym-super-mario-bros) + wrappers standards.

Chaine : ROM -> 7 actions -> frame-skip 4 (max sur 2 frames, anti-flicker NES)
      -> gris 84x84 -> reward mis a l'echelle. L'empilement de 4 frames est fait
      cote vectorise (VecFrameStack), comme le veut SB3.
"""
import warnings
from collections import deque

warnings.filterwarnings("ignore")

import cv2
import gymnasium as gym
import gym_super_mario_bros
import numpy as np
from gym_super_mario_bros.actions import SIMPLE_MOVEMENT
from gymnasium import spaces
from nes_py.wrappers import JoypadSpace

LEVEL = "SuperMarioBros-1-1-v0"


class SkipFrame(gym.Wrapper):
    """Repete l'action sur `skip` frames et renvoie le max des 2 dernieres.

    Le NES fait clignoter certains sprites une frame sur deux : sans ce max,
    un ennemi peut litteralement disparaitre de l'observation.
    """

    def __init__(self, env, skip=4):
        super().__init__(env)
        self._skip = skip
        self.frame_hook = None  # appele a CHAQUE frame emulee (capture video fluide)

    def step(self, action):
        total = 0.0
        buf = deque(maxlen=2)  # les 2 dernieres frames vues, meme si l'episode coupe court
        term = trunc = False
        info = {}
        for _ in range(self._skip):
            obs, reward, term, trunc, info = self.env.step(action)
            total += reward
            buf.append(obs)
            if self.frame_hook is not None:
                self.frame_hook(self.env.render())
            if term or trunc:
                break
        frame = np.max(np.stack(buf), axis=0) if len(buf) > 1 else buf[-1]
        return frame, total, term, trunc, info


class WarpFrame(gym.ObservationWrapper):
    """240x256 RGB -> 84x84 niveaux de gris, format canal-en-premier."""

    def __init__(self, env, size=84):
        super().__init__(env)
        self.size = size
        self.observation_space = spaces.Box(0, 255, (1, size, size), dtype=np.uint8)

    def observation(self, obs):
        gray = cv2.cvtColor(obs, cv2.COLOR_RGB2GRAY)
        small = cv2.resize(gray, (self.size, self.size), interpolation=cv2.INTER_AREA)
        return small[None, :, :]


class MarioReward(gym.Wrapper):
    """Recompense native (avance - temps - mort) mise a l'echelle, + prime au drapeau."""

    def __init__(self, env, flag_bonus=50.0, scale=10.0):
        super().__init__(env)
        self.flag_bonus = flag_bonus
        self.scale = scale

    def step(self, action):
        obs, reward, term, trunc, info = self.env.step(action)
        r = reward / self.scale
        if info.get("flag_get"):
            r += self.flag_bonus
        return obs, r, term, trunc, info


def make_env(seed=0, render_mode=None):
    """Fabrique un env Mario pret pour PPO."""
    env = gym_super_mario_bros.make(LEVEL, render_mode=render_mode)
    env = JoypadSpace(env, SIMPLE_MOVEMENT)
    env = SkipFrame(env, skip=4)
    env = WarpFrame(env)
    env = MarioReward(env)
    env.reset(seed=seed)
    return env
