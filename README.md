# Mario-AI — une IA apprend à finir Mario

Un agent d'apprentissage par renforcement (PPO) apprend à terminer le niveau 1-1
de *Super Mario Bros.* en ne voyant que les pixels de l'écran.

![Mario, piloté par l'agent PPO entraîné, traverse le niveau 1-1 : il saute un trou, passe les Goomba et écrase un Koopa](docs/demo.gif)

## Ce que ça fait

- **Entrée** : l'image du jeu, réduite en 84×84 niveaux de gris (4 images
  empilées). **Sortie** : une des 7 combinaisons de touches de la manette.
- **Récompense** : avancer vers la droite, plus une prime au drapeau. Rien pour
  les ennemis ni pour les bonus.
- **Entraînement** : PPO avec un réseau convolutif (Stable-Baselines3),
  12 émulateurs en parallèle, 1,3 M steps (~6 900 parties), une vingtaine de
  minutes sur GPU Apple (MPS).

## Résultat

Chaque checkpoint est rejoué sur 5 parties (`rl/arc.py`, mesures dans
[`runs/ppo/v1/arc/arc.json`](runs/ppo/v1/arc/arc.json)) :

| checkpoint | drapeaux au rejeu |
|---|---|
| 100 k → 400 k steps | 0 / 5 — bloque à ~30 % du niveau |
| 500 k | 0 / 5 — passe cet obstacle, cale plus loin |
| 600 k | 1 / 5 |
| 700 k | 5 / 5 |
| 800 k | 3 / 5 — rechute |
| 900 k → 1,3 M | **5 / 5 à chaque checkpoint** |

Le dernier checkpoint termine le niveau en 18 secondes de jeu. Détails et pièges
rencontrés : [`docs/journal.md`](docs/journal.md).

## Lancer

Testé avec Python 3.13 ; `ffmpeg` est nécessaire pour filmer les parties.

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

python -m rl.train --steps 1300000 --envs 12 --device mps --name v1   # entraîner (cuda ou cpu ailleurs)
python -m rl.arc runs/ppo/v1 --episodes 5                             # rejouer chaque checkpoint
python -m rl.play runs/ppo/v1/final.zip --out partie.mp4              # filmer une partie
```

Les modèles entraînés ne sont pas versionnés : `rl.train` les écrit dans
`runs/ppo/<nom>/`. Le moteur maison se vérifie avec `python smoke_test.py`
(un agent scripté termine le niveau recréé).

## Structure

- `rl/` — partie principale : environnement (`env.py` : saut de 4 images avec
  anti-clignotement, observation 84×84, récompense), entraînement PPO
  (`train.py`), rejeu et vidéos (`arc.py`, `play.py`).
- `engine/`, `ai/`, `render/`, `train*.py` — première version : niveau 1-1
  recréé dans un moteur maison (pygame), IA par neuro-évolution.
- `emu/` — neuro-évolution sur l'émulateur (plafonnait à 64 % du niveau, d'où
  le passage à PPO).
- `montage/` — scripts de montage des vidéos.
- `runs/` — résultats légers (évaluations, champions de la neuro-évolution).

## Technologies

Python · PyTorch · Stable-Baselines3 (PPO) · Gymnasium · gym-super-mario-bros /
nes-py (émulateur NES) · OpenCV · pygame · ffmpeg

## Crédits

- *Super Mario Bros.* est une marque et une œuvre de Nintendo. Ce projet n'est
  ni affilié à Nintendo ni approuvé par Nintendo. La démo montre le jeu original
  via l'émulateur du paquet `gym-super-mario-bros` ; aucune ROM n'est incluse
  dans ce dépôt.
- Moteur maison : tuiles [Kenney — Pixel Platformer](https://kenney.nl/assets/pixel-platformer),
  licence CC0 1.0. Voir [`CREDITS.md`](CREDITS.md).

---

Licence : MIT (voir [LICENSE](LICENSE)).

Projet de Pierre Moreau — https://pierre-moreau-phd.github.io/CV/
