# Montage

Scripts qui transforment les parties enregistrées en vidéos : texte et compteurs
rendus avec pygame, encodage avec ffmpeg.

- `build_ppo.py` — le short vertical (9:16, environ 60 s, sans voix) de la partie
  PPO, monté sur les clips produits par `rl/arc.py` (`runs/ppo/v1/arc/`) et sur
  leurs chiffres mesurés (`arc.json`).
  Usage : `python montage/build_ppo.py [sortie.mp4]`
- `build_cut.py`, `build_short.py`, `build_long.py` et `voice_*.py` — montage de
  la première version (moteur maison, neuro-évolution), avec une narration
  prévue en synthèse vocale. Le script de cette vidéo est dans
  [`../docs/script-video-v1.md`](../docs/script-video-v1.md). Conservés pour référence.

La musique vient d'une bibliothèque personnelle facultative (`studio`, chemin
donné par la variable `STUDIO_PATH`) ; sans elle, les vidéos sont produites sans
musique.
