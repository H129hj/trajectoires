# Validation croisée contre validation dans le temps

> Exploratoire, non scellé. Bancs : `pipeline/44_cross_contre_temps.py` (lois de précision) et
> `pipeline/45_calibration_dans_le_temps.py` (calibration astrométrique). Configs : `configs/cross_contre_temps.json`.
> Sorties : `results/cross_contre_temps.json`, `results/calibration_dans_le_temps.json`. Commande : `make validation`.

## Pourquoi on sépare les deux

Une validation croisée tire les plis au hasard : elle répond à « le modèle généralise-t-il à des points **comme**
ceux qu'il a vus ? ». Une validation dans le temps (machine à remonter le temps, *rolling origin*) n'apprend que
sur le passé et juge sur le futur. Elle répond à la question qu'on se pose vraiment : « demain, sur des objets
qu'on n'a pas encore découverts, le modèle tiendra-t-il ? ».

Les deux coïncident seulement si les données sont échangeables : pas de dérive, pas de groupes corrélés. Chez
nous, rien de cela n'est acquis :

- **Des objets** : une cellule (objet × durée × horizon) partage son orbite, ses stations et sa géométrie avec les
  autres cellules du même objet. Les tirer au hasard, c'est voir le même objet à l'apprentissage et au test : une
  fuite.
- **Le temps** : le réseau d'observatoires, la saison et la géométrie Terre-objet changent au fil des mois.
- **La durée** : en production, on ne connaît un objet que sur un arc court. Apprendre sur des arcs longs pour
  prédire des arcs courts est une extrapolation, pas une interpolation.

On a donc rejoué les mêmes modèles sous cinq schémas, du plus permissif au plus exigeant.

## 1. Lois de précision : les sept modèles du tournoi sous cinq schémas

Données : 1 839 cellules, 179 objets (apprentissage, test à l'aveugle et réplication réunis), découverts entre
juin et novembre 2025. La date de découverte est la première mesure de l'année de désignation. Métrique : écart
absolu médian en dex entre l'erreur prédite et l'erreur vraie (plus bas = mieux).

| Schéma | Ce qu'il tient à l'écart | Cellules jugées |
|---|---|---|
| Croisée naïve | 10 plis tirés au hasard parmi les cellules | 1 839 |
| Croisée par objet | 10 plis, un objet entier dans un seul pli | 1 839 |
| Machine à remonter le temps | apprendre sur les objets découverts avant l'origine, juger sur les suivants ; origines aux quantiles 0,3 à 0,9 | 1 526 |
| Temps à rebours | apprendre sur les plus récents, juger sur les plus anciens | 1 034 |
| Extrapolation en durée | apprendre sur les arcs ≤ 2 jours, juger sur les arcs ≥ 4 jours, objets disjoints | 586 |

| Modèle | Croisée naïve | Par objet | Dans le temps | À rebours | Extrapolation en durée |
|---|---|---|---|---|---|
| Modèle nul (médiane par horizon) | 1,194 | 1,194 | 1,251 | 1,216 | 2,706 |
| **Loi v2 figée (scellée)** | **0,439** | **0,439** | **0,436** | **0,464** | **0,379** |
| v2 réajustée | 0,457 | 0,458 | 0,451 | 0,478 | 0,533 |
| v2 + nombre de nuits | 0,427 | 0,429 | 0,447 | 0,461 | 0,430 |
| v2 + nuits + stations + mesures | 0,418 | 0,421 | 0,414 | 0,460 | 0,418 |
| Régression linéaire complète | 0,453 | 0,462 | 0,467 | 0,481 | 0,557 |
| Gradient boosting (5 variables) | 0,355 | 0,427 | 0,441 | 0,437 | 0,968 |

### Ce qu'on en lit

1. **Le gradient boosting gagne seulement là où la fuite est possible.** En croisée naïve, il prend 0,08 dex
   d'avance sur la v2 (0,355 contre 0,439). Dès qu'un objet entier est tenu à l'écart, il retombe à 0,427, au
   niveau des modèles simples : il avait appris les objets, pas la loi. Dans le temps, il fait 0,441. En
   extrapolation de durée, il s'effondre à 0,968 : un arbre ne sait pas prolonger une tendance hors de la plage
   apprise, il la plafonne.
2. **La loi v2 figée est la plus stable.** Elle fait 0,436 à 0,464 sous les quatre premiers schémas, et elle est la
   meilleure en extrapolation (0,379). Elle n'a rien appris de ces données : sa forme vient de la physique
   (erreur ∝ bruit × horizon^p / durée^q). Une loi à forme physique extrapole, un modèle à forme libre interpole.
3. **La réajuster sur ces données la dégrade** (0,533 contre 0,379 en extrapolation). Les coefficients scellés,
   appris sur d'autres objets, valent mieux que ceux réappris sur des arcs courts seulement.
4. **L'écart croisée → temps mesure la fuite.** La référence est la loi v2 figée : elle n'a rien appris de ces
   données et ne peut donc pas fuir. Elle passe de 0,439 à 0,436, ce qui montre que les cellules jugées dans le temps
   ne sont pas plus dures. Le gradient boosting passe de 0,355 à 0,441 : **+0,086 dex**, perdus parce qu'il avait
   appris les objets. Le modèle nul (+0,057) n'est pas une bonne référence : il est réajusté sur un sous-ensemble où
   le mélange d'horizons diffère.
5. **Notre vraie réplication (T11) s'est faite à rebours.** La loi v2 avait été apprise sur des objets de
   septembre à novembre 2025, et répliquée sur des objets de juin à août. Le schéma « à rebours » la reproduit :
   0,464 contre 0,439, une petite dégradation, cohérente avec le verdict « réfutée de peu » (65,4 % des cellules
   à un facteur 2 près contre 70 % exigés). Attention, ce chiffre de 65,4 % est une part de **cellules** (médiane
   par cellule), alors que `facteur_2` dans `results/cross_contre_temps.json` est une part de **points**. Les deux
   ne se comparent pas directement.

### Conséquence pour le tournoi des lois

Le tournoi (`docs/tournoi-lois.md`) avait jugé en croisée par objet : c'était le bon choix, et la croisée naïve
aurait désigné le gradient boosting à tort. On ajoute une règle pour tout tournoi futur : **un candidat ne gagne
que s'il gagne aussi dans le temps et en extrapolation de durée**. Le seul usage réel de la loi est d'annoncer
l'erreur d'un objet neuf, observé sur un arc court.

## 2. Calibration astrométrique : dans la pose contre d'une nuit à l'autre

La chaîne image recalibre chaque pose contre Gaia (polynôme de degré 3, choisi par validation croisée **dans** la
pose, `docs/tournoi-images.md`). Question temporelle : une calibration apprise une nuit vaut-elle pour une autre ?

Données : le champ de développement (ZTF 520, CCD 11, quadrant 4), avec trois poses sur deux nuits et deux filtres :
19/12 zg, 21/12 zg, 21/12 zr. Étoiles Gaia isolées, positions propagées à la date de chaque pose. On mesure l'erreur
médiane sur des étoiles tenues à l'écart (5 plis).

| Schéma | Degré 2 | Degré 3 | Plage (degré 3) |
|---|---|---|---|
| Même pose (croisée) | 0,050″ | 0,050″ | 0,033 à 0,055″ |
| Autre pose, transférée brute | 9,28″ | 9,28″ | 7,81 à 10,46″ |
| **Autre pose, distorsion gardée, seule l'affine réajustée** | **0,055″** | **0,054″** | 0,035 à 0,062″ |
| Témoin : affine seule (croisée) | 0,103″ | 0,102″ | 0,099 à 0,113″ |

### Ce qu'on en lit

1. **Transférée brute, une calibration est inutilisable** (9″, cent fois pire). Ce n'est pas de la dérive : entre
   deux poses, le télescope ne pointe pas exactement au même endroit. Translation, rotation et échelle changent à
   chaque fois.
2. **La distorsion, elle, est stable d'une nuit à l'autre et d'un filtre à l'autre.** En la gardant et en ne
   réajustant que les 6 paramètres affines sur la pose cible, on obtient 0,054″, contre 0,050″ quand on recalibre
   tout. On récupère ainsi 92 % du gain de la distorsion sur le témoin affine (0,102″).
3. **Conséquence pratique** : sur une pose pauvre en étoiles (champ peu dense, nuage), on peut reprendre la
   distorsion d'une autre nuit et n'ajuster que 6 paramètres au lieu de 20. C'est une piste pour la v2 de la chaîne
   image, là où le test T12 a perdu une nuit nuageuse.
4. **Limite** : un seul champ, trois poses, deux nuits rapprochées. La stabilité sur des mois, ou après une
   intervention sur la caméra, n'est pas mesurée.

## 3. Tous nos tests : quel schéma de validation, quel risque de fuite

| Test | Ce qui est tenu à l'écart | Schéma | Risque de fuite | Ce qu'on en retient |
|---|---|---|---|---|
| Apophis, fins d'arc (validation A à E) | les observations après la coupure (2008, 2021) | **temps**, vrai futur | nul | le cas de référence de la machine à remonter le temps |
| O1, O1-bis (une nuit, aveugle) | des objets jamais vus, graine par cas | par objet | faible : objets disjoints, même période | à rejouer dans le temps si on refait un tirage |
| T1, loi à l'aveugle | 20 objets tirés au hasard parmi 80 | par objet | faible ; pas temporel | v2 corroborée à la limite |
| T11, réplication de la loi | 100 objets découverts **avant** l'apprentissage | **temps, à rebours** | nul ; la dérive est mesurée | réfutée de peu ; l'écart à rebours (section 1) l'explique en partie |
| T2, honnêteté de l'ellipse | les observations **futures** de chaque objet | **temps**, dans chaque objet | nul | H1 tenue, H2 réfutée |
| T3, vérité indépendante | les stations partagées | par station | à contrôler : c'était l'objet du test | tenu |
| Tournoi des lois | un objet entier par pli | par objet, **et maintenant temps et durée** | la croisée naïve aurait fui de 0,08 dex | v2 conservée |
| Tournoi des orbites (T13) | 15 objets, les mêmes pour tous | par objet ; la prédiction porte sur le futur de chaque objet | faible | pas de gagnant net |
| Tournoi des images, degré de calibration | des étoiles dans la même pose | **croisée** dans la pose | modéré : même pose, mêmes conditions | confirmé : la distorsion se transfère (section 2) |
| T12, chaîne image | 8 quadrants-nuits jamais vus, après le développement | **temps** et champ disjoints | faible | H2 tenue, défaut de protocole (nuit nuageuse) découvert |
| Des pixels à l'orbite (M25, réplication 43) | les positions JPL après la fenêtre d'ajustement | **temps**, vrai futur | nul | 1 objet ; réplication préenregistrée en cours |

Règle pour la suite : un test qui juge une **prédiction** se fait dans le temps. Une validation croisée ne sert qu'à
régler des hyperparamètres (degré de calibration, régularisation). Si elle le fait, elle tient à l'écart des groupes
entiers : objet, pose, nuit.
