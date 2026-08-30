# Montage

> **⚠️ À JOUR (2026-08-27) : le montage de l'épisode est `montage/build_ppo.py`**
> — short 9:16 de 60 s, **sans voix** (texte + musique `studio`), monté sur les
> clips d'arc PPO (`runs/ppo/v1/arc/`). Sortie : `runs/mario_ppo_short.mp4`,
> package de publication dans `runs/publish/`.
>
> Tout ce qui suit concerne l'**ancien montage** (thèse « portée de vision »,
> moteur maison, `build_cut.py` / `build_short.py` / `build_long.py`) et n'est
> conservé que pour le pipeline **voix XTTS**, réutilisable si on refait une
> version parlée. Cf `README.md` à la racine.

---

## (legacy) État & reprise

**Statut : EN PAUSE, en attente de la voix off** (PC GPU à rallumer, ou TTS local à
réparer). Tout le reste est prêt.

## Prêt
- Script complet : `../SCRIPT.md` (long 3 actes + 2 shorts).
- Narration au format studio : `voice_long.py` (SEGMENTS) · `voice_shorts.py` (SHORT_A / SHORT_B).
- Clips gameplay rendus : `../runs/act1_learn.mp4` (Act 1) · `../runs/generalize.mp4` (Act 2).
- Lib de montage repérée : `~/Projets/videos/tiktok-ia-playbook/studio` (Montage, captions, overlays, music, export).

## Reprise (quand le GPU est up)
1. **Démarrer la voix** — option sidecar GPU (recommandée) :
   - Sur `desktop-ihf2o4l`, lancer le serveur TTS ; vérifier `http://desktop-ihf2o4l:8020` (Tailscale).
   - Générer les wav depuis les segments (via `studio/tts_remote.py --voice <clone>`), sortie dans `runs/voice/{nom}.wav`.
   - *(Alternative : réparer le XTTS local — épingler un `transformers` compatible coqui-tts 0.27 — puis `Montage.generate_voice("voice_long.py", python_bin=<venv>, speaker="Damien Black")`.)*
2. **Écrire les build scripts** `build_long.py` / `build_short.py` (modèle : `~/Projets/videos/Pacman-AI/build.py`) :
   - beats timés sur les wav (`m.seg(nom)`), fond = clip gameplay décodé via `imageio`,
     `scene.cinematic` + `overlays.subtitle` (captions `align` sur le wav), cartes de stats
     (27/44/71 %, 🟩 71 vs 🟨 43) via `overlays`/`motion.count_up`.
   - LONG : **Platform 16:9 custom** (`studio.export.Platform(key="youtube", width=1920, height=1080, hard_max=1200)`).
   - SHORTS : 9:16 (`youtube_shorts`, `tiktok`) — gameplay 16:9 en bande + texte au-dessus/dessous.
3. **Audio + export** : `m.assemble_audio(order, music_make=music.make, sfx=[...])` puis `m.export([...], audio, "runs", name=...)`.

## Encore à produire (au montage, sans voix)
- Carte « champ de vision » (schéma 2/5/8 cases devant le perso).
- Carte de scores animée.
- Polish caméra : plan large « départ groupé » pour dramatiser les morts précoces.
