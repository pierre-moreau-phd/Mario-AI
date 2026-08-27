# Mario × PPO — à publier

## Fichiers
- `runs/publish/mario_tiktok.mp4`
- `runs/publish/mario_youtube_shorts.mp4` (identique)
- Miniatures : `miniature.png` (le drapeau, reco) · `miniature_alt.png` (le tâtonnement du début)

**Specs** : 1080×1920, 30 fps, **60,6 s**, h264 + aac, **−14,4 LUFS** (true peak −1,2 dBTP), 14,6 Mo.
⚠️ 60,6 s : OK pour Shorts (limite 3 min) et TikTok. Si tu veux rester sous la barre des 60 s, dis-le, je recoupe.

## Titre
`6 900 parties pour finir le premier niveau de Mario`

Variantes (mot-clé en tête, enjeu et non processus — cf `studio/TITLES.md`) :
- `Une IA apprend Mario — et bloque 3 300 parties au même endroit`
- `Mario : l'IA a mis 6 900 parties à toucher le drapeau`

## Description
Une IA découvre Super Mario Bros sans notice : elle ne voit que l'écran, et sa
seule consigne est d'avancer. Rien ne la récompense pour tuer un ennemi ou
prendre un power-up. Il lui faut 3 300 parties pour franchir le mur du milieu du
niveau, puis elle régresse, puis elle finit 1-1 en 18 secondes — cinq fois sur cinq.

Entraînement : PPO (réseau convolutif sur les pixels), 1,3 million de décisions,
environ 20 minutes de calcul.

`#IA #intelligenceartificielle #mario #jeuvideo #retrogaming #machinelearning #code`
(YouTube : ajouter `#Shorts`)

## Commentaire à épingler (obligatoire — 0 commentaire sur toutes les vidéos)
> Elle n'a jamais vu une règle du jeu : juste l'image à l'écran, et un signal qui
> monte quand elle avance vers la droite. Les ennemis qu'elle écrase ne lui
> rapportent rien — c'est juste le chemin le plus court.
> Quel jeu je lui fais apprendre ensuite ?

## Les chiffres cités, et leur source
| affirmation dans la vidéo | mesure | où |
|---|---|---|
| « partie 1 : elle tâtonne », 21 % du niveau | x=683 sur 3161 | politique non entraînée, `runs/ppo/v1/hasard.zip` |
| « 6 réussites en 3 300 parties » (le mur) | ép. 3275, 6 drapeaux cumulés | `runs/ppo_v1.log`, 396 000 steps |
| « elle touche le drapeau : 1 partie sur 5 » | 1/5 au rejeu | `runs/ppo/v1/arc/arc.json`, ckpt 600 k |
| « puis tout s'enchaîne : 5 parties sur 5 » | 5/5 au rejeu | idem, ckpt 700 k |
| « elle régresse : 2 parties sur 5 échouent » | 3/5 drapeaux | idem, ckpt 800 k |
| « 18 secondes, du début au drapeau » | 1080 frames à 60 fps | `runs/ppo/v1/arc/ckpt_1299948_steps.mp4` |
| « 6 900 parties » | ép. 6893 | `runs/ppo_v1.log`, 1 296 000 steps |
| « % du niveau en moyenne » (la barre) | x moyen sur 5 parties | `arc.json` (drapeau à x=3161) |

## ⚠️ Droits / Content ID — à lire avant de publier
La vidéo montre **le vrai Super Mario Bros émulé** (ROM Nintendo), suite au pivot
du 05/08 qui a abandonné notre moteur maison. C'est ce qui rend le résultat
crédible, mais :
- **YouTube** : Nintendo est un ayant droit actif sur Content ID. Revendication
  probable → au pire monétisation redirigée ou blocage régional, rarement un strike
  pour du gameplay commenté/transformé. Le montage (analyse, chiffres, overlays)
  joue en faveur du caractère transformatif, sans garantie.
- **TikTok** : nettement plus permissif en pratique sur le gameplay rétro.
- **Décision à prendre** : publier tel quel (ce que font les chaînes IA×jeu), ou
  publier d'abord sur TikTok et observer. Aucun de nos épisodes précédents n'était
  concerné — ils utilisaient nos propres moteurs.

## Après publication
- Répondre aux commentaires dans la première heure (conversion abonné).
- Reporter le lot dans `studio/STRATEGY.md` (vues, rétention, stayed-to-watch).
- La question de fin sert d'input éditorial : noter les jeux proposés pour le prochain épisode.
