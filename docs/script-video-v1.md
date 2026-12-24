# Script — « Jusqu'où faut-il voir pour jouer à Mario ? »

Format : **long ~10 min** (essai, façon The Great Review) + **2 shorts** dérivés.
Voix off FR, sous-titres burnés, musique douce duckée. Labels grand public.
Thèse (chiffrée, honnête) : sur un niveau appris la vision ne sert à rien ; sur
l'inconnu la profondeur de vision décide ; mais trop voir nuit.

Variantes (couleur = personnage) : 🟥 voit 2 cases · 🟦 5 · 🟩 8 · 🟨 8 + voit les ennemis.

---

## LONG (~10 min)

### 0. Cold open — le résultat d'abord (0:00–0:20)
*Visuel : le plan Act 2 (generalize.mp4). 4 IA sur un niveau jamais vu ; la verte file jusqu'au drapeau, les autres meurent.*
> « Ces quatre intelligences artificielles découvrent ce niveau pour la première fois.
> Une seule va le finir. La seule différence entre elles… c'est **jusqu'où elles voient**.
> Alors, combien faut-il voir pour jouer à Mario ? La réponse m'a surpris deux fois. »

### 1. Le dispositif (0:20–1:30)
*Visuel : le jeu maison, les 4 persos colorés côte à côte, on montre le « champ de vision » de chacun (2 / 5 / 8 cases devant).*
> « J'ai recodé le premier niveau de Mario, et j'y ai lâché quatre IA. Elles sont
> **identiques** — même cerveau, mêmes commandes — à une chose près : la portée de
> leur regard. La rouge ne voit que deux cases devant elle. La verte en voit huit.
> Personne ne leur a expliqué les règles. Elles apprennent par **évolution** :
> à chaque génération, les meilleures se reproduisent, les pires disparaissent. »

### 2. ACTE 1 — « Sur le niveau appris, la vision ne décide rien » (1:30–3:15)
*Visuel : act1_learn.mp4 — au fil des générations, les 4 finissent le niveau.*
> « Première surprise : sur ce niveau-là, la portée de vision ne change presque
> rien. En quelques générations, elles le bouclent **toutes** — deux cases comme
> huit, à une poignée de générations près. On pourrait croire que voir loin ne
> sert à rien. »
*Beat : compteur "1re victoire" 🟩 gén 1 · 🟥 gén 2 · 🟦 gén 3 · 🟨 gén 9 (celle qui voit AUSSI les ennemis apprend en dernier).*
> « Et le plus troublant : trois de ces IA **ne voient même pas les ennemis**.
> Elles les écrasent sans les voir, juste en suivant le sol. Alors, la vision,
> vraiment inutile ? C'est ce que je croyais. Sauf qu'apprendre **un** niveau, ce
> n'est pas jouer à Mario. C'est le mémoriser. »

### 3. ACTE 2 — « L'inconnu change tout » (3:30–6:30)
*Visuel : transition. Un niveau généré aléatoirement, jamais vu.*
> « Mais attendez. Apprendre UN niveau, ce n'est pas jouer à Mario. C'est le
> mémoriser. La vraie question, c'est : et sur un niveau qu'elles n'ont **jamais** vu ? »
*Beat : on ré-entraîne sur des niveaux qui changent à chaque fois (domaine randomisé), puis test sur 40 niveaux inédits.*
> « Alors j'ai tout recommencé. Cette fois, à chaque génération, le niveau **change**.
> Impossible de mémoriser. La seule façon de survivre, c'est d'apprendre à jouer à
> Mario **en général**. Puis je les teste sur quarante niveaux qu'aucune n'a jamais vus. »
*Visuel : generalize.mp4 + carte de scores qui monte.*
> « Et là, tout s'inverse. La quasi-aveugle ne finit presque rien : elle n'avait
> rien compris, elle avait juste appris son niveau par cœur. Plus une IA voit loin,
> plus elle s'adapte : deux cases, vingt-sept pour cent des niveaux réussis. Cinq
> cases, quarante-quatre. Huit cases : **soixante et onze pour cent**. »
> « La vision n'est pas une aide pour le connu. C'est une **assurance contre
> l'imprévu**. »

### 4. ACTE 3 — « Mais trop voir nuit » (6:30–8:30)
*Visuel : la 🟨 (voit tout, ennemis compris) mise en avant.*
> « Donc tout voir, c'est gagner ? Non. J'avais une quatrième IA : elle voit aussi
> loin que la meilleure, **plus** elle voit les ennemis. En théorie, la mieux armée.
> En pratique… la voilà. »
*Beat : 🟩 71 % vs 🟨 43 %.*
> « Elle est **moins bonne**. Lui donner les yeux pour les ennemis l'a rendue moins
> capable. Trop d'informations ont noyé la seule qui comptait vraiment — le sol —
> dans un cerveau trop petit pour tout traiter. »
*Honnêteté à l'écran (VÉRIFIÉ) : on a testé un encodage « propre » (canal ennemis séparé) → c'est ENCORE PIRE (30 %). Pas un bug d'encodage : c'est la DIMENSION. Plus d'entrées = plus dur à exploiter pour un petit cerveau qui apprend par évolution, et le signal utile (le sol) se noie. Caveat : vrai pour CE régime (petit réseau + évolution + budget fixe) ; un gros réseau par gradient pourrait exploiter l'info en plus.*
> « L'intelligence, ici, ce n'est pas tout voir. C'est voir **ce qui compte**. »

### 5. Clôture (8:30–9:30)
> « Une IA quasi-aveugle qui bat les autres sur son terrain, mais s'effondre ailleurs.
> Une IA qui voit loin et s'adapte à tout. Et une IA qui voit trop, et se perd.
> La perception, ce n'est pas plus, c'est **juste**. »
> « Selon vous — dans la vraie vie, l'IA doit-elle tout capter, ou apprendre à ignorer ?
> Dites-le en commentaire. »

---

## SHORT A — « Un niveau jamais vu » (~50 s, punch = Acte 2)
*Hook 0-3s : generalize.mp4, la verte file, une autre meurt.*
> « Ces IA découvrent ce niveau pour la première fois. Une seule va le finir. »
> « Elles sont identiques — sauf jusqu'où elles voient. La rouge : deux cases.
> La verte : huit. »
> « La rouge a juste mémorisé son entraînement : sur du neuf, elle s'effondre.
> La verte, elle, a vraiment appris à voir venir. »
> « Deux cases : vingt-sept pour cent des niveaux. Huit cases : soixante et onze.
> Voir loin, c'est une assurance contre l'imprévu. »
> « Mais il y a un piège… (→ short B). Quel jeu je teste ensuite ? »

## SHORT B — « Je lui ai donné des yeux, elle est devenue nulle » (~45 s, twist = Acte 3)
*Hook : la 🟨 qui voit les ennemis… et se plante.*
> « J'ai donné à cette IA la vue des ennemis. Elle est devenue **moins** bonne. »
> « Sans les voir : soixante et onze pour cent des niveaux réussis. En les voyant :
> quarante-trois. »
> « Trop d'informations ont noyé la seule qui comptait — le sol — dans un cerveau
> trop petit. »
> « L'intelligence, ce n'est pas tout voir. C'est voir ce qui compte. Abonne-toi
> si ça t'a retourné le cerveau. »

---

## Clips à produire (rendu)
- ✅ `runs/act1_learn.mp4` — apprentissage sur le 1-1 fidèle (gén 0/1/3/9).
- ✅ `runs/shared_race.mp4` — **course partagée** : 4 IA, 1 monde, **vraies collisions** (Act 2 / cold open).
- ✅ `runs/generalize.mp4` — variante « fantômes » (runs séparés) — garder pour les cartes de stats.
- ⬜ Carte de vision (schéma 2/5/8 cases devant le perso).
- ⬜ Carte de scores animée (27/44/71 % ; 🟩 71 vs 🟨 43).
- ⬜ Polish caméra : plan large « départ groupé » pour dramatiser les morts précoces.
