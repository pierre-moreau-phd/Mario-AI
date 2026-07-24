"""Narration du LONG (~10 min) au format studio.
Prêt pour `Montage.generate_voice(...)` : chaque (nom, texte) -> {nom}.wav.
Texte déjà « TTS-friendly » (nombres en toutes lettres, phrases pleines)."""

SEGMENTS = [
    ("cold_open",
     "Ces quatre intelligences artificielles découvrent ce niveau pour la première "
     "fois. Une seule va le finir. La seule différence entre elles, c'est jusqu'où "
     "elles voient. Alors, combien faut-il voir pour jouer à Mario ? La réponse m'a "
     "surpris deux fois."),

    ("dispositif",
     "J'ai recodé le premier niveau de Mario, et j'y ai lâché quatre IA. Elles sont "
     "identiques, même cerveau, mêmes commandes, à une chose près : la portée de leur "
     "regard. La rouge ne voit que deux cases devant elle. La verte en voit huit. "
     "Personne ne leur a expliqué les règles. Elles apprennent par évolution : à "
     "chaque génération, les meilleures se reproduisent, les pires disparaissent."),

    ("acte1_1",
     "Intuitivement, celle qui voit le plus loin devrait gagner. C'est l'inverse. Dès "
     "la toute première génération, c'est la quasi-aveugle, deux cases, qui boucle le "
     "niveau. La verte, elle, met plusieurs générations de plus."),

    ("acte1_2",
     "Plus une IA reçoit d'informations, plus elle met de temps à apprendre : voir "
     "loin, c'est un plus grand labyrinthe de possibilités à explorer. Et le plus "
     "fou : trois de ces IA ne voient même pas les ennemis. Elles les écrasent sans "
     "les voir, juste en suivant le sol. Pour un niveau qu'on apprend par cœur, voir "
     "loin est un handicap."),

    ("acte2_1",
     "Mais attendez. Apprendre un niveau, ce n'est pas jouer à Mario. C'est le "
     "mémoriser. La vraie question, c'est : et sur un niveau qu'elles n'ont jamais vu ? "
     "Alors j'ai tout recommencé. Cette fois, à chaque génération, le niveau change. "
     "Impossible de mémoriser. La seule façon de survivre, c'est d'apprendre à jouer "
     "à Mario en général."),

    ("acte2_2",
     "Puis je les teste sur quarante niveaux qu'aucune n'a jamais vus. Et là, tout "
     "s'inverse. La quasi-aveugle ne finit presque rien : elle n'avait rien compris, "
     "elle avait juste appris son niveau par cœur."),

    ("acte2_3",
     "Plus une IA voit loin, plus elle s'adapte. Deux cases : vingt-sept pour cent des "
     "niveaux réussis. Cinq cases : quarante-quatre. Huit cases : soixante et onze "
     "pour cent. La vision n'est pas une aide pour le connu. C'est une assurance "
     "contre l'imprévu."),

    ("acte3_1",
     "Donc tout voir, c'est gagner ? Non. J'avais une quatrième IA : elle voit aussi "
     "loin que la meilleure, plus elle voit les ennemis. En théorie, la mieux armée. "
     "En pratique, elle est moins bonne."),

    ("acte3_2",
     "Lui donner les yeux pour les ennemis l'a rendue moins capable. Trop "
     "d'informations ont noyé la seule qui comptait vraiment, le sol, dans un cerveau "
     "trop petit pour tout traiter. L'intelligence, ici, ce n'est pas tout voir. "
     "C'est voir ce qui compte."),

    ("cloture",
     "Une IA quasi-aveugle qui bat les autres sur son terrain, mais s'effondre "
     "ailleurs. Une IA qui voit loin et s'adapte à tout. Et une IA qui voit trop, et "
     "se perd. La perception, ce n'est pas plus, c'est juste. Selon vous, dans la "
     "vraie vie, l'IA doit-elle tout capter, ou apprendre à ignorer ? Dites-le en "
     "commentaire."),
]
