# Journal de développement

## 1. Première version : moteur maison et neuro-évolution

Le niveau 1-1 est recréé dans un petit moteur de plateforme en pygame (`engine/`),
habillé avec les tuiles libres Kenney (CC0). Quatre IA identiques, sauf leur
portée de vision (2, 5 ou 8 cases de terrain devant elles, ou 8 cases plus la
position des ennemis), sont entraînées par neuro-évolution (`ai/`, `train*.py`)
puis évaluées sur des niveaux qu'elles n'ont jamais vus (`train_general.py`,
résultats dans `runs/general_summary.json`). Le script de la vidéo prévue est
dans [`script-video-v1.md`](script-video-v1.md).

## 2. Passage au vrai jeu

La même neuro-évolution, branchée sur l'émulateur de `gym-super-mario-bros`
(`emu/`), plafonnait à 64 % du niveau. Elle a été remplacée par PPO (`rl/`).

## 3. PPO : progression de l'entraînement

Dernier checkpoint : 1,3 M steps (~20 min d'entraînement sur GPU Apple, MPS).
Chaque checkpoint est rejoué sur 5 parties (`python -m rl.arc`,
`runs/ppo/v1/arc/arc.json`) :

| étape | parties jouées | résultat au rejeu (5 parties) |
|---|---:|---|
| 100 k → 400 k steps | 680 → 3 300 | le mur : ~30 % du niveau, 0 drapeau sur 5 |
| 500 k | 3 800 | franchit le mur, cale plus loin |
| 600 k | 4 200 | 1 drapeau sur 5 |
| 700 k | 4 700 | 5 sur 5 |
| 800 k | 5 000 | rechute : 3 sur 5 |
| 900 k → 1,3 M | → 6 900 | 5 sur 5 à chaque checkpoint, niveau fini en 18 s |

Le premier drapeau tombe dès 66 k steps, mais par exploration : cette
politique-là ne sait pas le refaire (0 réussite sur 40 graines). La maîtrise
reproductible commence au checkpoint 700 k.

Récompense : avancer, plus une prime au drapeau. Rien pour tuer un ennemi, rien
pour un power-up ; l'agent en écrase pourtant plusieurs par partie, parce que
c'est le chemin.

`--device mps` est nettement plus rapide que le CPU (893 contre 172 steps/s
mesurés) : le goulot est le réseau, pas l'émulateur.

## 4. Pièges rencontrés

- **`PPO.load` restaure la graine enregistrée à l'entraînement.** L'émulateur NES
  étant déterministe, N évaluations « différentes » rejouent alors exactement la
  même partie (symptôme : moyenne == max partout). → `model.set_random_seed()`
  par partie, sinon les mesures ne veulent rien dire.
- **`nes_py` réécrit le même buffer numpy à chaque frame.** Sans `.copy()`, la
  vidéo entière est figée sur une seule image.
- **`ffmpeg -ss` cale sur une image-clé antérieure** : un segment peut contenir
  plus d'images que demandé. Garder les *dernières* pour finir sur l'événement.
- **L'épisode se termine à l'instant du contact**, avant l'animation de mort :
  figer sur la dernière image d'un échec donne l'illusion que Mario traverse les
  ennemis. → fondu au noir (`fade=True` dans `montage/build_ppo.py`).
