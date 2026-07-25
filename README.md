# Mario-AI — « Jusqu'où faut-il voir pour jouer à Mario ? »

Des IA apprennent à jouer à un platformer (recréation fidèle de World 1-1, **nos
primitives / assets libres — aucun asset Nintendo**) par **neuroévolution**, avec
une seule variable : **la portée de vision**. Épisode de la série IA × jeu vidéo.

## État (2026-07-25) — ⏸️ en pause avant montage
Code, expériences et **2 vidéos-preuve** faits. Il ne reste que le **montage narré**,
en pause en attendant la voix off (PC GPU à rallumer).
👉 **Reprise** : tout est décrit dans [`montage/README.md`](montage/README.md).
- ✅ Moteur (physique Mario + Goomba / Koopa+carapace / Piranha) · **World 1-1 recréé**
- ✅ Neuroévolution · thèse chiffrée (voir ci-dessous)
- ✅ Preuves : `runs/act1_learn.mp4`, `runs/generalize.mp4` (skin **Kenney CC0**)
- ✅ Script + narration au format studio (`SCRIPT.md`, `montage/`)
- ⏸️ Montage long ~10 min + 2 shorts — attend la voix off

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
