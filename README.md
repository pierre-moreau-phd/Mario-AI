# Mario-AI — « Une IA apprend à finir Mario »

Une IA apprend à terminer **World 1-1** de Super Mario Bros à partir des seuls
pixels de l'écran, par apprentissage par renforcement (**PPO**). Épisode de la
série IA × jeu vidéo.

## État (2026-08-27) — ✅ L'IA FINIT LE NIVEAU

Entraînement arrêté à **1,27 M steps** (~20 min sur MPS) :

| étape | parties jouées | résultat au rejeu (5 parties) |
|---|---:|---|
| politique non entraînée | 0 | meurt à 21 % du niveau |
| 100 k → 400 k steps | 680 → 3 300 | **le mur** : ~30 % du niveau, 0 drapeau sur 5 |
| 500 k | 3 800 | franchit le mur, cale plus loin |
| 600 k | 4 200 | **1 drapeau sur 5** |
| 700 k | 4 700 | **5 sur 5** |
| 800 k | 5 000 | **rechute : 3 sur 5** |
| 1,3 M | 6 900 | 5 sur 5, niveau fini en **18 s** |

Le premier drapeau tombe dès **66 k steps**, mais par exploration : cette
politique-là ne sait pas le refaire (0 réussite sur 40 graines). La maîtrise
reproductible commence au checkpoint 700 k.

Récompense : **avancer, plus une prime au drapeau**. Rien pour tuer un ennemi,
rien pour un power-up — elle écrase quand même 5 ennemis par partie, parce que
c'est le chemin.

## Structure

**`rl/` — le stack actuel** (PPO sur le vrai jeu émulé)
- `env.py` — 7 actions, frame-skip 4 avec max sur 2 frames (anti-flicker NES),
  gris 84×84, reward native/10 + prime au drapeau. `frame_hook` = capture de
  chaque frame émulée pour un rendu fluide.
- `train.py` — PPO CnnPolicy, 12 envs parallèles, checkpoints tous les 100 k.
- `play.py` — rejoue un modèle et le filme (60 fps, vitesse réelle).
- `arc.py` — rejoue tous les checkpoints sur N graines → stats + un clip par étape.

**`montage/build_ppo.py`** — le short 9:16 (60 s, sans voix, musique `studio`).

**Legacy conservé** (thèse « portée de vision » abandonnée, cf historique git) :
`engine/` + `ai/` + `train*.py` + `render/` (Mario maison, neuroévolution) et
`emu/` (neuroévolution sur l'émulateur, plafonnait à 64 % du niveau).

## Lancer

```bash
python -m rl.train --steps 1300000 --envs 12 --device mps --name v1   # entraîner
python -m rl.play runs/ppo/v1/ckpt_1299948_steps.zip --out partie.mp4 # filmer
python -m rl.arc runs/ppo/v1 --episodes 5                             # l'arc complet
python montage/build_ppo.py                                           # le montage
```

⚡ **Toujours `--device mps`** : 893 fps contre 172 en CPU sur M4 Max (le goulot
est le réseau, pas l'émulateur). 5 M steps passent d'une nuit à 1 h 45.

## Pièges rencontrés (ne pas les refaire)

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
  ennemis. → fondu au noir (`fade=True` dans `build_ppo.py`).

## Publication

`runs/publish/` contient les mp4 (TikTok + YouTube Shorts, −14,4 LUFS), les
miniatures, les métadonnées et `PUBLISH.md` (titre, description, commentaire à
épingler, et la **table chiffre → source** de chaque affirmation de la vidéo).

⚠️ **Droits** : contrairement aux épisodes précédents (moteurs maison), cette
vidéo montre le **vrai jeu émulé**, ROM Nintendo. Revendication Content ID
probable sur YouTube → publier d'abord en **non répertorié**, la revendication
n'apparaissant qu'après l'upload. Détails dans `runs/publish/PUBLISH.md`.
