"""Narration des 2 SHORTS au format studio (segments -> {nom}.wav).
Deux configs séparées : SHORT_A (Acte 2, l'inconnu) et SHORT_B (Acte 3, le twist).
Importer la bonne liste comme SEGMENTS lors de la génération.
"""

SHORT_A = [
    ("a_hook",
     "Ces IA découvrent ce niveau pour la première fois. Une seule va le finir."),
    ("a_setup",
     "Elles sont identiques, sauf jusqu'où elles voient. La rouge : deux cases. "
     "La verte : huit."),
    ("a_reveal",
     "La rouge a juste mémorisé son entraînement : sur du neuf, elle s'effondre. "
     "La verte, elle, a vraiment appris à voir venir."),
    ("a_stat",
     "Deux cases : vingt-sept pour cent des niveaux. Huit cases : soixante et onze. "
     "Voir loin, c'est une assurance contre l'imprévu."),
    ("a_cta",
     "Mais il y a un piège. Quel jeu je teste ensuite ?"),
]

SHORT_B = [
    ("b_hook",
     "J'ai donné à cette IA la vue des ennemis. Elle est devenue moins bonne."),
    ("b_stat",
     "Sans les voir : soixante et onze pour cent des niveaux réussis. En les voyant : "
     "quarante-trois."),
    ("b_why",
     "Trop d'informations ont noyé la seule qui comptait, le sol, dans un cerveau "
     "trop petit."),
    ("b_cta",
     "L'intelligence, ce n'est pas tout voir. C'est voir ce qui compte. Abonne-toi si "
     "ça t'a retourné le cerveau."),
]

# Choisir la liste à générer :
SEGMENTS = SHORT_A
