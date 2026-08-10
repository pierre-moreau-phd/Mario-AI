# Mario-AI — « Jusqu'où faut-il voir pour jouer à Mario ? »

Des IA apprennent à jouer à un platformer (recréation fidèle de World 1-1, **nos
primitives / assets libres — aucun asset Nintendo**) par **neuroévolution**, avec
une seule variable : **la portée de vision**. Épisode de la série IA × jeu vidéo.

## État (2026-08-09) — ⏸️ EN PAUSE (pivot vers le VRAI Mario)

**Deux étages dans ce repo :**

**A) `emu/` — le VRAI Mario (émulateur `gym-super-mario-bros`) ← direction actuelle.**
Pierre a demandé l'authenticité (le Mario maison butait : auto-avance, tracé
approximatif, trop facile). Le vrai jeu règle tout : 1-1 au pixel près, vraies
commandes, vraie difficulté. **Validé** :
- ✅ Émulateur fonctionne (`emu/marioenv.py`) · observation = grille de tuiles lue
  en RAM façon MarI/O, **vérifiée à l'image** (`emu/obs.py`, `emu/verify_obs.py`).
- ✅ Neuroévolution sur le vrai 1-1 (`emu/train_mario.py`) : **vrai arc
  d'apprentissage** (random meurt ~5 % → warm-start + fitness enrichie
  [distance + kills/pièces + power-ups] → **x≈2011 / ~64 %**, ~9 ennemis tués).
- ✅ Capture du vrai jeu en MP4 (`emu/render_mario.py`) → `runs/mario_champ.mp4`.
- ⏸️ **PAUSE** : finir le 1-1 à 100 % par neuroévolution demande beaucoup de
  générations (mur double-Goomba + trou vers x≈1509) → **risque de faire traîner
  la vidéo** (préoccupation Pierre). Le champion (`runs/mario_champ.npz`) est
  checkpointé à chaque génération ; relancer `python -m emu.train_mario 60 200`
  (warm-start auto) le pousse plus loin.
- **Décision ouverte à la reprise** : (a) plus de calcul pour finir 1-1, ou
  (b) accepter un run partiel (~64 %) comme matière vidéo, ou (c) revoir l'angle.
- ⚠️ Émulateur = mono-joueur → **plus de nuée multi-agents** ; visuels =
  playthroughs solo + arc d'apprentissage (style Code Bullet / MarI/O).

**B) `engine/` + `montage/` — l'ancien Mario MAISON (legacy, conservé).**
Moteur maison + expériences de perception + clips + script/voix. La **thèse**
(sweet-spot de perception) et le **pipeline de montage** (studio, voix XTTS
réparée) restent réutilisables. Détail montage : [`montage/README.md`](montage/README.md).

## Ce que montre l'expérience
- **Sur le niveau appris (1-1)** : la vision ne sert à rien — la quasi-aveugle
  (2 cases) maîtrise le niveau **la première**, celle qui voit le plus **en dernier**
  (plus d'entrées = évolution plus lente).
- **Sur des niveaux jamais vus** (domaine randomisé, 3 graines) : la **profondeur
  de vision du terrain** décide la généralisation — 2 → 27 %, 5 → 44 %, 8 → 71 %
  de niveaux inédits franchis.
- **Twist** : donner *en plus* la vue des ennemis **dégrade** (43 % vs 71 %) —
  trop d'info noie un petit cerveau. *(À nuancer : ennemis encodés dans la même
  grille que le décor.)*

## Structure
- `engine/` — moteur (physique Mario : élan, saut variable, stomp) + entités
  typées (Goomba, Koopa + carapace, Piranha) + niveaux (`level_1`, `random_level`).
- `ai/` — neuroévolution numpy pur : `policy.py` (MLP), `evolve.py` (GA élite + hall-of-fame).
- `train.py` — entraîne une variante sur 1-1 · `train_all.py` — les 4 + trajectoires/gén.
- `train_general.py` — expérience domaine randomisé (généralisation).
- `eval_generalization.py` — test des champions sur niveaux inédits.
- `render/` — rendu multi-fantômes (Act 1 apprentissage, Act 2 généralisation).

## Lancer
```bash
SDL_VIDEODRIVER=dummy python smoke_test.py          # sanity : un agent scripté finit 1-1
python train_all.py 60 60                            # entraîne les 4 variantes sur 1-1
python train_general.py                              # expérience généralisation
python -m render.render_generalize                   # rend le plan Act 2
```
