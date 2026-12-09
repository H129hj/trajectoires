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
absolu médian en dex entre l'erreur prédite et l'erreur vraie (plus bas = mieux), avec un intervalle à 95 % par
bootstrap **sur les objets** (1 000 tirages ; les cellules d'un même objet ne sont pas indépendantes).

| Schéma | Ce qu'il tient à l'écart |
|---|---|
| Croisée naïve | 10 plis tirés au hasard parmi les cellules |
| Croisée par objet | 10 plis, un objet entier dans un seul pli |
| Machine à remonter le temps | apprendre sur les objets découverts avant l'origine, juger sur les suivants ; origines aux quantiles 0,3 à 0,9 |
| Temps à rebours | apprendre sur les plus récents, juger sur les plus anciens |
| Extrapolation en durée | apprendre sur les arcs ≤ 2 jours, juger sur les arcs ≥ 4 jours, objets disjoints |

**Attention, piège corrigé le soir du 09/12.** La loi v2 « figée » n'est pas extérieure à ces données : ses
coefficients ont été appris sur les 60 objets de la phase d'apprentissage, qui font 903 des 1 839 cellules. La juger
sur ces cellules-là la favorise (0,42 sur ses objets contre 0,47 sur les autres). La comparaison équitable est donc
celle du **second tableau** : tous les modèles, sur les mêmes plis, jugés seulement sur les cellules d'objets que la
v2 n'a jamais vus (test et réplication, 119 objets).

**Toutes les cellules** (1 839 ; 1 526 dans le temps ; 1 034 à rebours ; 586 en extrapolation) :

| Modèle | Croisée naïve | Par objet | Dans le temps | À rebours | Extrapolation en durée |
|---|---|---|---|---|---|
| Modèle nul (médiane par horizon) | 1,194 | 1,194 | 1,251 | 1,216 | 2,706 |
| Loi v2 figée (favorisée ici) | 0,439 | 0,439 | 0,436 | 0,464 | 0,379 |
| v2 réajustée | 0,457 | 0,458 | 0,451 | 0,478 | 0,533 |
| v2 + nombre de nuits | 0,427 | 0,429 | 0,447 | 0,461 | 0,430 |
| v2 + nuits + stations + mesures | 0,418 | 0,421 | 0,414 | 0,460 | 0,418 |
| Régression linéaire complète | 0,453 | 0,462 | 0,467 | 0,481 | 0,557 |
| Gradient boosting (5 variables) | 0,355 | 0,427 | 0,441 | 0,437 | 0,968 |

**Comparaison équitable : cellules d'objets jamais vus par la v2** (936 ; 623 ; 640 ; 267), intervalle à 95 % :

| Modèle | Croisée naïve | Par objet | Dans le temps | À rebours | Extrapolation en durée |
|---|---|---|---|---|---|
| Modèle nul | 1,29 [1,17-1,42] | 1,29 [1,16-1,41] | 1,32 [1,18-1,48] | 1,33 [1,14-1,50] | 2,61 [2,46-2,73] |
| Loi v2 figée | 0,47 [0,42-0,54] | 0,47 [0,42-0,54] | 0,50 [0,42-0,58] | 0,49 [0,43-0,55] | **0,40 [0,33-0,47]** |
| v2 réajustée | 0,48 [0,42-0,54] | 0,48 [0,43-0,55] | 0,51 [0,43-0,59] | 0,50 [0,44-0,55] | 0,56 [0,43-0,70] |
| v2 + nombre de nuits | 0,47 [0,41-0,53] | 0,46 [0,41-0,52] | 0,49 [0,44-0,55] | 0,51 [0,42-0,58] | 0,47 [0,36-0,54] |
| v2 + nuits + stations + mesures | 0,45 [0,42-0,50] | 0,46 [0,42-0,50] | 0,46 [0,39-0,51] | 0,49 [0,44-0,55] | 0,48 [0,38-0,60] |
| Régression linéaire complète | 0,48 [0,44-0,53] | 0,48 [0,44-0,53] | 0,49 [0,43-0,56] | 0,51 [0,47-0,57] | 0,65 [0,57-0,80] |
| Gradient boosting | **0,38 [0,34-0,42]** | 0,45 [0,41-0,50] | 0,48 [0,42-0,55] | 0,46 [0,41-0,51] | 1,01 [0,89-1,22] |

### Ce qu'on en lit (lecture corrigée)

1. **La croisée naïve gonfle le gradient boosting, et c'est la conclusion la plus solide.** Sur les mêmes cellules,
   il passe de 0,38 en croisée naïve à 0,45 dès qu'un objet entier est tenu à l'écart : +0,075 dex, que les
   intervalles séparent à peine mais que les deux tableaux montrent dans le même sens. En croisée naïve, il paraît le
   meilleur modèle, nettement ; ailleurs, il ne l'est plus. Il avait appris les objets, pas la loi.
2. **En extrapolation de durée, le gradient boosting s'effondre**, et les intervalles ne se recouvrent pas : 1,01
   [0,89-1,22] contre 0,40 [0,33-0,47] pour la v2 figée. Un arbre ne prolonge pas une tendance hors de la plage
   apprise, il la plafonne. La v2, de forme physique (erreur ∝ horizon^p / durée^q), prolonge.
3. **Dans le temps, aucun modèle autre que le modèle nul ne se détache.** Les intervalles se recouvrent tous (0,46
   à 0,51). Nous avions écrit plus tôt que la v2 figée « restait la meilleure » sous tous les schémas : c'était faux,
   parce qu'on la jugeait en partie sur ses propres objets d'apprentissage. Le meilleur point dans le temps est
   « v2 + nuits + stations + mesures » (0,46), sans écart significatif.
4. **Pourquoi la v2 figée ne sert pas de référence de fuite.** Elle n'est pas réajustée d'un pli à l'autre : son
   score ne bouge qu'avec la composition des cellules jugées. C'est une bonne mesure de la difficulté du
   sous-ensemble, pas un modèle « qui n'a rien appris de ces données ». Le modèle nul, réajusté à chaque pli, mêle
   dérive et composition.
5. **Notre vraie réplication (T11) s'est faite à rebours.** La loi v2 a été apprise sur des objets de septembre à
   novembre 2025 et répliquée sur des objets de juin à août. Le schéma « à rebours » en est la version continue. Le
   verdict « réfutée de peu » porte sur une part de **cellules** à un facteur 2 près (65,4 % contre 70 % exigés),
   alors que `facteur_2` dans `results/cross_contre_temps.json` est une part de **points** : les deux ne se
   comparent pas directement.

### Conséquence pour le tournoi des lois

Le tournoi (`docs/tournoi-lois.md`) avait jugé en croisée par objet : c'était le bon choix, et la croisée naïve
aurait désigné le gradient boosting à tort. Règle pour tout tournoi futur : **un candidat ne gagne que s'il gagne
aussi dans le temps et en extrapolation de durée, sur des objets qu'aucun candidat n'a vus, avec un intervalle par
objet**. Sur ces critères, aucun des sept modèles ne gagne dans le temps ; la v2 figée gagne en extrapolation.

## 2. Calibration astrométrique : dans la pose contre d'une nuit à l'autre

La chaîne image recalibre chaque pose contre Gaia (polynôme de degré 3, choisi par validation croisée **dans** la
pose, `docs/tournoi-images.md`). Question temporelle : une calibration apprise sur une pose vaut-elle pour une autre pose, d'une autre nuit ou d'un autre filtre ?

Données : le champ de développement (ZTF 520, CCD 11, quadrant 4), avec trois poses sur deux nuits et deux filtres :
19/12 zg, 21/12 zg, 21/12 zr. Étoiles Gaia isolées, positions propagées à la date de chaque pose. On mesure l'erreur
médiane sur des étoiles tenues à l'écart (5 plis). Les 6 paires ordonnées de poses comptent 4 paires d'une nuit à l'autre et 2 paires de la même nuit (21/12, zg et zr) ; restreint aux 4 paires d'une nuit à l'autre, le résultat ne change pas (0,054″ distorsion gardée, 9,1″ brute).

| Schéma | Degré 2 | Degré 3 | Plage (degré 3) |
|---|---|---|---|
| Même pose (croisée) | 0,050″ | 0,050″ | 0,033 à 0,055″ |
| Autre pose, transférée brute | 9,28″ | 9,28″ | 7,81 à 10,46″ |
| **Autre pose, distorsion gardée, seule l'affine réajustée** | **0,055″** | **0,054″** | 0,035 à 0,062″ |
| Témoin : affine seule (croisée) | 0,103″ | 0,102″ | 0,099 à 0,113″ |

### Ce qu'on en lit

1. **Transférée brute, une calibration est inutilisable** (9,3″, 186 fois pire que 0,050″). Ce n'est pas de la dérive : entre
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
| T1, loi à l'aveugle | les 20 objets restants des 80, fixés par le préenregistrement | par objet | faible ; pas temporel | v2 corroborée à la limite |
| T11, réplication de la loi | 100 objets découverts **avant** l'apprentissage | **temps, à rebours** | nul ; la dérive est mesurée | réfutée de peu ; l'écart à rebours (section 1) l'explique en partie |
| T2, honnêteté de l'ellipse | les observations **futures** de chaque objet | **temps**, dans chaque objet | nul | H1 tenue, H2 réfutée |
| T3, vérité indépendante | les stations partagées | par station | à contrôler : c'était l'objet du test | tenu |
| Tournoi des lois | un objet entier par pli | par objet, **et maintenant temps et durée** | la croisée naïve gonfle le boosting d'environ 0,075 dex | aucun gagnant dans le temps ; v2 meilleure en extrapolation |
| Tournoi des orbites (T13) | 15 objets, les mêmes pour tous | par objet ; la prédiction porte sur le futur de chaque objet | faible | pas de gagnant net |
| Tournoi des images, degré de calibration | des étoiles dans la même pose | **croisée** dans la pose | modéré : même pose, mêmes conditions | confirmé : la distorsion se transfère (section 2) |
| T12, chaîne image | 8 quadrants-nuits tirés, 6 évalués (2 en échec réseau), après le développement | **temps** et champ disjoints | faible | H2 tenue, défaut de protocole (nuit nuageuse) découvert |
| Des pixels à l'orbite (M25, T14, M28) | les positions JPL après la fenêtre d'ajustement | **temps**, vrai futur | nul | réplication non concluante : 2 objets sur 10 suivis jusqu'au bout |

Règle pour la suite : un test qui juge une **prédiction** se fait dans le temps. Une validation croisée ne sert qu'à
régler des hyperparamètres (degré de calibration, régularisation). Si elle le fait, elle tient à l'écart des groupes
entiers : objet, pose, nuit.
