# Tournoi des modèles de la loi de précision

Question : quel modèle prédit le mieux l'erreur réelle de prédiction d'un géocroiseur **jamais vu** ?
Script : `pipeline/41_tournoi_lois.py`. Données : `results/tournoi_lois.json`. Statut : exploratoire, sans préenregistrement.

**Données.** Toutes les cellules déjà mesurées : 1 839 cellules (durée × horizon) sur 179 objets. Elles viennent de
l'apprentissage (60 objets), du test (20) et de la réplication (99).

**Protocole.** Validation croisée à 10 plis **par objet** : aucun objet n'est à la fois en apprentissage et en
évaluation, et les plis sont les mêmes pour tous les candidats. On mesure l'écart absolu médian en dex, c'est-à-dire en
log₁₀ de l'erreur. Les intervalles viennent d'un bootstrap sur les objets (2 000 tirages).

| Candidat | Écart médian (dex) | IC 95 % | À un facteur 2 | À un facteur 10 | Biais | Gain contre la v2 figée (IC 95 %) |
|---|---|---|---|---|---|---|
| v2 + nuits + stations + mesures | 0,418 | 0,387 à 0,458 | 37 % | 84 % | +0,03 | −0,008 à +0,054 |
| Gradient boosting (5 variables) | 0,422 | 0,390 à 0,464 | 38 % | 84 % | 0,00 | −0,016 à +0,055 |
| v2 + nombre de nuits | 0,425 | 0,399 à 0,473 | 38 % | 83 % | +0,02 | −0,014 à +0,037 |
| **Loi v2 figée (scellée)** | **0,439** | 0,414 à 0,477 | 36 % | 82 % | −0,01 | référence |
| v2 réajustée, même forme | 0,455 | 0,420 à 0,496 | 36 % | 82 % | +0,04 | −0,027 à +0,001 |
| Régression linéaire complète | 0,461 | 0,429 à 0,498 | 33 % | 82 % | +0,06 | −0,054 à +0,012 |
| Modèle nul (médiane par horizon) | 1,193 | 1,105 à 1,264 | 12 % | 43 % | +0,01 | −0,81 à −0,67 |

## Ce que ça dit

1. **Aucun candidat ne bat la v2 figée de façon prouvée.** Tous les intervalles de gain contiennent zéro. Ajouter le nombre de
   nuits, les stations ou le nombre de mesures gagne au mieux 0,02 dex, dans le bruit.
2. **L'apprentissage automatique ne fait pas mieux que la forme physique.** Le gradient boosting fait jeu égal avec une
   loi à quatre paramètres. La forme, plancher de bruit plus loi de puissance du rapport horizon / durée, capte déjà
   ce que les variables d'observation savent.
3. **Réajuster la v2 sur plus de données ne l'améliore pas** en validation croisée (0,455 contre 0,439). La v2 n'était
   pas surajustée à ses 60 objets d'origine.
4. **La limite vient de l'objet.** La moitié de la variance des résidus est propre à chaque objet (0,47 entre objets,
   0,47 dans un objet). Si l'on connaissait le décalage propre à chaque objet, l'écart tomberait à 0,375. Mais ce
   décalage n'est pas stable : appris sur les premiers jours (L ≤ 2,5 j) et appliqué ensuite, il dégrade la
   prédiction (0,481 contre 0,356 sans correction).
5. **Conséquence pour la v3.** Il faut des variables propres à l'objet et à sa géométrie : distance à la Terre, angle
   de phase, vitesse angulaire, magnitude absolue H. Plus de complexité sur les variables d'observation ne sert à rien.
   La réplication est le cas le plus dur pour tous les candidats (0,49 à 0,53 dex).
