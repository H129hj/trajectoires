# Chapitre 5 : La loi de précision : de combien on se trompe

17 fiches. Écrites et vérifiées contre le code par un agent en lecture seule, fusionnées par l’orchestratrice. Les corrections faites après coup sont dans [ecarts.md](ecarts.md), qui fait foi.

### Réponse du chapitre 5 : « La loi de précision annonce l'erreur de prédiction à un facteur 2,7 près en médiane, et 4 fois sur 10 à moins d'un facteur 2 »

*zone du haut, bloc « La réponse » et sa suite (index.html:1394-1402), et « À retenir » (index.html:826)* · identifiant `ch5-reponse-facteur-2-7`

**En une phrase.** La loi donne l'ordre de grandeur de l'erreur : la vraie erreur est typiquement entre 2,7 fois plus petite et 2,7 fois plus grande que celle annoncée.

**Ce qui est calculé.** On prend les 1 839 cellules mesurées. Pour chacune on compare l'erreur annoncée par la loi v2 à l'erreur réellement mesurée, en logarithme décimal. Le chiffre « facteur 2,7 » est dix puissance l'écart absolu médian de ces comparaisons (0,4386 dex). « 4 fois sur 10 » est la part des cellules à moins d'un facteur 2 (35,8 %, arrondie à 4 sur 10). Les phrases sur le sens des exposants viennent des signes de b et de c.

**Formule.**

`facteur = 10^(écart absolu médian) = 10^0,4386 = 2,745 ;  part à moins d'un facteur 2 = proportion des cellules avec |log10(e_mesurée) − log10(e_loi)| ≤ log10 2 = 0,301`

| Symbole | Sens |
|---|---|
| e_mesurée | médiane, pour un objet, une durée et une classe d'horizon, des erreurs angulaires entre positions prédites et observations réelles |
| e_loi | erreur annoncée par la loi v2 figée |
| dex | unité du logarithme décimal : 1 dex = un facteur 10 |

**Pas à pas, avec nos valeurs.**

1. Pour chacune des 1 839 cellules : r = log10(e_mesurée) − log10(e_v2). Valeurs extrêmes : 5e centile −1,12 dex, médiane 0,007 dex, 95e centile +1,59 dex.
2. Écart absolu médian = 0,4386 dex (tournoi_lois.json › resultats, retrouvé par cette revue en recalculant les 1 839 résidus). 10^0,4386 = 2,745 → la page écrit « facteur 2,7 ».
3. Part à moins d'un facteur 2 : 658 cellules sur 1 839 = 35,78 % (tournoi_lois.json : facteur_2 = 0,3578). La page écrit sur10(0,3578) = round(3,578) = 4 : « 4 fois sur 10 ». C'est arrondi vers le haut : 36 % se lit plutôt « un peu plus d'une fois sur trois ».
4. Part à moins d'un facteur 10 : 1 505 sur 1 839 = 81,84 % (facteur_10 = 0,8184), affichée sur la tuile voisine.
5. Lecture des exposants : b = −1,5765 < 0 donc « observer plus longtemps réduit l'erreur » ; c = +1,6009 > 0 donc « prédire plus loin l'augmente » (index.html:1396).
6. Dernière phrase du chapitre : « Le modèle nul, sans loi, se trompe d'un facteur 15,6 » : 10^1,193 = 15,6 (loi sans la durée observée : médiane par horizon).

**Algorithme : Écart absolu médian en dex, mesuré hors échantillon par validation croisée par objet pour les modèles appris, tel quel pour la loi figée.** Il compare, cellule par cellule, la prédiction de la loi à la mesure, sur une échelle où multiplier par 10 vaut 1 et prend la valeur du milieu des écarts.

*Pourquoi lui :* Les erreurs vont de 0,03″ à 620 000″ (7,4 ordres de grandeur) : un écart en secondes d'arc serait dominé par les cas extrêmes ; en dex tous les cas comptent pareil, et la médiane résiste aux valeurs aberrantes.

| Alternative | Résultat | Pourquoi écartée |
|---|---|---|
| Erreur quadratique moyenne en secondes d'arc | non calculée | dominée par quelques cellules à 100 000″ |
| Part des cellules à un facteur 2 (critère C1 du préenregistrement) | 75,9 % sur le test (22/29 cellules), 65,4 % sur la réplication (17/26) | critère par cellule agrégée, gardé pour les verdicts ; le chiffre de la page est par cellule individuelle |

**Données.** source : Observations optiques brutes du MPC (format 80 colonnes) de 179 géocroiseurs de 2025, téléchargées le 09/12/2026 ; liste d'objets : data/raw/neo_recents.json (80 objets, JPL SBDB, apprentissage et test) et data/raw/neo_ete2025.json (680 objets, JPL SBDB, tirage de 100 pour la réplication). ; combien : 1 839 cellules (objet × durée observée × classe d'horizon) sur 179 objets : 903 cellules de 60 objets d'apprentissage, 335 de 20 objets de test, 601 de 99 objets de réplication (2025 RB n'a produit aucune cellule). Une cellule est la médiane des erreurs de prédiction de toutes les observations réelles postérieures dans une classe d'horizon. ; periode : Apprentissage et test : premières observations du 02/09 au 12/11/2025 (la loi est apprise sur des objets découverts de septembre à novembre). Réplication : premières observations SBDB du 01/06 au 31/08/2025, donc avant. Observations de vérité jusqu'à fin 2026. ; nettoyage : Lecture : satellite, radar, mobile et supprimées écartées (orbite.py:83). Cellules : au moins 3 mesures dans la durée, au moins une mesure nouvelle par rapport à la durée précédente, observations de vérité postérieures d'au moins 0,5 j à la dernière mesure ajustée, erreur strictement positive (26_loi_precision.py:66-95, 104-112). Exclusions : 40 combinaisons objet × durée sur les 20 objets de test, 428 sur les 99 de réplication (dont 36 par le défaut « NoneType », registry/additif_T1_2026-12-09.json).

**Preuve.**

- code : `pipeline/26_loi_precision.py:57-101 — mesure_objet : pour chaque durée L de [0,125 ; 1 ; 2 ; 4 ; 8 ; 16 ; 32] jours, grille (L ≤ 1 j) ou ajuste7 à 6 paramètres (L > 1 j), puis erreur angulaire de toutes les observations postérieures de plus de 0,5 j, médiane par classe d'horizon.`
- code : `pipeline/26_loi_precision.py:104-116 — points() (log10 de l'arc réel, de l'horizon médian et de l'erreur médiane) et loi v1.`
- code : `pipeline/31_verdict_loi.py:17-41 — lois v1 et v2, juge() : cellules éligibles (≥ 5 objets), médiane signée des résidus par cellule, C1 et C2.`
- code : `src/trajectoires/yarkovsky.py:51-54 — predit : erreur angulaire des positions prédites.`
- code : `pipeline/41_tournoi_lois.py:95-101 — metriques : ecart_abs_median, facteur_2, facteur_10, biais.`
- code : `/Users/hugob/Dev/artifacts-pages/laboratoire/index.html:1393-1402 — texte de la réponse ; :803-826 — constat et « À retenir ».`
- test : `tests/test_configs.py::test_objets_coherents — 60 objets d'apprentissage, 20 de test, disjoints ; la liste de la réplication est disjointe des 80 autres.`
- test : `tests/test_configs.py::test_plancher_de_bruit_arrondi_du_registre — le plancher de configs/croissance_chaos.json est 10^log10_plancher arrondi à 0,42″.`
- test : `tests/test_registre.py::test_empreinte[loi_precision_v2_scellee_2026-12-09.json] et [loi_precision_scellee_2026-12-09.json] — les sceaux du registre n'ont pas changé.`
- test : `Aucun test automatique ne rejoue les chiffres de la loi (tests/test_regression.py ne rejoue que Galois et plan B). Preuve de remplacement : rejeu de cette revue, v1 retrouvée exactement, v2 retrouvée à 10⁻⁵ près, verdict T1, réplication et tournoi retrouvés au chiffre près.`
- sceau : loi v1 : registry/loi_precision_scellee_2026-12-09.json (tag loi-precision-scellee, 14:51:31+01:00) ; loi v2 : registry/loi_precision_v2_scellee_2026-12-09.json (tag loi-precision-v2-scellee, 14:52:28+01:00, avant le résultat du test) ; préenregistrement : prereg_loi_precision_2026-12-09.json (tag prereg-loi-precision, 14:32:07+01:00) ; verdict T1 : tag verdict-T1 (14:56:57+01:00) ; réplication : tags prereg-replication-loi et verdict-replication. Tournoi : non scellé (exploratoire).
- rejouer : `cd /Users/hugob/Dev/trajectoires && make loi   # long : 26 apprentissage, 26 test, 27 figure, 31 verdict ; make replication # 32 ; python pipeline/41_tournoi_lois.py # tournoi, 37 s sur 8 cœurs ; rejeu sans écrire dans le dépôt : /private/tmp/claude-501/s/239419387922/scratchpad/labo-v4/w45/{fit_v2,repl,resid,t41}.py avec .venv/bin/python`
- résultat : `results/tournoi_lois.json › resultats['loi v2 figée (scellée)'] ; results/loi_precision_{apprentissage,test,replication}.json`

**Hypothèses.**

- Les erreurs mesurées sur des objets du MPC suivis longtemps représentent les géocroiseurs qu'on voudra prédire (biais de survie : univers d'objets suivis au moins 31 jours pour l'apprentissage et le test, docs/problematique.md).
- Une cellule vaut une valeur (la médiane par objet, durée et classe) : on suppose que cette médiane représente l'erreur d'un objet dans cette classe d'horizon.

**Limites.**

- Le facteur 2,7 est un écart typique dans les deux sens. Dans le sens dangereux (erreur réelle plus grande que prévue), le 90e centile est +1,10 dex, soit un facteur 12,7, et le 95e centile un facteur 39,2. Pour être sûr à 90 %, il faudrait multiplier la prédiction par 13.
- La part des cellules où l'erreur mesurée est inférieure ou égale à l'erreur annoncée vaut 49,4 % : la loi annonce une erreur médiane, pas une erreur garantie.
- Les 4 sur 10 arrondissent 35,8 % : l'arrondi gonfle le résultat.
- Le mot « cellule » est défini sur la page comme « un objet et un horizon de prédiction » ; il s'agit en réalité d'un objet, d'une durée observée et d'une classe d'horizon (glossaire, index.html:1188).

**Questions du jury.**

- **Un facteur 2,7 en médiane est-il bon ?** C'est 2,7 fois mieux que le modèle nul (15,6) mais loin d'une prédiction précise : la loi ne dit pas l'erreur d'un objet à 30 % près. Seuil préenregistré non atteint sur la réplication (voir fiche dédiée).
- **La loi est-elle évaluée sur des données qu'elle n'a pas vues ?** Partiellement. Le chiffre de 0,4386 mélange 903 cellules d'apprentissage (dont la loi a été ajustée : écart 0,4207), 335 de test (0,4605) et 601 de réplication (0,4853). Le seul chiffre vraiment hors échantillon est celui des 936 cellules de test et de réplication : écart médian 0,472 dex (facteur 2,97, calcul de cette revue).
- **Pourquoi écrire « 4 fois sur 10 » pour 35,8 % ?** C'est l'arrondi de la fonction sur10 (index.html:299-303) qui arrondit à l'entier le plus proche (3,58 → 4). Le pourcentage exact figure sur la tuile voisine (36 %).
- **Cette phrase fait-elle une promesse sur un objet donné ?** Non. Le rapport entre objets varie d'un facteur 12 environ sur le préfacteur (docs/rapport.md) et la moitié de la variance des résidus est propre à chaque objet (docs/tournoi-lois.md, chiffres 0,47/0,47 non reproduits par cette revue). La phrase décrit une médiane sur 179 objets.
- **Le terme « 1 839 cellules » est-il indépendant ?** Non : les cellules d'un même objet partagent son orbite et sa géométrie, d'où la validation croisée et le bootstrap par objet (179 unités indépendantes).

### Écart médian de la loi v2

*tuile (index.html:814-819)* · identifiant `ch5-tuile-ecart-median-v2`

**En une phrase.** La tuile affiche × 2,7 : le facteur de l'erreur typique de la loi v2 figée (0,44 dex) sur 1 839 cellules et 179 objets.

**Ce qui est calculé.** C'est l'écart absolu médian, en dex, entre l'erreur annoncée par la loi v2 et l'erreur mesurée, sur toutes les cellules de l'apprentissage, du test et de la réplication, traduit en facteur. La loi v2 est figée : aucun réajustement, donc pas de validation croisée à faire pour elle.

**Formule.**

`écart = médiane_i |log10(e_mesurée,i) − log10(e_v2,i)| ;  facteur = 10^écart`

| Symbole | Sens |
|---|---|
| i | une des 1 839 cellules |
| e_v2 | √(0,4168² + (2,0945 · H^1,6009 / L^1,5765)²), plafonné à 648 000″ |

**Pas à pas, avec nos valeurs.**

1. Cellule d'exemple 1, 2025 UV, ajustement sur 8 jours (arc 6,7433 j), classe d'horizon 30 à 100 j (18 observations, horizon médian 36,138 j) : erreur mesurée 31,8534″, loi v2 32,25″. log10 = 1,5032 contre 1,5086 ; écart 0,0054 dex (facteur 1,01).
2. Cellule d'exemple 2, même objet, ajustement sur 1 jour (arc 0,7146 j), même classe : erreur mesurée 6 846,64″, loi v2 1 419,57″ ; écart 0,683 dex (facteur 4,8).
3. Sur les 1 839 cellules, la médiane de ces écarts absolus est 0,4386 dex (la 920e valeur triée) ; facteur 10^0,4386 = 2,745, affiché « × 2,7 ». La page affiche aussi « 0,44 dex ».
4. Par phase (v2 figée) : apprentissage 0,4207 dex (903 cellules), test 0,4605 (335), réplication 0,4853 (601) : la loi se dégrade de l'apprentissage vers le neuf, signe d'un petit surajustement ou d'un changement d'époque.
5. Intervalle à 95 % de l'écart (bootstrap sur les objets, 2 000 tirages) : de 0,4137 à 0,4765 dex, soit un facteur 2,59 à 3,00.

**Algorithme : Lecture d'un champ de tournoi_lois.json ou de labo.json › loi, mise en forme par la page.** La page ne calcule rien : elle affiche le champ du fichier, en le formatant (facteur, pourcentage, signe).

*Pourquoi lui :* Le chiffre est celui de la loi scellée ; la page le prend dans le fichier pour qu'aucune valeur ne soit écrite à la main.

**Données.** source : Observations optiques brutes du MPC (format 80 colonnes) de 179 géocroiseurs de 2025, téléchargées le 09/12/2026 ; liste d'objets : data/raw/neo_recents.json (80 objets, JPL SBDB, apprentissage et test) et data/raw/neo_ete2025.json (680 objets, JPL SBDB, tirage de 100 pour la réplication). ; combien : 1 839 cellules (objet × durée observée × classe d'horizon) sur 179 objets : 903 cellules de 60 objets d'apprentissage, 335 de 20 objets de test, 601 de 99 objets de réplication (2025 RB n'a produit aucune cellule). Une cellule est la médiane des erreurs de prédiction de toutes les observations réelles postérieures dans une classe d'horizon. ; periode : Apprentissage et test : premières observations du 02/09 au 12/11/2025 (la loi est apprise sur des objets découverts de septembre à novembre). Réplication : premières observations SBDB du 01/06 au 31/08/2025, donc avant. Observations de vérité jusqu'à fin 2026. ; nettoyage : Lecture : satellite, radar, mobile et supprimées écartées (orbite.py:83). Cellules : au moins 3 mesures dans la durée, au moins une mesure nouvelle par rapport à la durée précédente, observations de vérité postérieures d'au moins 0,5 j à la dernière mesure ajustée, erreur strictement positive (26_loi_precision.py:66-95, 104-112). Exclusions : 40 combinaisons objet × durée sur les 20 objets de test, 428 sur les 99 de réplication (dont 36 par le défaut « NoneType », registry/additif_T1_2026-12-09.json).

**Preuve.**

- code : `pipeline/26_loi_precision.py:57-101 — mesure_objet : pour chaque durée L de [0,125 ; 1 ; 2 ; 4 ; 8 ; 16 ; 32] jours, grille (L ≤ 1 j) ou ajuste7 à 6 paramètres (L > 1 j), puis erreur angulaire de toutes les observations postérieures de plus de 0,5 j, médiane par classe d'horizon.`
- code : `pipeline/26_loi_precision.py:104-116 — points() (log10 de l'arc réel, de l'horizon médian et de l'erreur médiane) et loi v1.`
- code : `pipeline/31_verdict_loi.py:17-41 — lois v1 et v2, juge() : cellules éligibles (≥ 5 objets), médiane signée des résidus par cellule, C1 et C2.`
- code : `src/trajectoires/yarkovsky.py:51-54 — predit : erreur angulaire des positions prédites.`
- code : `pipeline/41_tournoi_lois.py:42-44,62-63 — v2_forme et candidat « loi v2 figée » (aucun apprentissage) ; :95-101 — métriques.`
- code : `/Users/hugob/Dev/artifacts-pages/laboratoire/index.html:815 — tuile « Écart médian de la loi v2 ».`
- test : `tests/test_configs.py::test_objets_coherents — 60 objets d'apprentissage, 20 de test, disjoints ; la liste de la réplication est disjointe des 80 autres.`
- test : `tests/test_configs.py::test_plancher_de_bruit_arrondi_du_registre — le plancher de configs/croissance_chaos.json est 10^log10_plancher arrondi à 0,42″.`
- test : `tests/test_registre.py::test_empreinte[loi_precision_v2_scellee_2026-12-09.json] et [loi_precision_scellee_2026-12-09.json] — les sceaux du registre n'ont pas changé.`
- test : `Aucun test automatique ne rejoue les chiffres de la loi (tests/test_regression.py ne rejoue que Galois et plan B). Preuve de remplacement : rejeu de cette revue, v1 retrouvée exactement, v2 retrouvée à 10⁻⁵ près, verdict T1, réplication et tournoi retrouvés au chiffre près.`
- sceau : loi v1 : registry/loi_precision_scellee_2026-12-09.json (tag loi-precision-scellee, 14:51:31+01:00) ; loi v2 : registry/loi_precision_v2_scellee_2026-12-09.json (tag loi-precision-v2-scellee, 14:52:28+01:00, avant le résultat du test) ; préenregistrement : prereg_loi_precision_2026-12-09.json (tag prereg-loi-precision, 14:32:07+01:00) ; verdict T1 : tag verdict-T1 (14:56:57+01:00) ; réplication : tags prereg-replication-loi et verdict-replication. Tournoi : non scellé (exploratoire).
- rejouer : `cd /Users/hugob/Dev/trajectoires && make loi   # long : 26 apprentissage, 26 test, 27 figure, 31 verdict ; make replication # 32 ; python pipeline/41_tournoi_lois.py # tournoi, 37 s sur 8 cœurs ; rejeu sans écrire dans le dépôt : /private/tmp/claude-501/s/239419387922/scratchpad/labo-v4/w45/{fit_v2,repl,resid,t41}.py avec .venv/bin/python`
- résultat : `results/tournoi_lois.json › resultats['loi v2 figée (scellée)']`

**Hypothèses.**

- Les 903 cellules d'apprentissage ont servi à ajuster la loi : pour la v2 figée, le chiffre global contient une part en échantillon (0,4207 contre 0,4853 sur la réplication).

**Limites.**

- Mélange apprentissage, test et réplication : seule la part hors échantillon (test et réplication) est une vraie mesure de généralisation.
- Aucune correction pour la corrélation entre cellules d'un même objet dans la médiane elle-même (seul l'intervalle en tient compte).

**Questions du jury.**

- **Pourquoi une médiane et pas une moyenne ?** Pour ne pas être dominé par les cellules où la loi se trompe de plusieurs ordres de grandeur (95e centile : +1,59 dex). La moyenne de |r| serait supérieure à la médiane.
- **Ce chiffre dépend-il de la répartition des objets ?** Oui : chaque objet pèse en proportion de son nombre de cellules (jusqu'à 35 = 7 durées × 5 classes). Les 99 objets de réplication produisent 601 cellules, les 60 d'apprentissage 903.
- **Quelle est l'incertitude sur 0,4386 ?** Bootstrap sur les 179 objets : de 0,4137 à 0,4765 dex (facteur 2,59 à 3,00). Il ne couvre pas l'incertitude sur la sélection des objets (biais de survie).
- **Le chiffre est-il reproductible ?** Oui : recalculé dans cette revue depuis les cellules (0,4386) et par rejeu complet du tournoi (identique au bit près à results/tournoi_lois.json).

### Prédictions à moins d'un facteur 2

*tuile (index.html:814-819)* · identifiant `ch5-tuile-facteur-2`

**En une phrase.** La tuile affiche 36 % (à moins d'un facteur 10 : 82 %) : la part des cellules où la vraie erreur est entre la moitié et le double de l'erreur annoncée.

**Ce qui est calculé.** On compte, parmi les 1 839 cellules, celles où l'erreur mesurée est à moins d'un facteur 2 de l'erreur de la loi v2, c'est-à-dire |r| ≤ log10 2 = 0,301 dex. Il s'agit d'une part de cellules individuelles, pas de la part de cellules agrégées du critère C1 du préenregistrement.

**Formule.**

`part = (nombre de cellules avec |log10(e_mesurée) − log10(e_v2)| ≤ log10 2) / 1 839`

| Symbole | Sens |
|---|---|
| log10 2 | 0,30103 : le facteur 2 en dex |

**Pas à pas, avec nos valeurs.**

1. Comptage : 658 cellules sur 1 839 → 35,78 % (tournoi_lois.json › facteur_2 = 0,3578) ; la tuile affiche fr(100 × 0,3578, 0) = 36 %.
2. Facteur 10 : |r| ≤ 1 dex : 1 505 sur 1 839 = 81,84 % (facteur_10 = 0,8184) ; la tuile écrit pc(0,8184) = 82 %.
3. Par phase : apprentissage 38,2 %, test 33,7 %, réplication 33,3 %.
4. Pourquoi 36 % alors que le test à l'aveugle a donné 75,9 % « à un facteur 2 » : ce sont deux mesures différentes. Le critère C1 prend, pour chaque cellule (durée × classe d'horizon) de plusieurs objets, la médiane SIGNÉE des résidus et regarde si elle est dans ±0,301 : des erreurs de +0,5 et −0,5 dex se compensent et la cellule est « tenue ». La tuile compte chaque point (objet × durée × classe) sans compensation. Les deux sont publiés, ils ne se comparent pas (docs/cross-contre-temps.md l'écrit pour le 65,4 %).
5. Sur le test seul, au niveau des points : 33,7 % à un facteur 2 et 51,0 % à un facteur 3 (docs/rapport.md : 34 % et 51 %).

**Algorithme : Lecture d'un champ de tournoi_lois.json ou de labo.json › loi, mise en forme par la page.** La page ne calcule rien : elle affiche le champ du fichier, en le formatant (facteur, pourcentage, signe).

*Pourquoi lui :* Le chiffre est celui de la loi scellée ; la page le prend dans le fichier pour qu'aucune valeur ne soit écrite à la main.

**Données.** source : Observations optiques brutes du MPC (format 80 colonnes) de 179 géocroiseurs de 2025, téléchargées le 09/12/2026 ; liste d'objets : data/raw/neo_recents.json (80 objets, JPL SBDB, apprentissage et test) et data/raw/neo_ete2025.json (680 objets, JPL SBDB, tirage de 100 pour la réplication). ; combien : 1 839 cellules (objet × durée observée × classe d'horizon) sur 179 objets : 903 cellules de 60 objets d'apprentissage, 335 de 20 objets de test, 601 de 99 objets de réplication (2025 RB n'a produit aucune cellule). Une cellule est la médiane des erreurs de prédiction de toutes les observations réelles postérieures dans une classe d'horizon. ; periode : Apprentissage et test : premières observations du 02/09 au 12/11/2025 (la loi est apprise sur des objets découverts de septembre à novembre). Réplication : premières observations SBDB du 01/06 au 31/08/2025, donc avant. Observations de vérité jusqu'à fin 2026. ; nettoyage : Lecture : satellite, radar, mobile et supprimées écartées (orbite.py:83). Cellules : au moins 3 mesures dans la durée, au moins une mesure nouvelle par rapport à la durée précédente, observations de vérité postérieures d'au moins 0,5 j à la dernière mesure ajustée, erreur strictement positive (26_loi_precision.py:66-95, 104-112). Exclusions : 40 combinaisons objet × durée sur les 20 objets de test, 428 sur les 99 de réplication (dont 36 par le défaut « NoneType », registry/additif_T1_2026-12-09.json).

**Preuve.**

- code : `pipeline/26_loi_precision.py:57-101 — mesure_objet : pour chaque durée L de [0,125 ; 1 ; 2 ; 4 ; 8 ; 16 ; 32] jours, grille (L ≤ 1 j) ou ajuste7 à 6 paramètres (L > 1 j), puis erreur angulaire de toutes les observations postérieures de plus de 0,5 j, médiane par classe d'horizon.`
- code : `pipeline/26_loi_precision.py:104-116 — points() (log10 de l'arc réel, de l'horizon médian et de l'erreur médiane) et loi v1.`
- code : `pipeline/31_verdict_loi.py:17-41 — lois v1 et v2, juge() : cellules éligibles (≥ 5 objets), médiane signée des résidus par cellule, C1 et C2.`
- code : `src/trajectoires/yarkovsky.py:51-54 — predit : erreur angulaire des positions prédites.`
- code : `pipeline/41_tournoi_lois.py:99 — facteur_2 = moyenne(|r| ≤ log10 2) ; :100 — facteur_10.`
- code : `/Users/hugob/Dev/artifacts-pages/laboratoire/index.html:816 — tuile.`
- test : `tests/test_configs.py::test_objets_coherents — 60 objets d'apprentissage, 20 de test, disjoints ; la liste de la réplication est disjointe des 80 autres.`
- test : `tests/test_configs.py::test_plancher_de_bruit_arrondi_du_registre — le plancher de configs/croissance_chaos.json est 10^log10_plancher arrondi à 0,42″.`
- test : `tests/test_registre.py::test_empreinte[loi_precision_v2_scellee_2026-12-09.json] et [loi_precision_scellee_2026-12-09.json] — les sceaux du registre n'ont pas changé.`
- test : `Aucun test automatique ne rejoue les chiffres de la loi (tests/test_regression.py ne rejoue que Galois et plan B). Preuve de remplacement : rejeu de cette revue, v1 retrouvée exactement, v2 retrouvée à 10⁻⁵ près, verdict T1, réplication et tournoi retrouvés au chiffre près.`
- sceau : loi v1 : registry/loi_precision_scellee_2026-12-09.json (tag loi-precision-scellee, 14:51:31+01:00) ; loi v2 : registry/loi_precision_v2_scellee_2026-12-09.json (tag loi-precision-v2-scellee, 14:52:28+01:00, avant le résultat du test) ; préenregistrement : prereg_loi_precision_2026-12-09.json (tag prereg-loi-precision, 14:32:07+01:00) ; verdict T1 : tag verdict-T1 (14:56:57+01:00) ; réplication : tags prereg-replication-loi et verdict-replication. Tournoi : non scellé (exploratoire).
- rejouer : `cd /Users/hugob/Dev/trajectoires && make loi   # long : 26 apprentissage, 26 test, 27 figure, 31 verdict ; make replication # 32 ; python pipeline/41_tournoi_lois.py # tournoi, 37 s sur 8 cœurs ; rejeu sans écrire dans le dépôt : /private/tmp/claude-501/s/239419387922/scratchpad/labo-v4/w45/{fit_v2,repl,resid,t41}.py avec .venv/bin/python`
- résultat : `results/tournoi_lois.json › resultats['loi v2 figée (scellée)'].facteur_2 et .facteur_10`

**Hypothèses.**

- Le seuil « facteur 2 » est un choix préenregistré, pas une exigence tirée d'un besoin : voir la fiche « pourquoi le dex et le facteur 2 ».

**Limites.**

- Deux notions de « à un facteur 2 » (points 36 % et cellules agrégées 76 % puis 65 %) coexistent sur le projet ; la tuile ne dit pas laquelle.
- Une proportion de cellules non indépendantes : l'intervalle de confiance n'est pas affiché.

**Questions du jury.**

- **Pourquoi 36 % si la loi est « corroborée » à 75,9 % ?** Parce que le 75,9 % est la part de cellules agrégées dont la médiane signée est à ±log10 2 (22 cellules sur 29, test, au moins 5 objets par cellule). Au niveau des points, la proportion est de 34 % sur le test.
- **Que serait la part avec un facteur 3 ?** Sur le test, 51,0 % des points (calcul de cette revue, docs/rapport.md : 51 %). Pour 90 % il faut un facteur 12,7 (côté erreur supérieure).
- **Le critère C1 est-il trop indulgent ?** Il l'est en ceci que la compensation des signes dans la médiane le rend sensible au biais, pas à la dispersion. Une loi biaisée d'un côté peut échouer (réplication : biais +0,113 dex) mais une loi très dispersée mais centrée réussit.
- **Comment cette part a-t-elle varié avec la phase ?** 38,2 % (apprentissage, en échantillon), 33,7 % (test), 33,3 % (réplication) : stable autour de 1/3 hors échantillon.

### Exposant de la durée observée

*tuile (index.html:814-819)* · identifiant `ch5-tuile-exposant-duree`

**En une phrase.** La tuile affiche −1,58 : l'erreur varie comme la durée observée L à la puissance −1,58 ; observer deux fois plus longtemps divise l'erreur par 3.

**Ce qui est calculé.** C'est le coefficient b de la loi v2, appris sur les 903 cellules d'apprentissage par moindres carrés non linéaires. Il dit à quelle vitesse l'erreur diminue quand on observe plus longtemps, tant que l'erreur reste au-dessus du plancher.

**Formule.**

`e ∝ L^b avec b = −1,5765 ;  doubler L multiplie e par 2^b = 0,335 (÷ 2,98) ;  multiplier L par 10 multiplie e par 10^b = 0,0265 (÷ 37,7)`

| Symbole | Sens |
|---|---|
| L | durée observée, en jours : de la première à la dernière mesure ajustée (arc réel) |
| b | exposant de L dans la loi v2 : −1,5765 (v1 : −1,4721) |

**Pas à pas, avec nos valeurs.**

1. b = −1,5765 (registry/loi_precision_v2_scellee_2026-12-09.json). 2^b = 0,335, soit une division par 2,98 quand L double. 10^b = 0,0265, soit une division par 37,7 quand L est multiplié par 10.
2. Ajustement reproduit dans cette revue : minimisation de Σ(log10 e_mesurée − log10 e_v2)² sur les 903 cellules de 60 objets, scipy.optimize.least_squares, départ (0,3 ; −1,5 ; 1,6 ; −0,4) : a = 0,32109 ; b = −1,57652 ; c = 1,60092 ; log10 plancher = −0,38003, identique aux valeurs scellées à 10⁻⁵ près (R² = 0,8255 ; dispersion 0,7292 dex).
3. Incertitude de l'exposant (calcul de cette revue, non scellé : 1 000 rééchantillonnages des 60 objets d'apprentissage avec remise, même ajustement) : b entre −1,70 et −1,47 (intervalle à 95 %), médiane −1,585.
4. Relation avec c : |b| = 1,577 et c = 1,601 sont très proches ; multiplier à la fois L et H par 10 multiplie la partie puissance par 10^(b + c) = 1,058. L'erreur au-dessus du plancher ne dépend donc presque que du rapport H/L, ce que le rapport écrit (« prédire deux fois plus loin coûte autant que d'avoir observé deux fois moins longtemps »).

**Algorithme : Lecture d'un champ de tournoi_lois.json ou de labo.json › loi, mise en forme par la page.** La page ne calcule rien : elle affiche le champ du fichier, en le formatant (facteur, pourcentage, signe).

*Pourquoi lui :* Le chiffre est celui de la loi scellée ; la page le prend dans le fichier pour qu'aucune valeur ne soit écrite à la main.

**Données.** source : Observations optiques brutes du MPC (format 80 colonnes) de 179 géocroiseurs de 2025, téléchargées le 09/12/2026 ; liste d'objets : data/raw/neo_recents.json (80 objets, JPL SBDB, apprentissage et test) et data/raw/neo_ete2025.json (680 objets, JPL SBDB, tirage de 100 pour la réplication). ; combien : 1 839 cellules (objet × durée observée × classe d'horizon) sur 179 objets : 903 cellules de 60 objets d'apprentissage, 335 de 20 objets de test, 601 de 99 objets de réplication (2025 RB n'a produit aucune cellule). Une cellule est la médiane des erreurs de prédiction de toutes les observations réelles postérieures dans une classe d'horizon. ; periode : Apprentissage et test : premières observations du 02/09 au 12/11/2025 (la loi est apprise sur des objets découverts de septembre à novembre). Réplication : premières observations SBDB du 01/06 au 31/08/2025, donc avant. Observations de vérité jusqu'à fin 2026. ; nettoyage : Lecture : satellite, radar, mobile et supprimées écartées (orbite.py:83). Cellules : au moins 3 mesures dans la durée, au moins une mesure nouvelle par rapport à la durée précédente, observations de vérité postérieures d'au moins 0,5 j à la dernière mesure ajustée, erreur strictement positive (26_loi_precision.py:66-95, 104-112). Exclusions : 40 combinaisons objet × durée sur les 20 objets de test, 428 sur les 99 de réplication (dont 36 par le défaut « NoneType », registry/additif_T1_2026-12-09.json).

**Preuve.**

- code : `pipeline/26_loi_precision.py:57-101 — mesure_objet : pour chaque durée L de [0,125 ; 1 ; 2 ; 4 ; 8 ; 16 ; 32] jours, grille (L ≤ 1 j) ou ajuste7 à 6 paramètres (L > 1 j), puis erreur angulaire de toutes les observations postérieures de plus de 0,5 j, médiane par classe d'horizon.`
- code : `pipeline/26_loi_precision.py:104-116 — points() (log10 de l'arc réel, de l'horizon médian et de l'erreur médiane) et loi v1.`
- code : `pipeline/31_verdict_loi.py:17-41 — lois v1 et v2, juge() : cellules éligibles (≥ 5 objets), médiane signée des résidus par cellule, C1 et C2.`
- code : `src/trajectoires/yarkovsky.py:51-54 — predit : erreur angulaire des positions prédites.`
- code : `/Users/hugob/Dev/artifacts-pages/laboratoire/index.html:817 — tuile ; :753-757 — loiV2.`
- code : `registry/loi_precision_v2_scellee_2026-12-09.json — coefficients (a, b, c, log10_plancher), r2, dispersion_log10, motif.`
- test : `tests/test_configs.py::test_objets_coherents — 60 objets d'apprentissage, 20 de test, disjoints ; la liste de la réplication est disjointe des 80 autres.`
- test : `tests/test_configs.py::test_plancher_de_bruit_arrondi_du_registre — le plancher de configs/croissance_chaos.json est 10^log10_plancher arrondi à 0,42″.`
- test : `tests/test_registre.py::test_empreinte[loi_precision_v2_scellee_2026-12-09.json] et [loi_precision_scellee_2026-12-09.json] — les sceaux du registre n'ont pas changé.`
- test : `Aucun test automatique ne rejoue les chiffres de la loi (tests/test_regression.py ne rejoue que Galois et plan B). Preuve de remplacement : rejeu de cette revue, v1 retrouvée exactement, v2 retrouvée à 10⁻⁵ près, verdict T1, réplication et tournoi retrouvés au chiffre près.`
- sceau : loi v1 : registry/loi_precision_scellee_2026-12-09.json (tag loi-precision-scellee, 14:51:31+01:00) ; loi v2 : registry/loi_precision_v2_scellee_2026-12-09.json (tag loi-precision-v2-scellee, 14:52:28+01:00, avant le résultat du test) ; préenregistrement : prereg_loi_precision_2026-12-09.json (tag prereg-loi-precision, 14:32:07+01:00) ; verdict T1 : tag verdict-T1 (14:56:57+01:00) ; réplication : tags prereg-replication-loi et verdict-replication. Tournoi : non scellé (exploratoire).
- rejouer : `cd /Users/hugob/Dev/trajectoires && make loi   # long : 26 apprentissage, 26 test, 27 figure, 31 verdict ; make replication # 32 ; python pipeline/41_tournoi_lois.py # tournoi, 37 s sur 8 cœurs ; rejeu sans écrire dans le dépôt : /private/tmp/claude-501/s/239419387922/scratchpad/labo-v4/w45/{fit_v2,repl,resid,t41}.py avec .venv/bin/python`
- résultat : `registry/loi_precision_v2_scellee_2026-12-09.json › coefficients.b ; labo.json › loi.v2.b`

**Hypothèses.**

- Les erreurs en log10 suivent une relation linéaire avec log10 L et log10 H au-dessus du plancher, sur les durées 0,005 à 32 jours.

**Limites.**

- Le script qui a ajusté la v2 n'est pas dans le dépôt : le registre ne contient que les valeurs (divergence). Seule la v1 est ajustée par pipeline/26:129-131.
- L'exposant est empirique. Une explication physique (erreur de mouvement moyen ∝ H/L, courbure ∝ H²) donnerait 1 à 2 : la valeur 1,6 est dans cette plage mais l'explication n'est pas testée dans le dépôt.
- L'exposant est mesuré sur des durées de 0,005 à 32 jours (cellules) ; au-delà, extrapolation.

**Questions du jury.**

- **Pourquoi −1,58 et pas −1 ou −2 ?** C'est la valeur ajustée sur les données d'apprentissage, avec un intervalle (bootstrap des objets, revue) de −1,70 à −1,47 : −1 et −2 sont hors de l'intervalle. Aucune théorie n'impose la valeur.
- **Le plancher change-t-il l'exposant ?** Oui : v1, sans plancher, donne −1,472 ; v2 donne −1,577. Le plancher absorbe les cellules à longue durée qui flattaient la pente.
- **La loi est-elle une loi d'échelle ou un simple ajustement ?** Un ajustement à 4 paramètres sur 903 cellules (R² 0,83). Il décrit l'erreur de NOTRE chaîne (ajuste7 à 6 paramètres) sur des objets du MPC ; non prouvé pour une autre chaîne d'ajustement.
- **Que vaut l'exposant quand on regarde un seul objet ?** Non mesuré dans le dépôt par objet ; la variance entre objets du préfacteur est d'un facteur 12 environ (docs/rapport.md).

### Exposant de l'horizon

*tuile (index.html:814-819)* · identifiant `ch5-tuile-exposant-horizon`

**En une phrase.** La tuile affiche +1,60 : l'erreur varie comme l'horizon H à la puissance 1,60 ; prédire deux fois plus loin multiplie l'erreur par 3.

**Ce qui est calculé.** C'est le coefficient c de la loi v2. Il dit à quelle vitesse l'erreur augmente quand on prédit plus loin, au-dessus du plancher.

**Formule.**

`e ∝ H^c avec c = 1,6009 ;  doubler H multiplie e par 2^c = 3,03 ;  multiplier H par 10 multiplie e par 10^c = 39,9`

| Symbole | Sens |
|---|---|
| H | horizon : nombre de jours entre la dernière mesure ajustée et l'instant prédit |
| c | exposant de H dans la loi v2 : +1,6009 (v1 : +1,4661) |

**Pas à pas, avec nos valeurs.**

1. c = 1,6009. 2^c = 3,033 ; 10^c = 39,9.
2. Intervalle à 95 % (bootstrap des 60 objets, calcul de cette revue, non scellé) : c entre 1,48 et 1,72.
3. Contrôle indépendant dans le dépôt (docs/decouvertes.md, M20, results/croissance_chaos.json) : sur 119 séries objet × durée (au moins 3 classes d'horizon au-dessus de 2 × 0,42″, plancher retiré en quadrature), l'erreur croît comme une puissance de l'horizon mieux que comme une exponentielle dans 95,8 % des cas ; exposant médian 1,54 (quartiles 1,20 à 1,79). Horizons de 4,3 à 53,6 jours en médiane.
4. Conclusion de M20 : sur ces horizons (jours à mois) l'erreur ne grandit pas de façon exponentielle (signature du chaos) : la limite vient du manque de données. Le chaos n'apparaît qu'aux rencontres proches (Apophis, M18).

**Algorithme : Lecture d'un champ de tournoi_lois.json ou de labo.json › loi, mise en forme par la page.** La page ne calcule rien : elle affiche le champ du fichier, en le formatant (facteur, pourcentage, signe).

*Pourquoi lui :* Le chiffre est celui de la loi scellée ; la page le prend dans le fichier pour qu'aucune valeur ne soit écrite à la main.

**Données.** source : Observations optiques brutes du MPC (format 80 colonnes) de 179 géocroiseurs de 2025, téléchargées le 09/12/2026 ; liste d'objets : data/raw/neo_recents.json (80 objets, JPL SBDB, apprentissage et test) et data/raw/neo_ete2025.json (680 objets, JPL SBDB, tirage de 100 pour la réplication). ; combien : 1 839 cellules (objet × durée observée × classe d'horizon) sur 179 objets : 903 cellules de 60 objets d'apprentissage, 335 de 20 objets de test, 601 de 99 objets de réplication (2025 RB n'a produit aucune cellule). Une cellule est la médiane des erreurs de prédiction de toutes les observations réelles postérieures dans une classe d'horizon. ; periode : Apprentissage et test : premières observations du 02/09 au 12/11/2025 (la loi est apprise sur des objets découverts de septembre à novembre). Réplication : premières observations SBDB du 01/06 au 31/08/2025, donc avant. Observations de vérité jusqu'à fin 2026. ; nettoyage : Lecture : satellite, radar, mobile et supprimées écartées (orbite.py:83). Cellules : au moins 3 mesures dans la durée, au moins une mesure nouvelle par rapport à la durée précédente, observations de vérité postérieures d'au moins 0,5 j à la dernière mesure ajustée, erreur strictement positive (26_loi_precision.py:66-95, 104-112). Exclusions : 40 combinaisons objet × durée sur les 20 objets de test, 428 sur les 99 de réplication (dont 36 par le défaut « NoneType », registry/additif_T1_2026-12-09.json).

**Preuve.**

- code : `pipeline/26_loi_precision.py:57-101 — mesure_objet : pour chaque durée L de [0,125 ; 1 ; 2 ; 4 ; 8 ; 16 ; 32] jours, grille (L ≤ 1 j) ou ajuste7 à 6 paramètres (L > 1 j), puis erreur angulaire de toutes les observations postérieures de plus de 0,5 j, médiane par classe d'horizon.`
- code : `pipeline/26_loi_precision.py:104-116 — points() (log10 de l'arc réel, de l'horizon médian et de l'erreur médiane) et loi v1.`
- code : `pipeline/31_verdict_loi.py:17-41 — lois v1 et v2, juge() : cellules éligibles (≥ 5 objets), médiane signée des résidus par cellule, C1 et C2.`
- code : `src/trajectoires/yarkovsky.py:51-54 — predit : erreur angulaire des positions prédites.`
- code : `pipeline/33_croissance_chaos.py:12-27 — ajustement puissance contre exponentielle, par série.`
- code : `/Users/hugob/Dev/artifacts-pages/laboratoire/index.html:818.`
- test : `tests/test_configs.py::test_objets_coherents — 60 objets d'apprentissage, 20 de test, disjoints ; la liste de la réplication est disjointe des 80 autres.`
- test : `tests/test_configs.py::test_plancher_de_bruit_arrondi_du_registre — le plancher de configs/croissance_chaos.json est 10^log10_plancher arrondi à 0,42″.`
- test : `tests/test_registre.py::test_empreinte[loi_precision_v2_scellee_2026-12-09.json] et [loi_precision_scellee_2026-12-09.json] — les sceaux du registre n'ont pas changé.`
- test : `Aucun test automatique ne rejoue les chiffres de la loi (tests/test_regression.py ne rejoue que Galois et plan B). Preuve de remplacement : rejeu de cette revue, v1 retrouvée exactement, v2 retrouvée à 10⁻⁵ près, verdict T1, réplication et tournoi retrouvés au chiffre près.`
- sceau : loi v1 : registry/loi_precision_scellee_2026-12-09.json (tag loi-precision-scellee, 14:51:31+01:00) ; loi v2 : registry/loi_precision_v2_scellee_2026-12-09.json (tag loi-precision-v2-scellee, 14:52:28+01:00, avant le résultat du test) ; préenregistrement : prereg_loi_precision_2026-12-09.json (tag prereg-loi-precision, 14:32:07+01:00) ; verdict T1 : tag verdict-T1 (14:56:57+01:00) ; réplication : tags prereg-replication-loi et verdict-replication. Tournoi : non scellé (exploratoire).
- rejouer : `cd /Users/hugob/Dev/trajectoires && make loi   # long : 26 apprentissage, 26 test, 27 figure, 31 verdict ; make replication # 32 ; python pipeline/41_tournoi_lois.py # tournoi, 37 s sur 8 cœurs ; rejeu sans écrire dans le dépôt : /private/tmp/claude-501/s/239419387922/scratchpad/labo-v4/w45/{fit_v2,repl,resid,t41}.py avec .venv/bin/python`
- résultat : `registry/loi_precision_v2_scellee_2026-12-09.json › coefficients.c ; results/croissance_chaos.json`

**Hypothèses.**

- La croissance de l'erreur avec l'horizon suit une loi de puissance entre 0,5 et ~380 jours.

**Limites.**

- M20 est exploratoire, non préenregistré ; l'exposant médian 1,54 diffère légèrement de 1,60 parce qu'il est mesuré à durée fixée, sur peu de classes.
- Au-delà de 380 jours (plage de l'apprentissage et du test), la loi n'est pas testée ; la réplication ajoute une seule cellule à 5 283 j (2025 OX529, objet dont les premières mesures sont des archives de 2011).
- Interprétation physique non testée.

**Questions du jury.**

- **Pourquoi l'erreur serait-elle une puissance et pas une exponentielle ?** Mesuré : la puissance ajuste mieux dans 95,8 % des 119 séries (M20). L'horizon médian des séries va de 4 à 54 jours : sur ce domaine, la différence entre les deux formes est faible, et le test (SSE comparé) ne dit pas si l'exponentielle serait préférée au-delà.
- **L'exposant dépend-il de la classe d'horizon ?** Non mesuré dans la loi (un seul c) ; la v1 avait un terme d'interaction d = −0,0105, quasi nul, qui indique un exposant presque indépendant.
- **Quelle est l'erreur à un horizon de 1 000 jours ?** L'erreur annoncée par la loi à L = 8 j serait √(0,4168² + (2,0945 × 1000^1,6009 / 8^1,5765)²) ≈ 5 013″ (calcul de cette revue) ; elle n'est pas validée : la classe d'horizon la plus haute de l'apprentissage et du test commence à 100 j, avec un horizon médian de 143 j et un maximum de 380 j.
- **Les exposants sont-ils les mêmes pour tous les objets ?** La loi suppose que oui ; l'écart entre objets est de plusieurs dixièmes de dex (la moitié de la variance des résidus, non reproduit par cette revue).

### Plancher de la loi

*tuile (index.html:814-819)* · identifiant `ch5-tuile-plancher`

**En une phrase.** La tuile affiche 0,417″ : en dessous de cette valeur, l'erreur annoncée par la loi ne descend jamais, même avec une observation très longue.

**Ce qui est calculé.** C'est 10 puissance log10_plancher = 10^−0,380035 = 0,41684″. Dans la loi v2, l'erreur est la racine de la somme du carré de ce plancher et du carré de la partie puissance : quand la partie puissance devient petite, l'erreur tend vers le plancher.

**Formule.**

`plancher = 10^f avec f = −0,380035 ;  e = √( plancher² + (préfacteur · H^c / L^|b|)² )`

| Symbole | Sens |
|---|---|
| f | log10_plancher = −0,380035 |
| plancher | 0,41684″, que la page affiche « 0,417 ″ » (angN) et que le texte et le registre arrondissent à « 0,42″ » |

**Pas à pas, avec nos valeurs.**

1. 10^(−0,380035) = 0,41684″ ; au carré : 0,17375.
2. Exemple où le plancher domine : L = 32 j, H = 0,5 j. Partie puissance : 10^(−2,5337) = 0,00293″, au carré 0,000009 ; somme avec 0,17375 = 0,173756 ; racine = 0,41685″, c'est-à-dire le plancher. La loi v1 (sans plancher) annoncerait 0,0066″, sous le bruit d'une mesure.
3. Cellules mesurées sous le plancher : 125 sur 1 839 (6,8 % : apprentissage 48 sur 903, test 26 sur 335, réplication 51 sur 601). Le plancher n'est donc pas un minimum absolu des mesures, c'est un minimum de la médiane annoncée ; la page dit « ne descend jamais » (glossaire) et « l'erreur ne descend pas sous cette valeur » (tuile).
4. Lien avec le bruit des mesures (hypothèse du registre, M19) : le rms médian des ajustements aux moindres carrés de l'apprentissage vaut 0,291″ (202 ajustements, 0,31″ pour L ≥ 8 j). La médiane d'une distance 2D entre une prédiction parfaite et une mesure bruitée de σ = 0,29″ par coordonnée vaut 1,177 × 0,29 = 0,34″ ; avec le bruit propre de l'orbite on s'approche de 0,42″. C'est le bon ordre de grandeur, pas une égalité démontrée.
5. Intervalle à 95 % du plancher (bootstrap des 60 objets, revue) : 0,30 à 0,56″ ; la valeur 0,42″ n'est pas connue à mieux que ±0,13″.

**Algorithme : Lecture d'un champ de tournoi_lois.json ou de labo.json › loi, mise en forme par la page.** La page ne calcule rien : elle affiche le champ du fichier, en le formatant (facteur, pourcentage, signe).

*Pourquoi lui :* Le chiffre est celui de la loi scellée ; la page le prend dans le fichier pour qu'aucune valeur ne soit écrite à la main.

**Données.** source : Observations optiques brutes du MPC (format 80 colonnes) de 179 géocroiseurs de 2025, téléchargées le 09/12/2026 ; liste d'objets : data/raw/neo_recents.json (80 objets, JPL SBDB, apprentissage et test) et data/raw/neo_ete2025.json (680 objets, JPL SBDB, tirage de 100 pour la réplication). ; combien : 1 839 cellules (objet × durée observée × classe d'horizon) sur 179 objets : 903 cellules de 60 objets d'apprentissage, 335 de 20 objets de test, 601 de 99 objets de réplication (2025 RB n'a produit aucune cellule). Une cellule est la médiane des erreurs de prédiction de toutes les observations réelles postérieures dans une classe d'horizon. ; periode : Apprentissage et test : premières observations du 02/09 au 12/11/2025 (la loi est apprise sur des objets découverts de septembre à novembre). Réplication : premières observations SBDB du 01/06 au 31/08/2025, donc avant. Observations de vérité jusqu'à fin 2026. ; nettoyage : Lecture : satellite, radar, mobile et supprimées écartées (orbite.py:83). Cellules : au moins 3 mesures dans la durée, au moins une mesure nouvelle par rapport à la durée précédente, observations de vérité postérieures d'au moins 0,5 j à la dernière mesure ajustée, erreur strictement positive (26_loi_precision.py:66-95, 104-112). Exclusions : 40 combinaisons objet × durée sur les 20 objets de test, 428 sur les 99 de réplication (dont 36 par le défaut « NoneType », registry/additif_T1_2026-12-09.json).

**Preuve.**

- code : `pipeline/26_loi_precision.py:57-101 — mesure_objet : pour chaque durée L de [0,125 ; 1 ; 2 ; 4 ; 8 ; 16 ; 32] jours, grille (L ≤ 1 j) ou ajuste7 à 6 paramètres (L > 1 j), puis erreur angulaire de toutes les observations postérieures de plus de 0,5 j, médiane par classe d'horizon.`
- code : `pipeline/26_loi_precision.py:104-116 — points() (log10 de l'arc réel, de l'horizon médian et de l'erreur médiane) et loi v1.`
- code : `pipeline/31_verdict_loi.py:17-41 — lois v1 et v2, juge() : cellules éligibles (≥ 5 objets), médiane signée des résidus par cellule, C1 et C2.`
- code : `src/trajectoires/yarkovsky.py:51-54 — predit : erreur angulaire des positions prédites.`
- code : `registry/loi_precision_v2_scellee_2026-12-09.json:motif — « la figure montre que les erreurs ne descendent pas sous ≈ 0,3″ aux longues durées (bruit des mesures) ».`
- code : `/Users/hugob/Dev/artifacts-pages/laboratoire/index.html:819 — tuile ; :754-756 — plancher dans loiV2.`
- test : `tests/test_configs.py::test_objets_coherents — 60 objets d'apprentissage, 20 de test, disjoints ; la liste de la réplication est disjointe des 80 autres.`
- test : `tests/test_configs.py::test_plancher_de_bruit_arrondi_du_registre — le plancher de configs/croissance_chaos.json est 10^log10_plancher arrondi à 0,42″.`
- test : `tests/test_registre.py::test_empreinte[loi_precision_v2_scellee_2026-12-09.json] et [loi_precision_scellee_2026-12-09.json] — les sceaux du registre n'ont pas changé.`
- test : `Aucun test automatique ne rejoue les chiffres de la loi (tests/test_regression.py ne rejoue que Galois et plan B). Preuve de remplacement : rejeu de cette revue, v1 retrouvée exactement, v2 retrouvée à 10⁻⁵ près, verdict T1, réplication et tournoi retrouvés au chiffre près.`
- sceau : loi v1 : registry/loi_precision_scellee_2026-12-09.json (tag loi-precision-scellee, 14:51:31+01:00) ; loi v2 : registry/loi_precision_v2_scellee_2026-12-09.json (tag loi-precision-v2-scellee, 14:52:28+01:00, avant le résultat du test) ; préenregistrement : prereg_loi_precision_2026-12-09.json (tag prereg-loi-precision, 14:32:07+01:00) ; verdict T1 : tag verdict-T1 (14:56:57+01:00) ; réplication : tags prereg-replication-loi et verdict-replication. Tournoi : non scellé (exploratoire).
- rejouer : `cd /Users/hugob/Dev/trajectoires && make loi   # long : 26 apprentissage, 26 test, 27 figure, 31 verdict ; make replication # 32 ; python pipeline/41_tournoi_lois.py # tournoi, 37 s sur 8 cœurs ; rejeu sans écrire dans le dépôt : /private/tmp/claude-501/s/239419387922/scratchpad/labo-v4/w45/{fit_v2,repl,resid,t41}.py avec .venv/bin/python`
- résultat : `registry/loi_precision_v2_scellee_2026-12-09.json › coefficients.log10_plancher, plancher_arcsec = 0,416835`

**Hypothèses.**

- L'erreur de mesure est indépendante de l'erreur de prolongement de l'orbite : leurs carrés s'ajoutent (somme en quadrature).

**Limites.**

- Le registre justifie un plancher « ≈ 0,3″ » vu sur la figure ; la valeur ajustée est 0,417″ : divergence de 0,1″ (non contradictoire, le premier chiffre est une lecture graphique).
- Le plancher a été ajouté après avoir vu la figure d'apprentissage (v2, scellée avant le résultat du test mais pas avant la figure) : choix de forme guidé par les données.
- Il mélange bruit des mesures de la vérité et incertitude de l'orbite : non séparés.

**Questions du jury.**

- **Le plancher est-il le bruit des mesures ?** Même ordre de grandeur (rms médian 0,29-0,31″ contre 0,417″), pas égalité : le rapport est de 1,4. Le registre dit « égal au bruit des mesures » (M19) : surinterprétation.
- **Pourquoi l'ajouter en quadrature ?** Parce que deux sources d'erreur indépendantes s'ajoutent en quadrature. C'est une hypothèse de forme, non testée contre une autre forme (par exemple somme simple ou maximum) dans le dépôt.
- **Que se passe-t-il pour des mesures plus précises (par exemple Gaia, 0,01″) ?** Le plancher resterait à 0,42″ : il est calibré sur les mesures du MPC de 2025 (stations de suivi). Hors domaine, non prouvé.
- **La loi v2 a-t-elle été modifiée après avoir vu le test ?** Non : scellée à 14:52:28+01:00, le fichier de résultats du test date de 14:56:19 (horodatage du système) et son empreinte est dans le verdict. Mais la forme du plancher vient de la figure d'apprentissage.

### Erreur de prédiction contre durée observée (graphique principal du chapitre 5), avec les formules des lois v1 et v2

*graphique principal (canvas cLoi, index.html:762-781 ; légende et formules : 820-822)* · identifiant `ch5-graphique-loi`

**En une phrase.** Chaque point est un cas réel (un objet, une durée observée, une classe d'horizon) : plus on a observé longtemps (vers la droite), plus l'erreur de prédiction (en hauteur) est basse ; les courbes sont la loi.

**Ce qui est calculé.** Les 1 238 points viennent de labo.json › loi.points : [durée observée en jours, horizon médian en jours, erreur médiane en secondes d'arc, phase]. Ils sont 903 ronds (60 objets d'apprentissage) et 335 carrés (20 objets de test). La couleur est la classe d'horizon. Les courbes sont tracées par la page, par la loi v2 (trait plein) et la loi v1 (tirets), pour cinq horizons représentatifs. Les deux axes sont logarithmiques. Les tirets horizontaux marquent un champ de 1° et le ciel entier (648 000″). Les 601 points de la réplication ne sont pas dessinés.

**Formule.**

`v1 : log10 e = a + b·log10 L + c·log10 H + d·log10 L·log10 H ;  v2 : log10 e = min( ½·log10( f² + 10^(2·(a + b·log10 L + c·log10 H)) ), log10 648 000 )  [f = 10^log10_plancher] ;  forme en clair : e = √( 0,4168² + (2,0945 · H^1,6009 / L^1,5765)² ) plafonné à 648 000″`

| Symbole | Sens |
|---|---|
| e | erreur de prédiction annoncée, en secondes d'arc (médiane des erreurs de toutes les observations réelles d'une classe d'horizon) |
| L | durée observée, en jours : intervalle entre la première et la dernière mesure utilisées (arc réel) |
| H | horizon : jours entre la dernière mesure ajustée et l'instant prédit (médiane de la classe) |
| a | v2 : 0,32109 (10^a = 2,0945″ : l'erreur à L = 1 j et H = 1 j sans plancher) ; v1 : 0,47503 |
| b | exposant de L : v2 −1,5765 ; v1 −1,4721 |
| c | exposant de H : v2 +1,6009 ; v1 +1,4661 |
| d | v1 seulement : terme croisé, −0,0105 (quasi nul) |
| f | plancher de la v2 : 10^−0,380035 = 0,4168″ |
| 648 000 | tout le ciel en secondes d'arc (180° × 3 600) : l'erreur d'une position sur le ciel ne peut pas dépasser 180° |

**Pas à pas, avec nos valeurs.**

1. Chaque point : [arc_j, h_med, err_med_arcsec, phase] = par exemple [0,0936 ; 0,708 ; 49,87 ; apprentissage]. Axe horizontal log10 de l'arc ; axe vertical log10 de l'erreur ; couleur = classe de l'horizon h_med.
2. Classes d'horizon et nombre de points tracés (calcul de la page, classeDe) : 0,5 à 2 j : 176 ; 2 à 7 j : 270 ; 7 à 30 j : 373 ; 30 à 100 j : 307 ; plus de 100 j : 112 ; total 1 238 = 903 + 335.
3. Courbes : la page choisit un horizon représentatif par classe, 1 ; 3,7 ; 14,5 ; 55 ; 200 jours (index.html:750). Les médianes réelles des horizons des points sont 1,04 ; 4,11 ; 16,2 ; 44,0 ; 143 jours. Les courbes ne sont donc pas exactement celles des nuages de points de leur couleur (surtout les deux dernières) ; le script de la figure du dépôt utilise d'autres valeurs encore (1 ; 4 ; 15 ; 60 ; 200, configs/figure_loi.json).
4. Exemple de lecture d'un point de la courbe de la classe 7 à 30 j (horizon représentatif 14,5 j) pour L = 1 j : partie puissance = 2,0945 × 14,5^1,6009 / 1^1,5765 = 151,5″ ; avec le plancher √(0,1738 + 22 944) = 151,5″.
5. Ajustement de la v1 : moindres carrés ordinaires de log10 e sur (1, log10 L, log10 H, log10 L·log10 H), 903 cellules de 60 objets (26_loi_precision.py:129-131) : a = 0,47503 ; b = −1,47212 ; c = 1,46606 ; d = −0,01052 ; R² = 0,8159 ; dispersion 0,7491 dex. Rejeu : coefficients retrouvés exactement.
6. Ajustement de la v2 : moindres carrés non linéaires sur les mêmes 903 cellules (4 paramètres a, b, c, f) : R² = 0,8255 ; dispersion 0,7292 dex. Rejeu de cette revue (scipy.optimize.least_squares, perte quadratique) : a = 0,321087 ; b = −1,576518 ; c = 1,600916 ; f = −0,380033, soit les valeurs scellées à 10⁻⁵ près. La perte « soft_l1 » donnerait (0,288 ; −1,599 ; 1,609 ; −0,390) : ce n'est pas celle qui a servi.

**Algorithme : Régression log-log par moindres carrés : linéaire (v1), non linéaire avec plancher en quadrature et plafond (v2).** Il cherche, parmi les formes « erreur = constante × horizon^c / durée^|b| », celle qui passe au plus près des points dans l'espace des logarithmes ; la v2 ajoute un plancher (l'erreur ne descend pas sous le bruit) et un plafond (tout le ciel).

*Pourquoi lui :* Les points s'alignent en échelle logarithmique sur une pente (R² 0,82), puis s'aplatissent aux longues durées : la figure d'apprentissage a motivé le plancher. Résultat mesuré : v2 corroborée sur le test (22 cellules sur 29, 75,9 % contre 70 % requis) quand v1 ne l'est pas (20 sur 29, 69,0 %) ; sur 1 839 cellules, v2 0,4386 dex, v2 réajustée 0,4549 dex.

| Alternative | Résultat | Pourquoi écartée |
|---|---|---|
| Loi v1 (log-linéaire avec terme croisé) | test : 69,0 % des cellules à un facteur 2 (réfutée d'une cellule), écart médian 0,492 dex ; v2 : 75,9 % et 0,461 dex | prolonge ses droites au-delà du bruit (0,0066″ à L = 32 j, H = 0,5 j) ; gardée dans les tirets de la figure |
| Modèle nul (médiane par classe d'horizon) | 1,193 dex (×15,6) sur 1 839 cellules ; 1,168 sur le test | ignore la durée observée ; 2,7 fois moins bon que la loi sur l'échelle logarithmique |
| Gradient boosting, régression linéaire complète, v2 + variables d'observation | 0,422 ; 0,461 ; 0,418 dex en validation croisée par objet | aucun ne bat la v2 figée de façon prouvée (voir fiche du tournoi) |

**Données.** source : Observations optiques brutes du MPC (format 80 colonnes) de 179 géocroiseurs de 2025, téléchargées le 09/12/2026 ; liste d'objets : data/raw/neo_recents.json (80 objets, JPL SBDB, apprentissage et test) et data/raw/neo_ete2025.json (680 objets, JPL SBDB, tirage de 100 pour la réplication). ; combien : 1 839 cellules (objet × durée observée × classe d'horizon) sur 179 objets : 903 cellules de 60 objets d'apprentissage, 335 de 20 objets de test, 601 de 99 objets de réplication (2025 RB n'a produit aucune cellule). Une cellule est la médiane des erreurs de prédiction de toutes les observations réelles postérieures dans une classe d'horizon. ; periode : Apprentissage et test : premières observations du 02/09 au 12/11/2025 (la loi est apprise sur des objets découverts de septembre à novembre). Réplication : premières observations SBDB du 01/06 au 31/08/2025, donc avant. Observations de vérité jusqu'à fin 2026. ; nettoyage : Lecture : satellite, radar, mobile et supprimées écartées (orbite.py:83). Cellules : au moins 3 mesures dans la durée, au moins une mesure nouvelle par rapport à la durée précédente, observations de vérité postérieures d'au moins 0,5 j à la dernière mesure ajustée, erreur strictement positive (26_loi_precision.py:66-95, 104-112). Exclusions : 40 combinaisons objet × durée sur les 20 objets de test, 428 sur les 99 de réplication (dont 36 par le défaut « NoneType », registry/additif_T1_2026-12-09.json).

**Preuve.**

- code : `pipeline/26_loi_precision.py:57-101 — mesure_objet : pour chaque durée L de [0,125 ; 1 ; 2 ; 4 ; 8 ; 16 ; 32] jours, grille (L ≤ 1 j) ou ajuste7 à 6 paramètres (L > 1 j), puis erreur angulaire de toutes les observations postérieures de plus de 0,5 j, médiane par classe d'horizon.`
- code : `pipeline/26_loi_precision.py:104-116 — points() (log10 de l'arc réel, de l'horizon médian et de l'erreur médiane) et loi v1.`
- code : `pipeline/31_verdict_loi.py:17-41 — lois v1 et v2, juge() : cellules éligibles (≥ 5 objets), médiane signée des résidus par cellule, C1 et C2.`
- code : `src/trajectoires/yarkovsky.py:51-54 — predit : erreur angulaire des positions prédites.`
- code : `pipeline/34_labo_donnees.py:195-204 — assemblage de labo.json › loi : coefficients scellés v1 et v2 et points [arc_j, h_med, err_med_arcsec, phase] des phases apprentissage et test.`
- code : `/Users/hugob/Dev/artifacts-pages/laboratoire/index.html:750 — CLASSES ; :752-757 — loiV1, loiV2 (somme en quadrature calculée avec une astuce log-sum-exp stable) ; :759 — lawPoints ; :762-781 — drawLoi ; :820-822 — légende et formules.`
- code : `pipeline/27_figure_loi.py:33-45 — la figure du dépôt (PNG), même loi.`
- test : `tests/test_configs.py::test_objets_coherents — 60 objets d'apprentissage, 20 de test, disjoints ; la liste de la réplication est disjointe des 80 autres.`
- test : `tests/test_configs.py::test_plancher_de_bruit_arrondi_du_registre — le plancher de configs/croissance_chaos.json est 10^log10_plancher arrondi à 0,42″.`
- test : `tests/test_registre.py::test_empreinte[loi_precision_v2_scellee_2026-12-09.json] et [loi_precision_scellee_2026-12-09.json] — les sceaux du registre n'ont pas changé.`
- test : `Aucun test automatique ne rejoue les chiffres de la loi (tests/test_regression.py ne rejoue que Galois et plan B). Preuve de remplacement : rejeu de cette revue, v1 retrouvée exactement, v2 retrouvée à 10⁻⁵ près, verdict T1, réplication et tournoi retrouvés au chiffre près.`
- test : `tests/test_configs.py::test_la_figure_suit_les_classes_de_la_loi — les classes de configs/figure_loi.json suivent celles de configs/loi_precision.json.`
- sceau : loi v1 : registry/loi_precision_scellee_2026-12-09.json (tag loi-precision-scellee, 14:51:31+01:00) ; loi v2 : registry/loi_precision_v2_scellee_2026-12-09.json (tag loi-precision-v2-scellee, 14:52:28+01:00, avant le résultat du test) ; préenregistrement : prereg_loi_precision_2026-12-09.json (tag prereg-loi-precision, 14:32:07+01:00) ; verdict T1 : tag verdict-T1 (14:56:57+01:00) ; réplication : tags prereg-replication-loi et verdict-replication. Tournoi : non scellé (exploratoire).
- rejouer : `cd /Users/hugob/Dev/trajectoires && make loi   # long : 26 apprentissage, 26 test, 27 figure, 31 verdict ; make replication # 32 ; python pipeline/41_tournoi_lois.py # tournoi, 37 s sur 8 cœurs ; rejeu sans écrire dans le dépôt : /private/tmp/claude-501/s/239419387922/scratchpad/labo-v4/w45/{fit_v2,repl,resid,t41}.py avec .venv/bin/python`
- résultat : `results/labo.json › loi.{v1,v2,points} ; results/figures/loi_precision.png`

**Hypothèses.**

- Entre 0,005 et 32 jours de durée et 0,5 à 380 jours d'horizon, log10 e est linéaire en log10 L et log10 H au-dessus du plancher.
- La médiane d'une classe d'horizon est représentée par l'horizon médian de la classe (h_med) : la loi est appliquée à H = h_med.
- Une cellule vaut un point : les cellules d'un même objet ne sont pas indépendantes, ce qui n'affecte pas les coefficients mais l'incertitude.

**Limites.**

- La réplication (601 cellules, la plus défavorable) n'est pas sur le graphique : le lecteur voit apprentissage et test seulement.
- Les courbes sont tracées à des horizons représentatifs qui ne sont pas les horizons médians des points (200 contre 143 j, 55 contre 44 j).
- 125 cellules sur 1 839 (6,8 %) ont une erreur sous le plancher ; la dispersion autour de la loi est grande (écart typique 0,73 dex, soit un facteur 5,4).
- Aucun intervalle autour de la courbe : la loi donne une médiane, pas une bande.
- Le script qui a ajusté la v2 n'est pas dans le dépôt (seul le résultat est scellé) : le rejeu de cette revue reconstruit la méthode, il n'exécute pas le code d'origine.

**Questions du jury.**

- **Pourquoi une loi de puissance et un plancher plutôt qu'un modèle physique complet ?** Le but est d'annoncer l'ordre de grandeur de l'erreur pour n'importe quel objet avec deux nombres. Un modèle complet exigerait la covariance de chaque ajustement, dont l'honnêteté est mauvaise (couverture formelle 62 % à 2 j, 87 % à 32 j, T2).
- **La v2 n'est-elle pas surajustée à la figure d'apprentissage ?** Elle a 4 paramètres pour 903 cellules. Le test sur 20 objets neufs lui est favorable (écart 0,461 dex, à comparer à 0,4207 en apprentissage) et la réplication aussi (0,4853) : la dégradation est de 0,06 dex en tout. La forme (plancher) a été vue sur la figure d'apprentissage : cela ne peut pas être exclu.
- **Deux lois ont été testées sur les mêmes objets : y a-t-il un problème de comparaisons multiples ?** Oui : le registre le dit (« multiplicité »). Il n'y a pas de correction ; l'écart v1/v2 tient à 2 cellules sur 29 (20 contre 22). Les deux sont publiées.
- **Pourquoi 648 000″ ?** 180° × 3 600″ : la plus grande séparation possible entre deux directions. L'erreur la plus grande mesurée est 620 719″ (2025 QS13, réplication, durée 0,125 j, horizon 4,1 j) ; la plus grande de l'apprentissage et du test est 615 179″ (2025 TT2).
- **Pourquoi des ronds pour l'apprentissage et des carrés pour le test ?** Pour que le lecteur voie que le test (335 points) s'aligne sur la loi comme l'apprentissage : 33,7 % à un facteur 2 contre 38,2 %. Les 5 objets de la page font partie des ronds.
- **Le graphique montre-t-il une dérive entre phases ?** Il ne montre pas la réplication. Le biais passe de −0,03 dex (apprentissage) et −0,02 (test) à +0,113 (réplication) : la loi sous-estime de 30 % sur les objets découverts avant, non visible sur le graphique.

### Comment la loi a été apprise sur 60 objets puis jugée à l'aveugle sur 20 autres (ronds et carrés du graphique)

*explication demandée : la page montre seulement les ronds (apprentissage) et les carrés (test) ; le verdict n'est pas affiché dans le chapitre 5* · identifiant `ch5-apprentissage-puis-test-aveugle`

**En une phrase.** On a fixé la règle de réussite par écrit, appris la loi sur 60 objets, scellé la loi, puis seulement ensuite téléchargé 20 autres objets pour voir si la loi y tenait : la v2 a réussi de justesse, la v1 a échoué d'une cellule.

**Ce qui est calculé.** Pour chaque objet et chaque durée (0,125 ; 1 ; 2 ; 4 ; 8 ; 16 ; 32 jours), on ajuste l'orbite sur les mesures de cette durée, on prédit toutes les observations réelles ultérieures de plus d'un demi-jour, et on note l'erreur médiane par classe d'horizon. On ajuste la loi sur les 903 cellules d'apprentissage, on la fige, puis on compare ses prédictions aux cellules du test. Critère C1 : au moins 70 % des cellules (au moins 5 objets) ont une médiane de résidu dans ±log10 2. Critère C2 : l'écart médian de la loi est plus petit que celui du modèle nul.

**Formule.**

`C1 : part des cellules (L, classe) avec |médiane_objets(log10 e_mesurée − log10 e_loi)| ≤ log10 2 ≥ 70 % ;  C2 : médiane|r_loi| < médiane|r_nul|`

| Symbole | Sens |
|---|---|
| cellule (L, classe) | ici une cellule regroupe tous les objets pour une durée nominale L et une classe d'horizon ; elle est éligible si elle compte au moins 5 objets |
| r | résidu signé en dex : log10(e mesurée) − log10(e prédite) |

**Pas à pas, avec nos valeurs.**

1. Ordre écrit d'avance (registry/prereg_loi_precision_2026-12-09.json, champ « ordre ») : 1) commit du préenregistrement ; 2) phase apprentissage qui scelle la loi ; 3) commit de la loi ; 4) seulement ensuite téléchargement et phase test. Preuve d'antériorité : tags git prereg-loi-precision 14:32:07, loi-precision-scellee 14:51:31, loi-precision-v2-scellee 14:52:28, verdict-T1 14:56:57 (+01:00) ; les fichiers des 20 objets de test ont été créés entre 14:51:40 et 14:54:27, le fichier de résultats du test à 14:56:19.
2. Apprentissage : 60 objets « déjà en cache » (banc de réglage, O1, O1-bis), 903 cellules. Test : « les 20 objets restants de neo_recents.json, jamais téléchargés » (prereg, regle_tirage) : le tirage du test n'est donc pas un tirage au hasard parmi tous les objets, c'est le reste d'une liste.
3. Test : 20 objets, 335 cellules de points, 29 cellules éligibles (durée × classe, ≥ 5 objets). Résultat recalculé par cette revue (pipeline/31_verdict_loi.py rejoué) : v2 : 22 cellules sur 29 = 75,9 % (C1 tenu, seuil 70 %), écart médian 0,461 dex (facteur 2,89) contre 1,168 pour le modèle nul (C2 tenu), biais −0,020 dex → corroborée. v1 : 20 sur 29 = 69,0 % (C1 manqué d'une cellule), écart 0,492 (facteur 3,11) → réfutée.
4. Fragilité (registry/additif_T1_2026-12-09.json et docs/decouvertes.md M19) : 6 calculs ont échoué (« NoneType ») sur 2025 SH85 et 2025 UF10 et ont été comptés comme exclusions ; en les réintégrant avec le départ corrigé de initial.py, la v2 tombe à 70,0 % (21 sur 30) : corroborée au seuil exact (chiffre du registre, non recalculé ici). Bootstrap sur les objets du test : probabilité d'atteindre 70 % sur un tirage voisin ≈ 0,32 (registre) ; cette revue obtient 0,29 avec sa propre rééchantillonnage (médiane 63 %, IC95 39 à 85 %), le script d'origine n'étant pas dans le dépôt.
5. Puissance statistique : avec 29 cellules, une proportion de 75,9 % a une erreur type de √(0,759 × 0,241 / 29) = 0,079, soit 7,9 points : l'écart de 5,9 points avec le seuil de 70 % n'est pas distinguable du hasard d'échantillonnage.

**Algorithme : Test à l'aveugle préenregistré, critères C1 et C2, loi scellée avant téléchargement des données de test.** Il empêche de régler la loi sur le test : les règles et les coefficients sont publiés avant que les 20 objets soient seulement téléchargés ; les tags git et les empreintes sha256 prouvent l'ordre.

*Pourquoi lui :* Un test où les données de test sont vues pendant la mise au point donne un résultat trop beau (fuite). Le sceau a été vérifié ici : l'empreinte des résultats d'apprentissage (4c186546…) et du test (e4897ea8…) correspond à celle du registre.

| Alternative | Résultat | Pourquoi écartée |
|---|---|---|
| Validation croisée sur les 80 objets | non fait pour T1 ; le tournoi (M23) la fait sur 179 objets | la règle devait juger une prédiction fixée à l'avance, pas un modèle réajusté |

**Données.** source : Observations optiques brutes du MPC (format 80 colonnes) de 179 géocroiseurs de 2025, téléchargées le 09/12/2026 ; liste d'objets : data/raw/neo_recents.json (80 objets, JPL SBDB, apprentissage et test) et data/raw/neo_ete2025.json (680 objets, JPL SBDB, tirage de 100 pour la réplication). ; combien : 1 839 cellules (objet × durée observée × classe d'horizon) sur 179 objets : 903 cellules de 60 objets d'apprentissage, 335 de 20 objets de test, 601 de 99 objets de réplication (2025 RB n'a produit aucune cellule). Une cellule est la médiane des erreurs de prédiction de toutes les observations réelles postérieures dans une classe d'horizon. ; periode : Apprentissage et test : premières observations du 02/09 au 12/11/2025 (la loi est apprise sur des objets découverts de septembre à novembre). Réplication : premières observations SBDB du 01/06 au 31/08/2025, donc avant. Observations de vérité jusqu'à fin 2026. ; nettoyage : Lecture : satellite, radar, mobile et supprimées écartées (orbite.py:83). Cellules : au moins 3 mesures dans la durée, au moins une mesure nouvelle par rapport à la durée précédente, observations de vérité postérieures d'au moins 0,5 j à la dernière mesure ajustée, erreur strictement positive (26_loi_precision.py:66-95, 104-112). Exclusions : 40 combinaisons objet × durée sur les 20 objets de test, 428 sur les 99 de réplication (dont 36 par le défaut « NoneType », registry/additif_T1_2026-12-09.json).

**Preuve.**

- code : `pipeline/26_loi_precision.py:57-101 — mesure_objet : pour chaque durée L de [0,125 ; 1 ; 2 ; 4 ; 8 ; 16 ; 32] jours, grille (L ≤ 1 j) ou ajuste7 à 6 paramètres (L > 1 j), puis erreur angulaire de toutes les observations postérieures de plus de 0,5 j, médiane par classe d'horizon.`
- code : `pipeline/26_loi_precision.py:104-116 — points() (log10 de l'arc réel, de l'horizon médian et de l'erreur médiane) et loi v1.`
- code : `pipeline/31_verdict_loi.py:17-41 — lois v1 et v2, juge() : cellules éligibles (≥ 5 objets), médiane signée des résidus par cellule, C1 et C2.`
- code : `src/trajectoires/yarkovsky.py:51-54 — predit : erreur angulaire des positions prédites.`
- code : `pipeline/26_loi_precision.py:24-31,121-123 — empreintes vérifiées au démarrage ; la phase test refuse de tourner si la loi n'est pas scellée ou si un objet de test a déjà été téléchargé.`
- code : `pipeline/26_loi_precision.py:129-146 — ajustement de la v1 et scellement ; :147-160 — C1 et C2 sur le test.`
- test : `tests/test_configs.py::test_objets_coherents — 60 objets d'apprentissage, 20 de test, disjoints ; la liste de la réplication est disjointe des 80 autres.`
- test : `tests/test_configs.py::test_plancher_de_bruit_arrondi_du_registre — le plancher de configs/croissance_chaos.json est 10^log10_plancher arrondi à 0,42″.`
- test : `tests/test_registre.py::test_empreinte[loi_precision_v2_scellee_2026-12-09.json] et [loi_precision_scellee_2026-12-09.json] — les sceaux du registre n'ont pas changé.`
- test : `Aucun test automatique ne rejoue les chiffres de la loi (tests/test_regression.py ne rejoue que Galois et plan B). Preuve de remplacement : rejeu de cette revue, v1 retrouvée exactement, v2 retrouvée à 10⁻⁵ près, verdict T1, réplication et tournoi retrouvés au chiffre près.`
- test : `tests/test_gel.py::test_fichier_scelle[pipeline/26_loi_precision.py] — le script de la loi n'a pas changé depuis le sceau (sha256 90305ef5…).`
- sceau : loi v1 : registry/loi_precision_scellee_2026-12-09.json (tag loi-precision-scellee, 14:51:31+01:00) ; loi v2 : registry/loi_precision_v2_scellee_2026-12-09.json (tag loi-precision-v2-scellee, 14:52:28+01:00, avant le résultat du test) ; préenregistrement : prereg_loi_precision_2026-12-09.json (tag prereg-loi-precision, 14:32:07+01:00) ; verdict T1 : tag verdict-T1 (14:56:57+01:00) ; réplication : tags prereg-replication-loi et verdict-replication. Tournoi : non scellé (exploratoire).
- rejouer : `cd /Users/hugob/Dev/trajectoires && make loi   # long : 26 apprentissage, 26 test, 27 figure, 31 verdict ; make replication # 32 ; python pipeline/41_tournoi_lois.py # tournoi, 37 s sur 8 cœurs ; rejeu sans écrire dans le dépôt : /private/tmp/claude-501/s/239419387922/scratchpad/labo-v4/w45/{fit_v2,repl,resid,t41}.py avec .venv/bin/python`
- résultat : `registry/verdict_loi_precision_2026-12-09.json ; results/loi_precision_test.json (sha256 e4897ea8…)`

**Hypothèses.**

- Les 20 objets de test sont exchangeables avec ceux de l'apprentissage (même liste, même période) : vrai par construction, mais cela limite la portée à la même période de découverte et aux objets suivis plus de 31 jours (biais de survie).
- La médiane par cellule d'une durée nominale et d'une classe d'horizon est un bon résumé de l'erreur de plusieurs objets.

**Limites.**

- La v2 a été conçue après avoir vu la figure d'apprentissage, scellée avant les résultats du test mais non avant la décision de la tester : deux lois sur le même test (multiplicité, non corrigée).
- 6 exclusions de calcul favorisent la loi (additif T1) ; la v2 passe à 70,0 % en les réintégrant.
- 20 objets, 29 cellules : un objet pèse lourd dans une cellule.
- Le sceau est local à Git : horodatage non certifié par un tiers (priorité 2 des questions ouvertes, docs/decouvertes.md).

**Questions du jury.**

- **Qu'est-ce qui prouve que la loi n'a pas été ajustée sur le test ?** L'ordre des commits et des tags (14:51:31 loi v1, 14:52:28 loi v2, 14:56:57 verdict), les horodatages système des fichiers de test (créés 14:51:40 à 14:54:27), et les empreintes sha256 des fichiers de résultats recopiées dans le registre et retrouvées ici. Un horodatage local peut en principe être falsifié ; l'ancrage externe n'est pas fait.
- **Pourquoi 2 objets ont-ils été exclus ?** Parce que le départ de l'ajustement (solution de la grille de 3 h) était faux de 100° quand une durée n'ajoute aucune mesure : rms de 364 000″ sur UF10. Le défaut est connu, déclaré, non corrigé dans le script scellé ; il flatte la loi.
- **Le verdict « corroboré » est-il robuste ?** Non : 22/29 contre un seuil à 20,3/29 ; 1 cellule de marge. En réintégrant les exclus, 21/30 = 70,0 %. Le registre parle de « corroboré à la limite ».
- **La v1 réfutée d'une cellule contre la v2 corroborée par 2 cellules : l'écart est-il significatif ?** Non, pas statistiquement. Les deux lois sont publiées et la v2 est retenue pour sa forme physique ; la différence de 2 cellules sur 29 n'est pas testée.
- **Les 20 objets de test sont-ils un échantillon au hasard ?** Ce sont les 20 objets restants de neo_recents.json après constitution des 60 d'apprentissage ; la règle de sélection de neo_recents.json n'est pas documentée (docs/eda.md : « les minima observés suggèrent un filtre »).

### Calculateur

*pour aller plus loin, carte « Calculateur » (index.html:782-792 pour le calcul, 823 pour le formulaire)* · identifiant `ch5-calculateur`

**En une phrase.** On tape une durée d'observation et un horizon de prédiction, et la page annonce l'erreur de prédiction typique de la loi v2, avec un repère familier.

**Ce qui est calculé.** La page lit la durée L (en heures ou en jours) et l'horizon H (en jours), refuse les valeurs nulles ou négatives, puis applique la loi v2 pour donner l'erreur en secondes d'arc, plafonnée à tout le ciel. Elle calcule aussi la loi v1 pour comparaison, traduit l'erreur en objet familier et dit si elle tient dans le demi-champ d'un télescope de 1° ou de 3°. Un losange « votre cas » est posé sur le graphique principal.

**Formule.**

`u = 2·(a + b·log10 L + c·log10 H) ;  f = 2·log10_plancher ;  m = max(u, f) ;  e = 10^min( ½·(m + log10(10^(u−m) + 10^(f−m))), log10 648 000 ) ;  dans un champ de X° si e ≤ X × 3 600 / 2`

| Symbole | Sens |
|---|---|
| L | durée observée en jours (heures ÷ 24 si l'unité choisie est l'heure) |
| H | horizon en jours |
| a, b, c, log10_plancher | 0,32109 ; −1,5765 ; 1,6009 ; −0,38004 (labo.json › loi.v2) |
| m | le plus grand des deux termes : astuce de calcul (log-sum-exp) qui évite les dépassements de capacité ; le résultat est e = √(plancher² + (puissance)²) |
| X × 3 600 / 2 | demi-champ en secondes d'arc : 1 800″ pour 1°, 5 400″ pour 3° |

**Pas à pas, avec nos valeurs.**

1. Exemple 1, valeurs affichées par défaut (2025 UV, fenêtre de 3 h, première cible) : L = 0,88 h = 0,88 / 24 = 0,03667 j ; H = 1,66 j. log10 L = −1,43573 ; log10 H = 0,22011. b·log10 L = 2,26345 ; c·log10 H = 0,35237 ; a + … = 2,93691. Partie puissance 10^2,93691 = 864,80″ ; carré 747 873 ; plancher² = 0,17375 ; somme 747 873,46 ; racine = 864,80″.
2. Affichage de la page : « Erreur prédite : 865″ », puis « Comme une pièce de 2 cm vue à 4,8 m. ≈ 865″ pour 0,9 h observés et un horizon de 1,7 j · loi v1 : 822″ · dans un champ de 1° : oui · dans un champ de 3° : oui » : 4 125,3 / 864,8 = 4,77 m ; v1 = 821,5″ ; 864,8 ≤ 1 800 et ≤ 5 400. Le calcul a été exécuté avec les vraies fonctions loiV1 et loiV2 de la page sous Node (v22) : 864,7968″ et 821,5079″.
3. Exemple 2, cas réel hors page : 2025 UV, ajustement sur 8 jours, arc 6,7433 j, horizon 36,138 j (30 à 100 j). log10 L = 0,82887 ; log10 H = 1,55796. b·log10 L = −1,30673 ; c·log10 H = 2,49417 ; lin = 0,32109 −1,30673 + 2,49417 = 1,50852. Partie puissance 10^1,50852 = 32,2496″ ; carré 1 040,04 ; plus 0,17375 = 1 040,21 ; racine = 32,252″. Erreur mesurée dans la base : 31,8534″ (18 observations réelles), écart −0,0054 dex (facteur 1,01). Loi v1 : 33,5″.
4. Même objet, classe 7 à 30 j (horizon médian 8,197 j) : loi 3,028″ contre 3,0495″ mesurés ; classe 2 à 7 j (6,006 j) : loi 1,87″ contre 2,1209″. Attention : ces trois cellules sont d'apprentissage (les 903 cellules qui ont servi à ajuster la loi) et celles de UV à d'autres durées s'écartent bien plus : à 1 j d'arc, mesuré 6 846,64″ contre 1 419,57″ annoncés (la loi sous-estime d'un facteur 4,8) ; à 4 j d'arc, mesuré 57,81″ contre 165,18″ (la loi surestime d'un facteur 2,9).
5. Exemple 3, plancher : L = 32 j, H = 0,5 j. lin = −2,5337 ; puissance 0,00293″ ; e = √(0,17375 + 0,0000086) = 0,41685″, soit « 0,417″ » et « pièce de 2 cm vue à 9,9 km ». La loi v1 annoncerait 0,0066″.
6. Exemple 4, plafond : L = 0,0047 j (6,8 minutes), H = 500 j. lin = 8,3119 ; puissance 205 063 658″ ≫ 648 000″ ; e = min(…, 648 000) = 648 000″ ; la page écrit « Erreur prédite : 180,00° (plafond : tout le ciel) » et « soit 360,0 fois la largeur de la Lune ». La loi v1 sans plafond annoncerait 84 millions de secondes d'arc, plus que le tour du ciel (1,3 million).
7. Si L ≤ 0 ou H ≤ 0 (ou si le champ est vide), la page écrit « Entrez une durée et un horizon positifs. » (calcLire, index.html:761).

**Algorithme : Évaluation directe de la loi v2 scellée, avec plancher en quadrature et plafond à 648 000″.** Il remplace L et H dans la formule. Rien n'est appris dans le navigateur : les coefficients sont lus dans labo.json › loi.v2.

*Pourquoi lui :* C'est la loi qui a été corroborée sur le test (75,9 %) et qui reste la meilleure du tournoi sur 1 839 cellules ; la v1 est affichée pour comparaison.

| Alternative | Résultat | Pourquoi écartée |
|---|---|---|
| Loi v1 | affichée à côté ; réfutée d'une cellule au test, et irréaliste quand L est grand et H petit | pas de plancher ni de plafond |
| Gradient boosting ou autre modèle du tournoi | aucun ne bat la v2 figée de façon prouvée ; GBM s'effondre en extrapolation de durée (0,968 contre 0,379 dex) | ne s'extrapole pas, pas de forme utilisable dans un calculateur |

**Données.** source : Observations optiques brutes du MPC (format 80 colonnes) de 179 géocroiseurs de 2025, téléchargées le 09/12/2026 ; liste d'objets : data/raw/neo_recents.json (80 objets, JPL SBDB, apprentissage et test) et data/raw/neo_ete2025.json (680 objets, JPL SBDB, tirage de 100 pour la réplication). ; combien : 1 839 cellules (objet × durée observée × classe d'horizon) sur 179 objets : 903 cellules de 60 objets d'apprentissage, 335 de 20 objets de test, 601 de 99 objets de réplication (2025 RB n'a produit aucune cellule). Une cellule est la médiane des erreurs de prédiction de toutes les observations réelles postérieures dans une classe d'horizon. ; periode : Apprentissage et test : premières observations du 02/09 au 12/11/2025 (la loi est apprise sur des objets découverts de septembre à novembre). Réplication : premières observations SBDB du 01/06 au 31/08/2025, donc avant. Observations de vérité jusqu'à fin 2026. ; nettoyage : Lecture : satellite, radar, mobile et supprimées écartées (orbite.py:83). Cellules : au moins 3 mesures dans la durée, au moins une mesure nouvelle par rapport à la durée précédente, observations de vérité postérieures d'au moins 0,5 j à la dernière mesure ajustée, erreur strictement positive (26_loi_precision.py:66-95, 104-112). Exclusions : 40 combinaisons objet × durée sur les 20 objets de test, 428 sur les 99 de réplication (dont 36 par le défaut « NoneType », registry/additif_T1_2026-12-09.json).

**Preuve.**

- code : `/Users/hugob/Dev/artifacts-pages/laboratoire/index.html:752-757 — loiV1, loiV2 ; :782-792 — calcMaj (résultat, échelle, champs de 1° et 3°) ; :760 — calcDefaut (L = durée de la fenêtre du chapitre 3, H = horizon de la première cible).`
- code : `pipeline/31_verdict_loi.py:22-25 ; pipeline/27_figure_loi.py:39-41 ; pipeline/32_replication_loi.py:36-38 — la même formule en Python (min avec le plafond).`
- code : `/private/tmp/claude-501/s/239419387922/scratchpad/labo-v4/w45/calc.js — exécution Node des fonctions de la page sur les 4 exemples.`
- test : `tests/test_configs.py::test_objets_coherents — 60 objets d'apprentissage, 20 de test, disjoints ; la liste de la réplication est disjointe des 80 autres.`
- test : `tests/test_configs.py::test_plancher_de_bruit_arrondi_du_registre — le plancher de configs/croissance_chaos.json est 10^log10_plancher arrondi à 0,42″.`
- test : `tests/test_registre.py::test_empreinte[loi_precision_v2_scellee_2026-12-09.json] et [loi_precision_scellee_2026-12-09.json] — les sceaux du registre n'ont pas changé.`
- test : `Aucun test automatique ne rejoue les chiffres de la loi (tests/test_regression.py ne rejoue que Galois et plan B). Preuve de remplacement : rejeu de cette revue, v1 retrouvée exactement, v2 retrouvée à 10⁻⁵ près, verdict T1, réplication et tournoi retrouvés au chiffre près.`
- test : `Aucun test de l'accord entre la fonction JavaScript de la page et la formule Python du dépôt : non prouvé par test. Contrôle de cette revue : 864,7968 (JavaScript) contre 864,7967 (Python) pour l'exemple 1.`
- sceau : loi v1 : registry/loi_precision_scellee_2026-12-09.json (tag loi-precision-scellee, 14:51:31+01:00) ; loi v2 : registry/loi_precision_v2_scellee_2026-12-09.json (tag loi-precision-v2-scellee, 14:52:28+01:00, avant le résultat du test) ; préenregistrement : prereg_loi_precision_2026-12-09.json (tag prereg-loi-precision, 14:32:07+01:00) ; verdict T1 : tag verdict-T1 (14:56:57+01:00) ; réplication : tags prereg-replication-loi et verdict-replication. Tournoi : non scellé (exploratoire).
- rejouer : `node /private/tmp/claude-501/s/239419387922/scratchpad/labo-v4/w45/calc.js  (lit artifacts-pages/laboratoire/labo.json) ; ou, dans la page, taper 0,88 h et 1,66 j`
- résultat : `labo.json › loi.v2 ; sortie de calc.js`

**Hypothèses.**

- La durée tapée est l'arc réel de l'ajustement (de la première à la dernière mesure), comme dans l'apprentissage ; l'horizon est mesuré depuis la dernière mesure ajustée.
- Une erreur qui tient dans le demi-champ (rayon) du télescope suffit pour le retrouver : l'objet est supposé pointé au centre du champ prédit.

**Limites.**

- La loi donne une erreur MÉDIANE. Le « oui » pour un champ de 1° ou 3° veut dire que l'erreur médiane tient ; il ne garantit rien : sur les 1 839 cellules, l'erreur mesurée est inférieure à l'erreur annoncée dans 49 % des cas, au double dans 66 %, à 10 fois dans 88 %. Pour 90 % de chances, il faudrait multiplier par 12,7.
- Le calculateur accepte n'importe quelle valeur : au-delà de 32 j de durée, de 0,005 j de durée ou de 380 j d'horizon, la loi n'a pas été validée et la page n'avertit pas.
- La loi a été apprise pour la chaîne ajuste7 (6 paramètres, sans Yarkovsky) sur des géocroiseurs du MPC de 2025 ; elle ne vaut pas pour un autre algorithme ou d'autres objets (non prouvé).
- Les champs de 1° et 3° sont des exemples choisis par la page ; aucun télescope précis n'est nommé.

**Questions du jury.**

- **Pourquoi 2,7 « de facteur » sur un calcul qui affiche 865″ avec trois chiffres significatifs ?** Parce que l'affichage donne la valeur centrale ; l'incertitude de ×2,7 est dans le chapitre et dans les limites, mais pas à côté du résultat du calculateur : c'est un défaut de présentation.
- **Le calculateur sait-il que L < 0,005 j ou H > 380 j sont hors plage ?** Non. Il n'avertit pas. Le plafond à 648 000″ arrête les valeurs extrêmes ; en dessous, aucun contrôle.
- **Pourquoi la page propose-t-elle des valeurs par défaut (0,88 h et 1,66 j) ?** Elles viennent des chapitres 3 et 4 : durée de la fenêtre de la première nuit de 2025 UV et horizon de sa première cible (labo.json › fenetres[0]). Le bouton « Reprendre l'objet choisi » les rétablit.
- **Les deux exemples réels montrent-ils que la loi marche ?** Non : ils montrent deux cas, dont le premier est excellent (0,01 dex) et le suivant mauvais (0,68 dex). La médiane sur 1 839 cellules est 0,4386 dex ; deux cas ne prouvent rien.
- **Pourquoi un champ de 1° et de 3° ?** Ce sont des tailles de champ de télescopes de recherche usuels, choisies par la page ; aucune source n'est citée dans le dépôt. L'erreur doit tenir dans le demi-champ : critère simplifié sans prendre en compte la forme du champ ni l'incertitude d'orientation.

### Objet et durée utilisés pour pré-remplir le calculateur (menu d'objet, boutons 3 h et 24 h, « Reprendre l'objet choisi »)

*au-dessus de la zone des cartes du chapitre 5 (index.html:461-465, 760, 830)* · identifiant `ch5-calculateur-objet-et-fenetre`

**En une phrase.** Ces réglages choisissent un des cinq objets et une des deux fenêtres (3 h ou 24 h) pour remplir le calculateur avec une durée et un horizon réels.

**Ce qui est calculé.** La durée du calculateur devient la durée réelle de la fenêtre (arc_h ÷ 24) ; l'horizon devient celui de la première cible de cet objet (labo.json › fenetres[].cibles[0].jours). Rien n'est mesuré à nouveau : ce sont des valeurs lues dans le fichier.

**Formule.**

`L = arc_h / 24 ;  H = cibles[0].jours`

| Symbole | Sens |
|---|---|
| arc_h | durée de la fenêtre en heures (de la première à la dernière mesure d'une première nuit ou des premières 24 h) |
| cibles[0].jours | jours entre le début de l'objet et la première observation de vérité retenue |

**Pas à pas, avec nos valeurs.**

1. Valeurs lues (labo.json) et erreur annoncée par la loi v2 (calcul de cette revue avec les fonctions de la page) : 2025 UV, 3 h : L = 0,88 h, H = 1,66 j → 864,8″ ; 24 h : L = 17,15 h, H = 1,66 j → 8,0″.
2. 2025 UQ4 : 3 h : L = 1,06 h, H = 1,74 j → 695,4″ ; 24 h : L = 23,97 h → 5,1″. 2025 SE4 : 3 h : L = 2,06 h, H = 1,93 j → 288,0″ ; 24 h : 23,2 h → 6,3″.
3. 2025 SW : 3 h : L = 0,48 h, H = 1,51 j → 1 932,3″ ; 24 h : 23,27 h → 4,3″. 2025 RS5 : 3 h et 24 h : L = 0,15 h pour les deux (les 3 mesures de la première nuit ; pas de mesure dans les 24 premières heures au-delà), H = 1,94 j → 18 057,9″.
4. Lecture : passer de 3 h à 24 h d'observation divise l'erreur annoncée par 46 (SE4) à 449 (SW) selon l'objet (864,8 → 8,0 soit ÷ 108 ; 695,4 → 5,1 soit ÷ 136 ; 288,0 → 6,3 soit ÷ 46 ; 1 932,3 → 4,3 soit ÷ 449).

**Algorithme : Lecture de champs de labo.json.** Il lit la durée de la fenêtre et l'horizon de la première cible, remplit les deux champs et appelle la loi.

*Pourquoi lui :* Relier les chapitres : la durée de la première nuit (chapitre 3) donne une erreur annoncée par la loi (chapitre 5).

**Données.** source : Observations optiques brutes du MPC (format 80 colonnes) de 179 géocroiseurs de 2025, téléchargées le 09/12/2026 ; liste d'objets : data/raw/neo_recents.json (80 objets, JPL SBDB, apprentissage et test) et data/raw/neo_ete2025.json (680 objets, JPL SBDB, tirage de 100 pour la réplication). ; combien : 1 839 cellules (objet × durée observée × classe d'horizon) sur 179 objets : 903 cellules de 60 objets d'apprentissage, 335 de 20 objets de test, 601 de 99 objets de réplication (2025 RB n'a produit aucune cellule). Une cellule est la médiane des erreurs de prédiction de toutes les observations réelles postérieures dans une classe d'horizon. ; periode : Apprentissage et test : premières observations du 02/09 au 12/11/2025 (la loi est apprise sur des objets découverts de septembre à novembre). Réplication : premières observations SBDB du 01/06 au 31/08/2025, donc avant. Observations de vérité jusqu'à fin 2026. ; nettoyage : Lecture : satellite, radar, mobile et supprimées écartées (orbite.py:83). Cellules : au moins 3 mesures dans la durée, au moins une mesure nouvelle par rapport à la durée précédente, observations de vérité postérieures d'au moins 0,5 j à la dernière mesure ajustée, erreur strictement positive (26_loi_precision.py:66-95, 104-112). Exclusions : 40 combinaisons objet × durée sur les 20 objets de test, 428 sur les 99 de réplication (dont 36 par le défaut « NoneType », registry/additif_T1_2026-12-09.json).

**Preuve.**

- code : `/Users/hugob/Dev/artifacts-pages/laboratoire/index.html:760 — calcDefaut ; :830 — bouton « Reprendre l'objet choisi » ; :461-465 — sélecteur.`
- code : `pipeline/34_labo_donnees.py:116-153 — fenetre() : arc_h, cibles (horizons).`
- sceau : non scellé (exploratoire)
- rejouer : `make labo (réécrit results/labo.json) puis node /private/tmp/claude-501/s/239419387922/scratchpad/labo-v4/w45/defaults.js`
- résultat : `results/labo.json › objets[].fenetres[]`

**Hypothèses.**

- La première cible (premier horizon) représente le cas d'usage ; la page ne propose pas les autres cibles dans ce menu (S.ic est remis à 0).

**Limites.**

- Les erreurs annoncées sont des erreurs de la loi ; les erreurs vraies des cibles du chapitre 3 (nuages, centre, grand cercle) sont calculées autrement (grille sur la fibre) et ne se comparent pas directement.
- 2025 RS5 : le même arc de 0,15 h pour 3 h et pour 24 h (aucune mesure au-delà de la première série) donne 18 058″ (5°).

**Questions du jury.**

- **Pourquoi le même chiffre pour RS5 aux deux fenêtres ?** Parce que ses mesures forment une première série de 9 minutes puis plus rien avant plus d'un jour ; la fenêtre de 24 h contient les mêmes 3 mesures (labo.json : arc_h 0,15 pour les deux).
- **Les erreurs annoncées sont-elles celles que montre le chapitre 3 ?** Non. Le chapitre 3 donne l'erreur du centre du nuage à la première cible (54,1′ pour UV à 3 h, soit 3 246″, contre 865″ annoncés par la loi). Les chaînes sont différentes (centre du nuage contre meilleur point de la grille, utilisé pour la loi).
- **L'arc de 3 h est-il le même que la « durée observée » de la loi ?** Oui si l'on suit la règle de la loi (arc réel entre première et dernière mesure ajustée) : 0,88 h pour UV.

### Le tournoi des modèles de la loi

*pour aller plus loin, carte « Le tournoi des modèles de la loi » (index.html:793-801 pour les barres, 824 pour le cadre)* · identifiant `ch5-tournoi-des-7-modeles`

**En une phrase.** Sept façons de prédire l'erreur sont comparées sur des objets qu'elles n'ont jamais vus : aucune des six autres ne bat nettement la loi v2 figée, et toutes sont bien meilleures que le modèle qui ignore la durée observée.

**Ce qui est calculé.** Pour chaque modèle, on mesure l'écart absolu médian en dex entre l'erreur qu'il prédit et l'erreur réelle, sur les 1 839 cellules, avec une validation croisée à 10 plis où un objet entier est toujours du même côté. La page trace une barre par modèle, une moustache d'intervalle à 95 % par bootstrap, le facteur d'erreur équivalent ×k, et une étiquette qui compare le gain au modèle de référence (la loi v2 figée) : « meilleur », « moins bon » ou « indistinct ».

**Formule.**

`écart_m = médiane_i | ŷ_m(i) − y_i | avec y = log10(erreur mesurée) et ŷ_m prédit hors pli ;  gain_m = écart_v2 − écart_m ;  étiquette : gain_bas > 0 « meilleur », gain_haut < 0 « moins bon », sinon « indistinct »`

| Symbole | Sens |
|---|---|
| ŷ_m(i) | prédiction du modèle m pour la cellule i, par un modèle appris sans aucun objet de i |
| gain | positif quand le modèle m se trompe moins que la v2 ; son intervalle à 95 % est celui d'un bootstrap apparié sur les objets |
| ×k | 10^écart : facteur d'erreur équivalent |

**Pas à pas, avec nos valeurs.**

1. Les sept candidats (pipeline/41_tournoi_lois.py:55-78) : (1) modèle nul : médiane de log10 e par classe d'horizon, sans la durée ; (2) loi v2 figée : coefficients scellés, rien n'est appris ; (3) v2 réajustée : mêmes 4 paramètres réappris sur les 9 plis d'apprentissage ; (4) v2 + nombre de nuits : un terme ln·log10(nuits) dans la puissance (5 paramètres) ; (5) v2 + nuits + stations + mesures : 7 paramètres ; (6) régression linéaire complète sur (1, log L, log H, log nuits, log stations, log mesures, log L·log H), plafonnée à 648 000″ ; (7) gradient boosting à 5 variables.
2. Les variables : la = log10 arc ; lh = log10 horizon médian ; ln = log10(nombre de nuits, écart de plus de 0,4 j entre deux mesures) ; ls = log10(nombre de stations) ; lm = log10(nombre de mesures ajustées) (41:21-39).
3. Résultats, du meilleur au moins bon (tournoi_lois.json, retrouvés bit à bit par cette revue) :
4. v2 + nuits + stations + mesures : écart 0,4184 dex (×2,62), IC95 0,3871 à 0,4576, à un facteur 2 : 37,2 %, à un facteur 10 : 84,2 %, biais 0,026, gain contre la v2 −0,0078 à 0,0543 dex
5. gradient boosting (5 variables) : écart 0,4218 dex (×2,64), IC95 0,3898 à 0,4637, à un facteur 2 : 37,9 %, à un facteur 10 : 84,3 %, biais 0,000, gain contre la v2 −0,0156 à 0,0548 dex
6. v2 + nombre de nuits : écart 0,4251 dex (×2,66), IC95 0,3991 à 0,4733, à un facteur 2 : 37,8 %, à un facteur 10 : 82,9 %, biais 0,022, gain contre la v2 −0,0135 à 0,0371 dex
7. loi v2 figée (scellée) : écart 0,4386 dex (×2,75), IC95 0,4137 à 0,4765, à un facteur 2 : 35,8 %, à un facteur 10 : 81,8 %, biais −0,007, gain contre la v2 −0,0000 à 0,0000 dex
8. v2 réajustée : écart 0,4549 dex (×2,85), IC95 0,4197 à 0,4962, à un facteur 2 : 35,7 %, à un facteur 10 : 82,2 %, biais 0,036, gain contre la v2 −0,0267 à 0,0012 dex
9. régression linéaire complète : écart 0,4607 dex (×2,89), IC95 0,4287 à 0,4975, à un facteur 2 : 32,8 %, à un facteur 10 : 81,8 %, biais 0,057, gain contre la v2 −0,0539 à 0,0122 dex
10. modèle nul (médiane par horizon) : écart 1,1930 dex (×15,60), IC95 1,1045 à 1,2638, à un facteur 2 : 12,2 %, à un facteur 10 : 43,0 %, biais 0,013, gain contre la v2 −0,8120 à −0,6696 dex
11. Étiquettes de la page : v2 figée = « référence » ; les cinq autres modèles = « indistinct de v2 » (tous les intervalles de gain contiennent 0, le plus proche étant la v2 réajustée, de −0,0267 à +0,0012) ; le modèle nul = « moins bon que v2 » (gain −0,812 à −0,670).
12. Le meilleur candidat (v2 + nuits + stations + mesures, 0,4184) fait mieux que la v2 de 0,020 dex, soit un facteur 1,05 sur 2,75 : son intervalle de gain est de −0,008 à +0,054.
13. Gain du modèle nul : 15,6 / 2,75 = 5,7 fois plus d'erreur que la v2 (1,193 − 0,439 = 0,754 dex d'écart médian).

**Algorithme : Tournoi exploratoire de sept modèles en validation croisée par objet (10 plis), avec bootstrap apparié sur les objets (2 000 tirages).** Il apprend chaque modèle sur 9 plis d'objets, le fait prédire le pli laissé de côté, répète 10 fois et mesure l'écart médian en dex sur les 1 839 prédictions hors pli ; puis il rééchantillonne les objets pour donner un intervalle à 95 % et le gain contre la v2.

*Pourquoi lui :* Il répond à « un modèle plus riche ou plus moderne prédit-il mieux l'erreur d'un objet jamais vu ? ». Résultat : non, aucun gain prouvé (les cinq intervalles contiennent zéro) ; la loi à 4 paramètres de forme physique fait jeu égal avec 7 paramètres ou 300 arbres.

| Alternative | Résultat | Pourquoi écartée |
|---|---|---|
| Gradient boosting (5 variables) | 0,4218 dex, gain −0,016 à +0,055 | indistinct de la v2 ; s'effondre en extrapolation de durée (voir fiche dédiée) |
| v2 + nuits + stations + mesures | 0,4184 dex, gain −0,008 à +0,054 | 7 paramètres pour un gain non prouvé de 0,02 dex ; même constat dans le temps (0,414) et en extrapolation de durée (0,418 contre 0,379) |
| Modèle nul | 1,193 dex | ignore la durée observée |

**Données.** source : Observations optiques brutes du MPC (format 80 colonnes) de 179 géocroiseurs de 2025, téléchargées le 09/12/2026 ; liste d'objets : data/raw/neo_recents.json (80 objets, JPL SBDB, apprentissage et test) et data/raw/neo_ete2025.json (680 objets, JPL SBDB, tirage de 100 pour la réplication). ; combien : 1 839 cellules (objet × durée observée × classe d'horizon) sur 179 objets : 903 cellules de 60 objets d'apprentissage, 335 de 20 objets de test, 601 de 99 objets de réplication (2025 RB n'a produit aucune cellule). Une cellule est la médiane des erreurs de prédiction de toutes les observations réelles postérieures dans une classe d'horizon. ; periode : Apprentissage et test : premières observations du 02/09 au 12/11/2025 (la loi est apprise sur des objets découverts de septembre à novembre). Réplication : premières observations SBDB du 01/06 au 31/08/2025, donc avant. Observations de vérité jusqu'à fin 2026. ; nettoyage : Lecture : satellite, radar, mobile et supprimées écartées (orbite.py:83). Cellules : au moins 3 mesures dans la durée, au moins une mesure nouvelle par rapport à la durée précédente, observations de vérité postérieures d'au moins 0,5 j à la dernière mesure ajustée, erreur strictement positive (26_loi_precision.py:66-95, 104-112). Exclusions : 40 combinaisons objet × durée sur les 20 objets de test, 428 sur les 99 de réplication (dont 36 par le défaut « NoneType », registry/additif_T1_2026-12-09.json).

**Preuve.**

- code : `pipeline/41_tournoi_lois.py:21-39 — nuits() et lignes() : construction des cellules et des variables ; :42-52 — v2_forme et ajuste_v2 (perte soft_l1, f_scale 0,3) ; :55-78 — candidats ; :84-91 — plis et prédictions hors pli ; :95-101 — métriques ; :103-115 — bootstrap et gains ; :117 — écart par phase.`
- code : `configs/tournoi_lois.json — 10 plis, graine 2026, 2 000 tirages, GBM : max_iter 300, learning_rate 0,05, max_leaf_nodes 15, min_samples_leaf 20.`
- code : `/Users/hugob/Dev/artifacts-pages/laboratoire/index.html:793-801 — tournoiHTML ; :804-809 — tri des modèles, étiquettes, constat.`
- test : `tests/test_configs.py::test_objets_coherents — 60 objets d'apprentissage, 20 de test, disjoints ; la liste de la réplication est disjointe des 80 autres.`
- test : `tests/test_configs.py::test_plancher_de_bruit_arrondi_du_registre — le plancher de configs/croissance_chaos.json est 10^log10_plancher arrondi à 0,42″.`
- test : `tests/test_registre.py::test_empreinte[loi_precision_v2_scellee_2026-12-09.json] et [loi_precision_scellee_2026-12-09.json] — les sceaux du registre n'ont pas changé.`
- test : `Aucun test automatique ne rejoue les chiffres de la loi (tests/test_regression.py ne rejoue que Galois et plan B). Preuve de remplacement : rejeu de cette revue, v1 retrouvée exactement, v2 retrouvée à 10⁻⁵ près, verdict T1, réplication et tournoi retrouvés au chiffre près.`
- test : `Aucun test automatique du tournoi (pipeline/41 est exploratoire). Rejeu de cette revue de 41_tournoi_lois.py (37 s) : 1 839 cellules, 179 objets, resultats et ecart_median_par_phase identiques à results/tournoi_lois.json au bit près.`
- sceau : non scellé (exploratoire) : « Ce tournoi ne remplace pas un test » (41:6) ; commits 0db6ecc et c131f6c (refactor, résultats identiques)
- rejouer : `cd /Users/hugob/Dev/trajectoires && make loi   # long : 26 apprentissage, 26 test, 27 figure, 31 verdict ; make replication # 32 ; python pipeline/41_tournoi_lois.py # tournoi, 37 s sur 8 cœurs ; rejeu sans écrire dans le dépôt : /private/tmp/claude-501/s/239419387922/scratchpad/labo-v4/w45/{fit_v2,repl,resid,t41}.py avec .venv/bin/python`
- résultat : `results/tournoi_lois.json (copie identique dans artifacts-pages/laboratoire/tournoi_lois.json) ; docs/tournoi-lois.md`

**Hypothèses.**

- Une cellule est une unité statistique et un objet est la grappe : on tient un objet entier à l'écart (aucun objet à la fois à l'apprentissage et à l'évaluation).
- Les cinq variables d'observation (arc, horizon, nuits, stations, mesures) décrivent ce qui est connu AU MOMENT de la prédiction : elles ne contiennent pas d'information sur la vérité future.

**Limites.**

- Exploratoire, sans préenregistrement : choix des candidats, des hyperparamètres et du protocole faits en voyant les données.
- La v2 « réajustée » utilise une perte robuste soft_l1 (f_scale 0,3), alors que la v2 scellée a été ajustée par moindres carrés simples (rejeu de cette revue) : les deux ne sont pas strictement comparables.
- La v2 figée est évaluée sur toutes les cellules, y compris les 903 qui l'ont ajustée (0,4207 en apprentissage contre 0,4853 en réplication) ; les modèles réappris voient 90 % des objets, y compris des objets de la période de réplication : l'équité n'est pas parfaite, dans un sens qui défavorise plutôt la v2 sur la réplication.
- Six comparaisons à 95 % sans correction de multiplicité ; comme aucune n'est significative, la correction ne changerait pas la conclusion.
- Le bootstrap ne réapprend pas les modèles : il mesure l'incertitude de l'évaluation, pas celle de l'apprentissage.
- Les hyperparamètres du boosting ont été fixés sans réglage : on ne sait pas s'il pouvait faire mieux (non prouvé).

**Questions du jury.**

- **Pourquoi dire qu'aucun modèle ne bat la v2 alors que quatre ont un écart plus petit ?** Parce que les différences (0,005 à 0,020 dex) sont dans l'incertitude : chaque intervalle de gain à 95 % contient zéro (par exemple −0,0156 à +0,0548 pour le boosting). Des écarts plus petits ne sont pas des écarts prouvés.
- **Le tournoi est-il équitable pour la v2 figée ?** Non, de deux façons : (a) elle a été ajustée sur 903 des 1 839 cellules, donc son score contient du surajustement possible ; (b) elle n'est pas réapprise dans chaque pli, ce qui la prive de l'avantage d'être adaptée à l'époque. Malgré (b), les modèles réappris sur la réplication n'y font pas mieux qu'elle (0,4875 à 0,525 contre 0,4853).
- **Quelle est la puissance du tournoi ?** Non calculée. Avec 179 objets, l'intervalle de l'écart de la v2 est ±0,03 dex. Un gain de 0,02 dex n'est donc pas détectable : on ne peut pas dire que l'absence de gain est une absence d'effet.
- **Pourquoi la perte soft_l1 pour la v2 réajustée ?** Parce qu'elle est moins sensible aux cellules aberrantes. Pas de justification chiffrée écrite : non prouvé. Une v2 réajustée en moindres carrés simples ne donnerait pas exactement 0,4549.
- **Peut-on reproduire ces chiffres ?** Oui : le rejeu de cette revue donne exactement les mêmes nombres (graine 2026, 10 plis, 2 000 tirages), résultats identiques au bit près. Le rejeu complet prend 37 secondes sur 8 cœurs.

### Validation croisée groupée par objet (« validation croisée par objet à 10 plis », légende du tournoi)

*légende sous « Le tournoi des modèles de la loi » (index.html:824) ; définition « validation croisée » au toucher (glossaire)* · identifiant `ch5-validation-croisee-par-objet`

**En une phrase.** On cache dix fois un dixième des objets, on apprend sur les neuf autres dixièmes et on juge sur les objets cachés, sans jamais mettre le même objet des deux côtés.

**Ce qui est calculé.** On mélange la liste des 179 objets (graine 2026) et on les distribue en 10 plis par la place dans la liste modulo 10 : 9 plis de 18 objets et un de 17. Toutes les cellules d'un objet vont dans le même pli. Chaque modèle est appris sur 9 plis et prédit le dixième ; on rassemble les 1 839 prédictions hors pli et on mesure l'écart. Les mêmes plis servent à tous les modèles.

**Formule.**

`pli(objet) = rang de l'objet dans la permutation aléatoire (graine 2026) modulo 10 ;  prédiction(i) = modèle appris sur {j : pli(objet_j) ≠ pli(objet_i)}`

| Symbole | Sens |
|---|---|
| objet | un géocroiseur ; ses cellules (jusqu'à 35) partagent son orbite, ses stations, sa géométrie |
| pli | un des 10 groupes d'objets |

**Pas à pas, avec nos valeurs.**

1. Pourquoi par objet : les cellules d'un même objet (durées 0,125 à 32 j, 5 classes d'horizon) se ressemblent. Si une cellule est dans l'apprentissage et sa voisine dans le test, le modèle « reconnaît » l'objet : c'est une fuite.
2. Mesure de la fuite (docs/cross-contre-temps.md, results/cross_contre_temps.json) pour le gradient boosting : croisée naïve (plis tirés cellule par cellule) 0,355 dex ; croisée par objet 0,427 dex : la fuite faisait gagner 0,072 dex à tort.
3. Pour la loi v2 figée (rien n'est appris, donc rien à fuir) : 0,439 contre 0,439 : identique, ce qui montre que les deux jeux de plis évaluent des cellules de même difficulté.
4. Pour la v2 réajustée : 0,457 contre 0,458 : pas de fuite, parce que 4 paramètres ne peuvent pas mémoriser des objets.
5. Conséquence écrite : « la croisée naïve aurait désigné le gradient boosting à tort » (docs/cross-contre-temps.md) ; le tournoi a donc jugé en validation par objet.
6. Même graine, plis différents d'un script à l'autre : le tournoi (41) donne 0,4218 au boosting par objet, le banc 44 donne 0,4267 ; l'ordre de tirage du générateur aléatoire diffère (44 tire d'abord un ordre des cellules). Écart de 0,005 dex : l'effet du hasard des plis.
7. Limite de ce schéma : il ne tient pas compte du temps. Pour la loi, les schémas dans le temps et en extrapolation de durée sont dans le chapitre 8.

**Algorithme : Validation croisée par groupes à 10 plis (GroupKFold fait à la main, plis fixes par permutation).** Il évalue la capacité d'un modèle à généraliser à des objets neufs, en tenant des groupes entiers à l'écart.

*Pourquoi lui :* Le but est de prédire l'erreur d'un objet jamais vu, donc l'unité d'indépendance est l'objet. Mesuré : la validation naïve donne 0,355 dex au boosting contre 0,427 par objet.

| Alternative | Résultat | Pourquoi écartée |
|---|---|---|
| Validation croisée naïve par cellule | boosting 0,355 dex (fuite de 0,072 dex) | fuite |
| Machine à remonter le temps (origine glissante) | v2 figée 0,436, boosting 0,441 | pas retenue pour le tournoi initial, ajoutée ensuite (M27) comme règle pour les tournois futurs |
| Extrapolation en durée | v2 figée 0,379, boosting 0,968 | même remarque |

*Référence :* D. R. Roberts et al., « Cross-validation strategies for data with temporal, spatial, hierarchical, or phylogenetic structure », Ecography, 40(8), 2017, p. 913-929.

**Données.** source : Observations optiques brutes du MPC (format 80 colonnes) de 179 géocroiseurs de 2025, téléchargées le 09/12/2026 ; liste d'objets : data/raw/neo_recents.json (80 objets, JPL SBDB, apprentissage et test) et data/raw/neo_ete2025.json (680 objets, JPL SBDB, tirage de 100 pour la réplication). ; combien : 1 839 cellules (objet × durée observée × classe d'horizon) sur 179 objets : 903 cellules de 60 objets d'apprentissage, 335 de 20 objets de test, 601 de 99 objets de réplication (2025 RB n'a produit aucune cellule). Une cellule est la médiane des erreurs de prédiction de toutes les observations réelles postérieures dans une classe d'horizon. ; periode : Apprentissage et test : premières observations du 02/09 au 12/11/2025 (la loi est apprise sur des objets découverts de septembre à novembre). Réplication : premières observations SBDB du 01/06 au 31/08/2025, donc avant. Observations de vérité jusqu'à fin 2026. ; nettoyage : Lecture : satellite, radar, mobile et supprimées écartées (orbite.py:83). Cellules : au moins 3 mesures dans la durée, au moins une mesure nouvelle par rapport à la durée précédente, observations de vérité postérieures d'au moins 0,5 j à la dernière mesure ajustée, erreur strictement positive (26_loi_precision.py:66-95, 104-112). Exclusions : 40 combinaisons objet × durée sur les 20 objets de test, 428 sur les 99 de réplication (dont 36 par le défaut « NoneType », registry/additif_T1_2026-12-09.json).

**Preuve.**

- code : `pipeline/41_tournoi_lois.py:84-91 — pli_obj = {objet: i % plis} sur rng.permutation(objets) ; pli par cellule ; boucle d'apprentissage et de prédiction.`
- code : `pipeline/44_cross_contre_temps.py:47-66 — le même test sous cinq schémas (naïf par cellule, par objet, dans le temps, à rebours, extrapolation de durée).`
- test : `Aucun test automatique des plis. Contrôle de cette revue : 179 objets → plis de 18 objets (9 plis) et 17 objets (1 pli) ; aucune cellule d'un objet dans deux plis (par construction de pli_obj).`
- sceau : non scellé (exploratoire)
- rejouer : `cd /Users/hugob/Dev/trajectoires && make loi   # long : 26 apprentissage, 26 test, 27 figure, 31 verdict ; make replication # 32 ; python pipeline/41_tournoi_lois.py # tournoi, 37 s sur 8 cœurs ; rejeu sans écrire dans le dépôt : /private/tmp/claude-501/s/239419387922/scratchpad/labo-v4/w45/{fit_v2,repl,resid,t41}.py avec .venv/bin/python`
- résultat : `results/tournoi_lois.json ; results/cross_contre_temps.json`

**Hypothèses.**

- Les objets sont des unités indépendantes : faux pour deux objets d'une même famille ou d'un même relevé du ciel, non contrôlé.
- Le tirage au sort des plis (une seule graine) est représentatif : non prouvé ; 0,4218 contre 0,4267 sur deux tirages pour le boosting.

**Limites.**

- Une seule répétition des plis : pas de validation croisée répétée.
- Un objet peut quand même ressembler à un autre (même période, mêmes stations) : la fuite par époque n'est pas retirée.
- Aucun réglage d'hyperparamètre n'est fait en validation imbriquée.

**Questions du jury.**

- **Pourquoi 10 plis ?** Convention. Aucune étude de sensibilité à ce nombre dans le dépôt : non prouvé.
- **Un objet est-il parfois dans deux plis ?** Non : le pli est une propriété de l'objet (dictionnaire pli_obj), toutes ses cellules sont dans le même pli.
- **La fuite par objet est-elle la seule qui existe ?** Non. La fuite par époque (même saison, même réseau de stations) subsiste et la validation dans le temps (chapitre 8) la mesure : v2 figée 0,436 dans le temps contre 0,439 par objet, boosting 0,441 contre 0,427 : pas de fuite supplémentaire visible.
- **Reste-t-il de la fuite dans la croisée par objet pour le boosting ?** Pas de fuite visible par objet : le boosting passe de 0,355 (naïve) à 0,427 (par objet), puis 0,441 (dans le temps). La perte de 0,086 dex entre naïve et temps est attribuée à la fuite par objet, qui disparaît dès qu'on tient l'objet à l'écart (docs/cross-contre-temps.md) ; le petit écart restant (0,014) est dans le bruit de tirage des plis.

### Bootstrap et intervalle à 95 % (moustaches du tournoi, « gain contre v2 »)

*moustaches des barres et textes « gain contre v2 : … à … dex (IC95) » dans le tournoi (index.html:799) ; définitions « bootstrap » et « IC95 » au toucher* · identifiant `ch5-bootstrap-ic95`

**En une phrase.** Pour savoir à quel point un score aurait varié avec d'autres objets, on rejoue le calcul 2 000 fois sur des tirages au hasard des mêmes objets et on garde la fourchette qui contient 95 % des résultats.

**Ce qui est calculé.** À chaque tirage on choisit 179 objets avec remise parmi les 179 objets (un objet peut sortir plusieurs fois, d'autres jamais), on garde toutes leurs cellules et on recalcule l'écart médian de chaque modèle sur leurs prédictions hors pli. Les 2 000 valeurs donnent la moustache (2,5e et 97,5e centiles). Pour le « gain contre v2 », on prend, tirage par tirage, l'écart de la v2 moins l'écart du modèle (même tirage d'objets pour les deux : bootstrap apparié) puis les mêmes centiles.

**Formule.**

`IC95(écart_m) = [centile 2,5 ; centile 97,5] des 2 000 valeurs écart_m* ;  gain_m* = écart_v2* − écart_m* ;  IC95(gain_m) = [centile 2,5 ; centile 97,5] des gain_m*`

| Symbole | Sens |
|---|---|
| * | calculé sur un tirage bootstrap : 179 objets tirés avec remise |
| écart_m | écart absolu médian du modèle m sur les cellules tirées |

**Pas à pas, avec nos valeurs.**

1. Loi v2 figée : écart observé 0,4386 dex ; IC95 bootstrap 0,4137 à 0,4765 dex, soit un facteur 2,59 à 3,00 (± 0,03 dex).
2. Gradient boosting : 0,4218 dex, IC95 0,3898 à 0,4637 ; gain contre v2 −0,0156 à +0,0548 dex : l'intervalle contient 0, donc « indistinct de v2 ».
3. Modèle nul : gain −0,812 à −0,670 dex : tout l'intervalle est négatif (le nul est pire), donc « moins bon que v2 ».
4. Les intervalles sont asymétriques autour du score : v2 0,4386 avec IC 0,4137 à 0,4765 (−0,025, +0,038). Le bootstrap par centiles n'impose pas de symétrie.
5. Reproductibilité : la graine 2026 sert d'abord à permuter les objets pour les plis, puis aux 2 000 tirages (41:85, 103-108). Le rejeu de cette revue redonne les mêmes bornes, au bit près.
6. Lecture correcte de « 95 % » : si l'on tirait un autre échantillon de 179 objets du même univers, le score tomberait dans cette fourchette dans ~95 % des cas ; ce n'est pas la probabilité que la vraie valeur y soit (la définition du glossaire de la page, « contient la vraie valeur 95 fois sur 100 », est une version simplifiée).

**Algorithme : Bootstrap non paramétrique par grappes (objets), intervalle par centiles, différence appariée.** Il simule la variabilité de l'échantillon d'objets en rééchantillonnant les objets eux-mêmes, car les cellules d'un objet ne sont pas indépendantes.

*Pourquoi lui :* L'écart médian n'a pas de formule d'erreur type simple ; le bootstrap par objet respecte la dépendance entre cellules d'un objet. Aucune hypothèse de loi normale.

| Alternative | Résultat | Pourquoi écartée |
|---|---|---|
| Intervalle de confiance sur les cellules (bootstrap par cellule) | non calculé ; serait trop étroit | ignore la dépendance entre cellules d'un objet |
| Test de Wilcoxon apparié | non fait pour le tournoi des lois (utilisé au chapitre 7) | pas de grappes |

*Référence :* B. Efron, « Bootstrap methods: another look at the jackknife », The Annals of Statistics, 7(1), 1979, p. 1-26.

**Données.** source : Observations optiques brutes du MPC (format 80 colonnes) de 179 géocroiseurs de 2025, téléchargées le 09/12/2026 ; liste d'objets : data/raw/neo_recents.json (80 objets, JPL SBDB, apprentissage et test) et data/raw/neo_ete2025.json (680 objets, JPL SBDB, tirage de 100 pour la réplication). ; combien : 1 839 cellules (objet × durée observée × classe d'horizon) sur 179 objets : 903 cellules de 60 objets d'apprentissage, 335 de 20 objets de test, 601 de 99 objets de réplication (2025 RB n'a produit aucune cellule). Une cellule est la médiane des erreurs de prédiction de toutes les observations réelles postérieures dans une classe d'horizon. ; periode : Apprentissage et test : premières observations du 02/09 au 12/11/2025 (la loi est apprise sur des objets découverts de septembre à novembre). Réplication : premières observations SBDB du 01/06 au 31/08/2025, donc avant. Observations de vérité jusqu'à fin 2026. ; nettoyage : Lecture : satellite, radar, mobile et supprimées écartées (orbite.py:83). Cellules : au moins 3 mesures dans la durée, au moins une mesure nouvelle par rapport à la durée précédente, observations de vérité postérieures d'au moins 0,5 j à la dernière mesure ajustée, erreur strictement positive (26_loi_precision.py:66-95, 104-112). Exclusions : 40 combinaisons objet × durée sur les 20 objets de test, 428 sur les 99 de réplication (dont 36 par le défaut « NoneType », registry/additif_T1_2026-12-09.json).

**Preuve.**

- code : `pipeline/41_tournoi_lois.py:103-108 — boucle de 2 000 tirages d'objets ; :109-115 — centiles 2,5 et 97,5 des écarts et des gains (−diff).`
- code : `configs/tournoi_lois.json — bootstrap = 2000, graine = 2026.`
- code : `/Users/hugob/Dev/artifacts-pages/laboratoire/index.html:797-799 — étiquettes selon le signe des bornes du gain.`
- test : `tests/test_candidats.py::test_holm_et_bootstrap_objets — teste K.ic_bootstrap_objets (bootstrap par objet de candidats.py, utilisé par le tournoi des orbites) et la correction de Holm ; pas de test dédié au bootstrap de pipeline/41, qui est écrit à part.`
- sceau : non scellé (exploratoire)
- rejouer : `cd /Users/hugob/Dev/trajectoires && make loi   # long : 26 apprentissage, 26 test, 27 figure, 31 verdict ; make replication # 32 ; python pipeline/41_tournoi_lois.py # tournoi, 37 s sur 8 cœurs ; rejeu sans écrire dans le dépôt : /private/tmp/claude-501/s/239419387922/scratchpad/labo-v4/w45/{fit_v2,repl,resid,t41}.py avec .venv/bin/python`
- résultat : `results/tournoi_lois.json › resultats[*].{ic95_ecart, gain_contre_v2_ic95}`

**Hypothèses.**

- Les 179 objets sont un échantillon de l'univers des géocroiseurs suivis : biais de survie, donc l'intervalle ne vaut que pour cet univers.
- Les objets sont indépendants entre eux.

**Limites.**

- Le bootstrap ne réapprend pas les modèles : il ne reflète pas l'incertitude d'apprentissage.
- Pas de correction de comparaisons multiples (6 gains).
- 2 000 tirages donnent des bornes à ± quelques millièmes de dex ; non mesuré.
- Le glossaire de la page simplifie la signification du 95 %.

**Questions du jury.**

- **Pourquoi rééchantillonner les objets et pas les cellules ?** Les cellules d'un objet partagent son orbite : les traiter comme indépendantes donnerait un intervalle trop étroit. Un objet est l'unité.
- **Que veut dire un gain dont l'intervalle contient 0 ?** Qu'on ne peut pas distinguer le modèle de la v2 avec cet échantillon : ni meilleur ni moins bon prouvé. Ce n'est pas la preuve qu'ils sont équivalents.
- **Les intervalles sont-ils calibrés ?** Non vérifié : aucune simulation de la couverture du bootstrap dans le dépôt.
- **Que dit la largeur de 0,0628 dex pour la v2 (0,4137 à 0,4765) ?** Qu'avec 179 objets le score de la v2 est connu à ±0,03 dex près environ, soit ±7 % en facteur. Largeur / 3,92 donne une erreur type d'environ 0,016 dex si la distribution était normale ; non vérifié.

### Pourquoi on parle en dex et en « facteur 2 »

*définitions « dex » et « facteur » au toucher ; encadré « Facteur 2,7 plutôt que 0,43 dex » au chapitre 1 (index.html:1326) ; légende du tournoi (index.html:824)* · identifiant `ch5-pourquoi-dex-et-facteur-2`

**En une phrase.** Une erreur d'astéroïde peut valoir 0,03″ ou 600 000″ : on la compte donc en multiples (×2, ×10), pas en différences, et un dex est un pas de ×10.

**Ce qui est calculé.** Le dex est le logarithme décimal d'un rapport : 1 dex = un facteur 10, 0,301 dex = un facteur 2, 0,4386 dex = un facteur 2,745. Les erreurs mesurées s'étalent sur 7,4 ordres de grandeur (de 0,0255″ à 620 719″) : sur une échelle en secondes d'arc, une seule cellule de 100 000″ écraserait toutes les autres. « À un facteur 2 près » veut dire que la vraie erreur est entre la moitié et le double de la valeur annoncée, c'est-à-dire à moins de 0,301 dex.

**Formule.**

`dex = log10(e_mesurée / e_annoncée) ;  facteur = 10^|dex| ;  à un facteur 2 près ⇔ |dex| ≤ log10 2 = 0,30103`

| Symbole | Sens |
|---|---|
| dex | écart en logarithme décimal |
| facteur | rapport entre la plus grande et la plus petite des deux valeurs |

**Pas à pas, avec nos valeurs.**

1. Conversions : 0,30103 dex = ×2 ; 0,4386 dex = ×2,745 ; 0,4184 dex = ×2,62 ; 1 dex = ×10 ; 1,193 dex = ×15,60.
2. Étendue des erreurs mesurées : 0,0255″ (2025 UO43) à 620 718,6″ (2025 QS13) : log10(620 718,6 / 0,0255) = 7,39 ordres de grandeur.
3. Quantiles des résidus de la loi v2 : 5e centile −1,12 dex (×0,08) ; 25e −0,40 ; médiane 0,007 ; 75e +0,50 (×3,17) ; 90e +1,10 (×12,7) ; 95e +1,59 (×39,2). La distribution est asymétrique : le risque de sous-estimer est plus grand que celui de surestimer (en facteur).
4. Pourquoi le seuil « facteur 2 » et « 70 % » : ce sont des choix préenregistrés (registry/prereg_loi_precision_2026-12-09.json, critères C1 et C2). Aucun calcul de puissance ou de besoin utilisateur n'est écrit : ces valeurs sont arbitraires ; elles ont l'avantage d'avoir été fixées avant de voir le test.
5. Deux sens de « à un facteur 2 » : (i) tuile et tournoi : part des POINTS (cellules individuelles) à ±0,301 dex = 35,8 % ; (ii) critère C1 : part des CELLULES AGRÉGÉES (durée × classe, ≥ 5 objets) dont la médiane signée du résidu est à ±0,301 dex = 75,9 % (test) puis 65,4 % (réplication). Les deux ne se comparent pas.
6. La page évite le dex pour le débutant : « Facteur 2,7 plutôt que 0,43 dex. Un dex multiplie par 10. Les écarts en dex sont d'abord donnés en facteur, le dex reste en petit » (index.html:1326).

**Algorithme : Mesure d'erreur relative sur échelle logarithmique.** Il compare les erreurs en rapport plutôt qu'en différence.

*Pourquoi lui :* Les erreurs relatives comptent : se tromper de 10″ quand l'erreur est de 1″ est grave, de 10″ quand elle est de 1 000″ ne l'est pas. Le logarithme rend ces deux situations symétriques (×10 et ÷10) et la médiane des écarts résiste aux cellules aberrantes.

| Alternative | Résultat | Pourquoi écartée |
|---|---|---|
| Erreur absolue en secondes d'arc | non calculée | dominée par les grandes erreurs |
| Erreur relative en pourcentage | non calculée | asymétrique (−100 % à +∞) |

**Données.** source : Observations optiques brutes du MPC (format 80 colonnes) de 179 géocroiseurs de 2025, téléchargées le 09/12/2026 ; liste d'objets : data/raw/neo_recents.json (80 objets, JPL SBDB, apprentissage et test) et data/raw/neo_ete2025.json (680 objets, JPL SBDB, tirage de 100 pour la réplication). ; combien : 1 839 cellules (objet × durée observée × classe d'horizon) sur 179 objets : 903 cellules de 60 objets d'apprentissage, 335 de 20 objets de test, 601 de 99 objets de réplication (2025 RB n'a produit aucune cellule). Une cellule est la médiane des erreurs de prédiction de toutes les observations réelles postérieures dans une classe d'horizon. ; periode : Apprentissage et test : premières observations du 02/09 au 12/11/2025 (la loi est apprise sur des objets découverts de septembre à novembre). Réplication : premières observations SBDB du 01/06 au 31/08/2025, donc avant. Observations de vérité jusqu'à fin 2026. ; nettoyage : Lecture : satellite, radar, mobile et supprimées écartées (orbite.py:83). Cellules : au moins 3 mesures dans la durée, au moins une mesure nouvelle par rapport à la durée précédente, observations de vérité postérieures d'au moins 0,5 j à la dernière mesure ajustée, erreur strictement positive (26_loi_precision.py:66-95, 104-112). Exclusions : 40 combinaisons objet × durée sur les 20 objets de test, 428 sur les 99 de réplication (dont 36 par le défaut « NoneType », registry/additif_T1_2026-12-09.json).

**Preuve.**

- code : `pipeline/31_verdict_loi.py:14 — TOL = log10(facteur_tolerance) avec facteur_tolerance = 2 (configs/loi_precision.json).`
- code : `pipeline/41_tournoi_lois.py:99-100 — facteur_2 et facteur_10.`
- code : `/Users/hugob/Dev/artifacts-pages/laboratoire/index.html:1134 — définition de « dex » ; :1326 — encadré ; :815-816 — conversions.`
- test : `tests/test_configs.py::test_objets_coherents — 60 objets d'apprentissage, 20 de test, disjoints ; la liste de la réplication est disjointe des 80 autres.`
- test : `tests/test_configs.py::test_plancher_de_bruit_arrondi_du_registre — le plancher de configs/croissance_chaos.json est 10^log10_plancher arrondi à 0,42″.`
- test : `tests/test_registre.py::test_empreinte[loi_precision_v2_scellee_2026-12-09.json] et [loi_precision_scellee_2026-12-09.json] — les sceaux du registre n'ont pas changé.`
- test : `Aucun test automatique ne rejoue les chiffres de la loi (tests/test_regression.py ne rejoue que Galois et plan B). Preuve de remplacement : rejeu de cette revue, v1 retrouvée exactement, v2 retrouvée à 10⁻⁵ près, verdict T1, réplication et tournoi retrouvés au chiffre près.`
- sceau : loi v1 : registry/loi_precision_scellee_2026-12-09.json (tag loi-precision-scellee, 14:51:31+01:00) ; loi v2 : registry/loi_precision_v2_scellee_2026-12-09.json (tag loi-precision-v2-scellee, 14:52:28+01:00, avant le résultat du test) ; préenregistrement : prereg_loi_precision_2026-12-09.json (tag prereg-loi-precision, 14:32:07+01:00) ; verdict T1 : tag verdict-T1 (14:56:57+01:00) ; réplication : tags prereg-replication-loi et verdict-replication. Tournoi : non scellé (exploratoire).
- rejouer : `cd /Users/hugob/Dev/trajectoires && make loi   # long : 26 apprentissage, 26 test, 27 figure, 31 verdict ; make replication # 32 ; python pipeline/41_tournoi_lois.py # tournoi, 37 s sur 8 cœurs ; rejeu sans écrire dans le dépôt : /private/tmp/claude-501/s/239419387922/scratchpad/labo-v4/w45/{fit_v2,repl,resid,t41}.py avec .venv/bin/python`
- résultat : `results/tournoi_lois.json ; registry/verdict_loi_precision_2026-12-09.json`

**Hypothèses.**

- L'erreur relative est ce qui compte pour l'utilisateur (planifier un champ de télescope : 10″ ou 1 000″ ne changent pas le même choix).

**Limites.**

- Le seuil de ×2 est arbitraire.
- La médiane d'écarts absolus ignore le signe : un modèle qui sous-estime toujours a le même score qu'un modèle qui sur-estime ; le biais est donné à part (+0,113 dex en réplication).
- Le glossaire dit « 0,3 dex = un facteur 2 environ » : exact (0,301).

**Questions du jury.**

- **Pourquoi pas un facteur 1,5 ?** Aucune raison chiffrée dans le dépôt. Avec ×1,5 (0,176 dex), la part de points tenus serait de 22,4 % ; avec ×3, 53,3 % ; avec ×5, 69,4 % (calcul de cette revue sur les 1 839 cellules). Le seuil de ×2 est un choix, pas une conséquence des données.
- **Un écart de 0,43 dex est-il petit ?** C'est un facteur 2,7 : la vraie erreur pourrait valoir 865″ comme 2 300″ ou 320″. Petit ou grand dépend du but ; pour choisir un champ de télescope, c'est utile à ±3.
- **Le dex est-il symétrique ?** En log, oui. En facteur, un dex positif de 0,5 (×3,2) et négatif de −0,5 (÷3,2) sont symétriques. Mais le 95e centile à +1,59 et le 5e à −1,12 montrent une asymétrie de la distribution.
- **Pourquoi fait-on la médiane et non la moyenne ?** La médiane n'est pas tirée par quelques cellules à 100 000″ ; elle est la valeur « typique » ; la moyenne des |dex| serait plus grande (queues épaisses).

### Écart médian par phase

*pour aller plus loin, tableau « Écart médian par phase » (index.html:825)* · identifiant `ch5-ecart-par-phase`

**En une phrase.** Le tableau montre, pour chaque modèle, son écart médian en dex séparément sur les objets d'apprentissage, de test et de réplication : la v2 se dégrade de l'apprentissage à la réplication, comme tous les modèles.

**Ce qui est calculé.** Parmi les prédictions hors pli du tournoi (même validation croisée par objet), on sépare les cellules selon leur phase d'origine et on calcule l'écart absolu médian de chaque modèle dans chaque phase. La page met en gras le plus petit nombre de chaque colonne. Il n'y a pas d'intervalle de confiance par phase.

**Formule.**

`écart(m, phase) = médiane_{i ∈ phase} | ŷ_m(i) − y_i |`

| Symbole | Sens |
|---|---|
| phase | apprentissage (903 cellules, 60 objets), test (335 cellules, 20 objets), réplication (601 cellules, 99 objets) |

**Pas à pas, avec nos valeurs.**

1. Valeurs du tableau (tournoi_lois.json › ecart_median_par_phase), en dex :
2. modèle nul (médiane par horizon) : apprentissage 1,0922 ; test 1,2480 ; réplication 1,3206
3. loi v2 figée (scellée) : apprentissage 0,4207 ; test 0,4605 ; réplication 0,4853
4. v2 réajustée : apprentissage 0,4281 ; test 0,4685 ; réplication 0,5009
5. v2 + nombre de nuits : apprentissage 0,4032 ; test 0,4094 ; réplication 0,4979
6. v2 + nuits + stations + mesures : apprentissage 0,3860 ; test 0,4142 ; réplication 0,4875
7. régression linéaire complète : apprentissage 0,4432 ; test 0,4285 ; réplication 0,5250
8. gradient boosting (5 variables) : apprentissage 0,3964 ; test 0,3682 ; réplication 0,5033
9. Meilleur (gras) par colonne : apprentissage « v2 + nuits + stations + mesures » 0,3860 ; test « gradient boosting » 0,3682 ; réplication « loi v2 figée » 0,4853. La page met donc en gras trois modèles différents.
10. Dégradation de la v2 figée : 0,4207 → 0,4605 → 0,4853 (+0,065 dex, soit un facteur 1,16). Modèle nul : 1,0922 → 1,2480 → 1,3206 (+0,23 dex). La réplication (objets découverts avant ceux de l'apprentissage) est la colonne la plus dure pour tous les modèles : 0,4853 à 0,5250 dex, sauf le nul (1,32).
11. Facteur d'erreur de la v2 figée : ×2,63 (apprentissage), ×2,89 (test), ×3,06 (réplication).
12. Biais de la v2 figée par phase (observé moins prédit, cellules, calcul de cette revue) : −0,029 dex (apprentissage), −0,020 (test), +0,113 (réplication) ; seule la réplication sous-estime nettement.

**Algorithme : Écart absolu médian par sous-groupe de cellules.** Il regroupe les erreurs de prédiction par phase pour voir si le classement des modèles change quand on s'éloigne de l'apprentissage.

*Pourquoi lui :* Le tournoi global pourrait cacher un modèle qui gagne sur l'apprentissage et perd sur le neuf.

| Alternative | Résultat | Pourquoi écartée |
|---|---|---|
| Intervalle bootstrap par phase | non calculé | non fait (exploratoire) : sans intervalle on ne peut pas dire si le gain du boosting en test (0,09 dex sur 335 cellules) est réel |

**Données.** source : Observations optiques brutes du MPC (format 80 colonnes) de 179 géocroiseurs de 2025, téléchargées le 09/12/2026 ; liste d'objets : data/raw/neo_recents.json (80 objets, JPL SBDB, apprentissage et test) et data/raw/neo_ete2025.json (680 objets, JPL SBDB, tirage de 100 pour la réplication). ; combien : 1 839 cellules (objet × durée observée × classe d'horizon) sur 179 objets : 903 cellules de 60 objets d'apprentissage, 335 de 20 objets de test, 601 de 99 objets de réplication (2025 RB n'a produit aucune cellule). Une cellule est la médiane des erreurs de prédiction de toutes les observations réelles postérieures dans une classe d'horizon. ; periode : Apprentissage et test : premières observations du 02/09 au 12/11/2025 (la loi est apprise sur des objets découverts de septembre à novembre). Réplication : premières observations SBDB du 01/06 au 31/08/2025, donc avant. Observations de vérité jusqu'à fin 2026. ; nettoyage : Lecture : satellite, radar, mobile et supprimées écartées (orbite.py:83). Cellules : au moins 3 mesures dans la durée, au moins une mesure nouvelle par rapport à la durée précédente, observations de vérité postérieures d'au moins 0,5 j à la dernière mesure ajustée, erreur strictement positive (26_loi_precision.py:66-95, 104-112). Exclusions : 40 combinaisons objet × durée sur les 20 objets de test, 428 sur les 99 de réplication (dont 36 par le défaut « NoneType », registry/additif_T1_2026-12-09.json).

**Preuve.**

- code : `pipeline/41_tournoi_lois.py:117-118 — phase = {ph: {modèle: médiane|pred − y| sur les cellules de la phase}}.`
- code : `/Users/hugob/Dev/artifacts-pages/laboratoire/index.html:810-811,825 — lecture et mise en gras du minimum de chaque colonne.`
- test : `tests/test_configs.py::test_objets_coherents — 60 objets d'apprentissage, 20 de test, disjoints ; la liste de la réplication est disjointe des 80 autres.`
- test : `tests/test_configs.py::test_plancher_de_bruit_arrondi_du_registre — le plancher de configs/croissance_chaos.json est 10^log10_plancher arrondi à 0,42″.`
- test : `tests/test_registre.py::test_empreinte[loi_precision_v2_scellee_2026-12-09.json] et [loi_precision_scellee_2026-12-09.json] — les sceaux du registre n'ont pas changé.`
- test : `Aucun test automatique ne rejoue les chiffres de la loi (tests/test_regression.py ne rejoue que Galois et plan B). Preuve de remplacement : rejeu de cette revue, v1 retrouvée exactement, v2 retrouvée à 10⁻⁵ près, verdict T1, réplication et tournoi retrouvés au chiffre près.`
- sceau : non scellé (exploratoire)
- rejouer : `cd /Users/hugob/Dev/trajectoires && make loi   # long : 26 apprentissage, 26 test, 27 figure, 31 verdict ; make replication # 32 ; python pipeline/41_tournoi_lois.py # tournoi, 37 s sur 8 cœurs ; rejeu sans écrire dans le dépôt : /private/tmp/claude-501/s/239419387922/scratchpad/labo-v4/w45/{fit_v2,repl,resid,t41}.py avec .venv/bin/python`
- résultat : `results/tournoi_lois.json › ecart_median_par_phase`

**Hypothèses.**

- Les trois phases sont comparables en difficulté : faux (périodes, objets suivis différemment, 75 objets sur 100 de la réplication suivis moins de 31 jours).

**Limites.**

- La v2 figée est évaluée telle quelle ; sur l'apprentissage elle est en échantillon (60 objets ajustant 4 paramètres) : la colonne apprentissage est trop favorable.
- Les modèles réappris voient en entraînement des objets de la phase qu'on évalue (en croisée par objet sur les 179) : sur la réplication ils profitent d'objets de la même période.
- Pas d'intervalle par phase : 335 cellules de test (20 objets), 601 de réplication (99 objets).
- Trois meilleurs modèles différents : le classement n'est pas stable (bruit ou effet réel ? non tranché).

**Questions du jury.**

- **Le boosting est-il meilleur sur le test ?** Son écart est de 0,3682 contre 0,4605 pour la v2 figée sur 335 cellules de 20 objets, soit 0,09 dex d'avance. Sans intervalle par phase, on ne sait pas si c'est du bruit ; sur la réplication il fait 0,5033 contre 0,4853 : l'avance s'inverse.
- **Pourquoi la v2 est-elle meilleure sur l'apprentissage que sur la réplication ?** Deux causes possibles : (1) elle y est ajustée (en échantillon) ; (2) les objets de réplication sont d'une autre période (juin à août) : le biais passe de −0,03 à +0,11 dex. La part de chacune n'est pas isolée. Calcul indicatif de cette revue : le schéma « à rebours » de docs/cross-contre-temps.md donne +0,025 dex pour la v2 figée (0,439 → 0,464), soit environ 40 % des +0,065 dex entre apprentissage et réplication.
- **Les chiffres du tableau sont-ils des validations croisées pour la v2 figée ?** Non : la v2 figée n'est pas réapprise ; ses scores par phase sont ceux de la loi telle quelle.
- **Pourquoi le modèle nul se dégrade-t-il de 1,09 à 1,32 ?** Le nul apprend la médiane par classe d'horizon ; le mélange d'horizons diffère d'une phase à l'autre (docs/cross-contre-temps.md : « le modèle nul n'est pas une bonne référence »).

### Réplication de la loi v2 : verdict « réfutée de peu » (colonne « Réplication » du tableau par phase, et le chapitre 5 en général)

*colonne « Réplication » du tableau « Écart médian par phase » ; le verdict lui-même n'est pas affiché dans le chapitre 5 (il l'est dans docs/ et registry/)* · identifiant `ch5-replication-refutee-de-peu`

**En une phrase.** On a refait le test de la loi v2 sur 99 géocroiseurs découverts avant ceux de l'apprentissage : 65,4 % des cas tiennent à un facteur 2 près, il fallait 70 % ; la loi est donc réfutée selon la règle, de deux cellules seulement.

**Ce qui est calculé.** On a tiré 100 objets au hasard (graine 20261210) parmi les 680 géocroiseurs dont la première observation date de juin à août 2025 (JPL SBDB) ; on a appliqué, sans la modifier, la chaîne de pipeline/26 et la loi v2 scellée ; puis le critère C1 (part des cellules à ±log10 2, avec au moins 5 objets par cellule, au moins 70 %) et le critère C2 (écart plus petit que celui du modèle nul).

**Formule.**

`C1 : part = (cellules éligibles avec |médiane signée du résidu| ≤ log10 2) / (cellules éligibles) ≥ 0,70 ;  C2 : médiane|r_loi| < médiane|r_nul|`

| Symbole | Sens |
|---|---|
| cellule éligible | une durée nominale × une classe d'horizon avec au moins 5 objets |
| r | résidu signé en dex : log10(erreur mesurée) − log10(erreur annoncée) |

**Pas à pas, avec nos valeurs.**

1. Chronologie (tags git) : prereg-replication-loi 15:04:19 ; premier lancement planté par un défaut d'import (PicklingError) avant tout calcul (prereg_replication_loi_correctif_2026-12-09.json) ; reprise après interruption de la session (additif_replication_reprise : 41 objets déjà téléchargés, empreintes sha256 scellées, mesures refaites de zéro, mêmes graines) ; verdict-replication 16:33:00 (+01:00). Empreintes recalculées : résultats 279a5e1a… = registre.
2. Résultat recalculé par cette revue (32_replication_loi.py rejoué sur results/loi_precision_replication.json) : 99 objets, 601 points, 26 cellules éligibles, 17 tenues : 17/26 = 65,4 %. Seuil : 70 % de 26 = 18,2, donc 19 cellules étaient nécessaires : il en manque 2.
3. C2 : écart médian de la loi 0,485 dex contre 1,297 pour le nul (2,67 fois plus petit) : tenu. Biais médian +0,113 dex : l'erreur réelle est 10^0,113 = ×1,30 plus grande que l'annonce (la loi sous-estime d'environ 30 %). Au niveau des points : 33,3 % à un facteur 2, 76,0 % à un facteur 10.
4. Strates (publiées sans seuil) : objets suivis moins de 31 jours : 74 objets, 13 cellules sur 17 tenues = 76,5 % ; objets suivis au moins 31 jours : 25 objets, 14 sur 24 = 58,3 %, biais +0,05 contre +0,148 pour les courts.
5. Erreur type de la part : √(0,654 × 0,346 / 26) = 0,093 : 9,3 points. L'écart au seuil est de 4,6 points, soit environ la moitié de l'erreur type : le verdict dépend du hasard d'échantillonnage. Bootstrap sur le premier test (registre) : probabilité ≈ 0,32 d'atteindre 70 % sur un tirage voisin ; ici 65,4 % tombe dans l'intervalle prédit (38 à 85 %).
6. Exclusions : 428 combinaisons objet × durée sans mesure (242 sans mesure nouvelle dans la durée, 80 avec moins de 3 mesures, 70 sans observation ultérieure, 36 par le défaut « NoneType » de pipeline/26, connu, non corrigé pour garder la chaîne identique). 2025 RB n'a produit aucune cellule : 99 objets sur 100.

**Algorithme : Réplication préenregistrée avec loi figée, critères C1 et C2, sur un tirage neuf stratifié a posteriori par durée de suivi.** Il refait le test sur des objets jamais vus (ni à l'apprentissage ni au test) avec la même chaîne et la même loi, sans réajustement.

*Pourquoi lui :* Un seul test à l'aveugle sur 20 objets laissait la v2 à la limite (probabilité ≈ 0,32 de tenir sur un tirage voisin) ; une réplication sur 100 objets lève une partie de l'incertitude et teste d'autres durées de suivi.

| Alternative | Résultat | Pourquoi écartée |
|---|---|---|
| Réapprendre la loi sur 179 objets | v2 réajustée 0,4549 dex en croisée par objet, pas meilleure que la figée (0,4386) | une réplication doit juger la loi telle qu'elle a été scellée |

**Données.** source : data/raw/neo_ete2025.json (JPL SBDB : 680 géocroiseurs, première observation du 01/06 au 31/08/2025) ; 100 tirés sans remise, graine 20261210 ; observations du MPC téléchargées au fil du calcul. ; combien : 100 objets tirés dont 75 suivis moins de 31 jours (champ data_arc de SBDB) et 25 au moins 31 jours ; 99 donnent au moins une cellule ; 601 cellules ; 26 cellules éligibles. ; periode : Premières observations SBDB du 01/06/2025 (médiane 30/07) au 31/08/2025 ; observations de vérité jusqu'à fin 2026. L'apprentissage et le test viennent de septembre à novembre 2025 (2 septembre au 12 novembre). ; nettoyage : Mêmes règles que le test à l'aveugle (pipeline/26). Une cellule (2025 OX529, durée 0,125 j) a un horizon de 5 283 j car l'objet a des mesures d'archives de 2011 : elle compte parmi les 601 cellules ; la retirer ne change pas le critère C1 (17 sur 26 dans les deux cas, calcul de cette revue).

**Preuve.**

- code : `pipeline/32_replication_loi.py:10-18,25-29 — empreintes des scripts et des fichiers vérifiées ; :30-33 — mesure_objet de pipeline/26 sur 100 objets ; :36-38 — v2 figée ; :40-62 — C1, C2 par strate, verdict.`
- code : `pipeline/26_loi_precision.py:57-101 — mesure d'un objet (même chaîne qu'au test).`
- test : `tests/test_configs.py::test_objets_coherents — 60 objets d'apprentissage, 20 de test, disjoints ; la liste de la réplication est disjointe des 80 autres.`
- test : `tests/test_configs.py::test_plancher_de_bruit_arrondi_du_registre — le plancher de configs/croissance_chaos.json est 10^log10_plancher arrondi à 0,42″.`
- test : `tests/test_registre.py::test_empreinte[loi_precision_v2_scellee_2026-12-09.json] et [loi_precision_scellee_2026-12-09.json] — les sceaux du registre n'ont pas changé.`
- test : `Aucun test automatique ne rejoue les chiffres de la loi (tests/test_regression.py ne rejoue que Galois et plan B). Preuve de remplacement : rejeu de cette revue, v1 retrouvée exactement, v2 retrouvée à 10⁻⁵ près, verdict T1, réplication et tournoi retrouvés au chiffre près.`
- test : `tests/test_gel.py::test_fichier_scelle — 26, 32 et le cœur n'ont pas changé depuis leurs sceaux ; tests/test_configs.py::test_objets_coherents — les 100 objets de réplication sont disjoints des 80 autres.`
- sceau : registry/prereg_replication_loi_2026-12-09.json (tag prereg-replication-loi) + correctif + additif de reprise ; registry/verdict_replication_loi_2026-12-09.json (tag verdict-replication)
- rejouer : `cd /Users/hugob/Dev/trajectoires && make replication   # long ; refuse un fichier non scellé ; rejeu de l'agrégation sans écrire dans le dépôt : /private/tmp/claude-501/s/239419387922/scratchpad/labo-v4/w45/repl.py`
- résultat : `registry/verdict_replication_loi_2026-12-09.json ; results/loi_precision_replication.json (sha256 279a5e1a…)`

**Hypothèses.**

- Les 100 objets tirés sont exchangeables avec les 80 premiers, à la période près.
- Les exclusions sont neutres : faux pour les 36 « NoneType », qui sont des cas où la prédiction aurait été très mauvaise (registry/additif_T1_2026-12-09.json).

**Limites.**

- Seuil de 70 % arbitraire et puissance non calculée : « réfutée de peu » veut dire que le test est peu informatif, pas que la loi est fausse.
- Les cellules d'un même objet sont corrélées : l'erreur type de 9,3 points est probablement trop petite.
- La réplication à rebours cumule changement de période et changement de population (objets suivis moins de 31 jours) ; les deux effets ne sont pas séparés.
- L'objet 2025 OX529 (mesures de 2011) montre que « découvert en été 2025 » n'est pas strictement vrai pour tous les objets tirés.

**Questions du jury.**

- **Pourquoi la réplication s'est-elle faite à rebours dans le temps ?** Le dépôt n'écrit pas la raison. Faits écrits : les 80 objets de septembre à novembre étaient tous déjà utilisés (60 pour l'apprentissage, 20 pour le test) ; la réplication devait comporter des objets suivis moins de 31 jours (réponse partielle au biais de survie) ; elle a pris pour univers tous les géocroiseurs dont la première observation est en juin-août 2025 (680). Conséquence : la loi apprise sur septembre-novembre est jugée sur des objets plus anciens, ce qui est un test « à rebours ». Que ce choix ait été motivé par la disponibilité plutôt que par la recherche d'un biais est une lecture, non prouvée.
- **Cet effet de période explique-t-il la réfutation ?** En partie, selon le banc 44 : le schéma « à rebours » (apprendre sur les plus récents, juger les plus anciens) fait passer la v2 figée de 0,439 à 0,464 dex (+0,025), soit environ 40 % de la dégradation entre apprentissage et réplication (0,421 → 0,485 dex, +0,065). Calcul indicatif de cette revue ; ces schémas ne portent pas sur les mêmes cellules.
- **Peut-on dire que la loi est fausse ?** Non : elle reste 2,7 fois meilleure que le nul (C2 tenu) et à un facteur 10 près 3 fois sur 4 (76 %). Réfutée selon la règle C1 de 70 % : 17 cellules sur 26 au lieu de 19, une différence de 2 cellules. Elle sous-estime l'erreur de 30 %.
- **N'est-il pas contradictoire de la retenir malgré ce verdict ?** La règle de verdict est respectée : « réfutée ». Ce qui est retenu, c'est l'ordre de grandeur, pas la justesse à un facteur 2. Une loi v3 (biais corrigé, nombre de nuits) doit être scellée puis jugée sur un tirage neuf (champ « suite » du verdict).
- **Le défaut « NoneType » fausse-t-il la réplication ?** Il retire 36 combinaisons sur 428 exclusions ; ces cas sont probablement ceux où la loi aurait été la plus mauvaise (additif_T1). Le verdict le dit et ne le corrige pas, pour garder la chaîne identique. Les exclusions flattent la loi : sans elles la réplication serait vraisemblablement encore moins favorable ; la réfutation n'est donc pas un artefact de ces exclusions.
- **Quelle est la puissance de ce test ?** Non calculée. Avec 26 cellules et une erreur type d'environ 9 points, même une loi dont la vraie part serait de 70 % observerait 18 cellules tenues ou moins (donc un verdict « réfuté ») dans 54 % des cas (loi binomiale n = 26, p = 0,7, calcul indicatif de cette revue, cellules supposées indépendantes).

### Pourquoi le gradient boosting n'a pas été retenu (barre « gradient boosting (5 variables) » du tournoi, ligne du tableau par phase, et chapitre 8)

*barre du tournoi et ligne du tableau par phase (chapitre 5) ; courbes et tuiles du chapitre 8 « Les mêmes modèles sous cinq façons de tester »* · identifiant `ch5-gradient-boosting-non-retenu`

**En une phrase.** Le gradient boosting fait jeu égal avec la loi v2 en validation par objet, mais il ne gagne qu'à cause d'une fuite en validation naïve, s'effondre quand on prolonge la durée, et n'a pas de formule utilisable.

**Ce qui est calculé.** Le gradient boosting empile 300 petits arbres de décision (profondeur limitée à 15 feuilles) qui prédisent log10 de l'erreur à partir de 5 variables : durée observée, horizon, nombre de nuits, de stations et de mesures. Il est appris avec la perte « erreur absolue » (qui vise la médiane) et jugé comme les autres modèles.

**Formule.**

`ŷ(x) = Σ_{k=1..300} 0,05 · arbre_k(x), arbres de 15 feuilles au plus, au moins 20 cellules par feuille, perte |y − ŷ|`

| Symbole | Sens |
|---|---|
| x | (log arc, log horizon, log nuits, log stations, log mesures) |
| 0,05 | pas d'apprentissage (learning_rate) : chaque arbre corrige un peu le reste |

**Pas à pas, avec nos valeurs.**

1. Tournoi, validation croisée par objet : boosting 0,4218 dex (×2,64), IC95 0,3898 à 0,4637 ; v2 figée 0,4386 ; gain du boosting contre v2 : −0,0156 à +0,0548 dex (contient 0) → « indistinct de v2 ».
2. Selon le schéma de validation (results/cross_contre_temps.json), boosting contre v2 figée : croisée naïve 0,355 contre 0,439 (le boosting gagne de 0,083 dex) ; par objet 0,427 contre 0,439 ; dans le temps 0,441 contre 0,436 ; à rebours 0,437 contre 0,464 (le boosting gagne de 0,026 dex) ; extrapolation en durée 0,968 contre 0,379.
3. Lecture : (1) le gain en croisée naïve est une fuite (il disparaît quand on tient un objet à l'écart) ; (2) le boosting est bon à rebours (0,437 contre 0,464) mais l'avantage est dans le bruit ; (3) en extrapolation de durée (apprendre sur des arcs ≤ 2 j, juger sur des arcs ≥ 4 j) il se trompe d'un facteur 9,3 (0,968 dex) contre 2,4 pour la v2 (0,379 dex) : un arbre prédit une constante hors de la zone apprise, il ne prolonge pas une pente.
4. Par phase (tournoi) : apprentissage 0,3964 ; test 0,3682 (meilleur de la colonne) ; réplication 0,5033 contre 0,4853 pour la v2 figée.
5. Règle ajoutée par M27 : « un candidat ne gagne un tournoi que s'il gagne aussi dans le temps et en extrapolation de durée ». Le boosting ne remplit pas la seconde condition.
6. Autres raisons : aucune formule à donner au calculateur de la page ; 5 variables et 300 arbres contre 4 coefficients ; pas d'explication physique.

**Algorithme : Gradient boosting d'arbres de régression (HistGradientBoostingRegressor de scikit-learn, perte « absolute_error »).** Il construit un modèle en ajoutant, un par un, de petits arbres de décision qui corrigent les erreurs des précédents ; chaque arbre découpe l'espace des variables en zones où la prédiction est une constante.

*Pourquoi lui :* Challenger d'apprentissage automatique : si les 5 variables d'observation contiennent une structure que la loi ne capte pas, un modèle flexible la trouverait. Résultat : il fait jeu égal par objet (0,4218 contre 0,4386 sans gain prouvé) et perd hors de sa zone d'apprentissage.

| Alternative | Résultat | Pourquoi écartée |
|---|---|---|
| Loi v2 figée (retenue) | 0,4386 dex par objet, 0,3791 en extrapolation de durée | — |
| v2 + nuits + stations + mesures | 0,4184 par objet, 0,4184 en extrapolation | gain non prouvé |

*Référence :* J. H. Friedman, « Greedy function approximation: a gradient boosting machine », The Annals of Statistics, 29(5), 2001, p. 1189-1232.

**Données.** source : Observations optiques brutes du MPC (format 80 colonnes) de 179 géocroiseurs de 2025, téléchargées le 09/12/2026 ; liste d'objets : data/raw/neo_recents.json (80 objets, JPL SBDB, apprentissage et test) et data/raw/neo_ete2025.json (680 objets, JPL SBDB, tirage de 100 pour la réplication). ; combien : 1 839 cellules (objet × durée observée × classe d'horizon) sur 179 objets : 903 cellules de 60 objets d'apprentissage, 335 de 20 objets de test, 601 de 99 objets de réplication (2025 RB n'a produit aucune cellule). Une cellule est la médiane des erreurs de prédiction de toutes les observations réelles postérieures dans une classe d'horizon. ; periode : Apprentissage et test : premières observations du 02/09 au 12/11/2025 (la loi est apprise sur des objets découverts de septembre à novembre). Réplication : premières observations SBDB du 01/06 au 31/08/2025, donc avant. Observations de vérité jusqu'à fin 2026. ; nettoyage : Lecture : satellite, radar, mobile et supprimées écartées (orbite.py:83). Cellules : au moins 3 mesures dans la durée, au moins une mesure nouvelle par rapport à la durée précédente, observations de vérité postérieures d'au moins 0,5 j à la dernière mesure ajustée, erreur strictement positive (26_loi_precision.py:66-95, 104-112). Exclusions : 40 combinaisons objet × durée sur les 20 objets de test, 428 sur les 99 de réplication (dont 36 par le défaut « NoneType », registry/additif_T1_2026-12-09.json).

**Preuve.**

- code : `pipeline/41_tournoi_lois.py:68-71 — gbm : HistGradientBoostingRegressor(**CFG['gbm'], loss='absolute_error', random_state=0) sur (la, lh, ln, ls, lm).`
- code : `configs/tournoi_lois.json › gbm — max_iter 300, learning_rate 0,05, max_leaf_nodes 15, min_samples_leaf 20.`
- code : `pipeline/44_cross_contre_temps.py:47-66 — les cinq schémas ; docs/cross-contre-temps.md, section 1.`
- test : `Aucun test automatique du boosting ; rejeu de cette revue de 41 (identique) ; results/cross_contre_temps.json cité tel quel, non rejoué.`
- sceau : non scellé (exploratoire)
- rejouer : `python pipeline/44_cross_contre_temps.py (ou make validation) ; python pipeline/41_tournoi_lois.py`
- résultat : `results/tournoi_lois.json ; results/cross_contre_temps.json`

**Hypothèses.**

- Les hyperparamètres fixés d'avance (300 arbres, 15 feuilles, pas 0,05) sont raisonnables : non optimisés.

**Limites.**

- Hyperparamètres non réglés par validation imbriquée : on ne sait pas si un boosting mieux réglé ferait mieux (non prouvé).
- Dans le temps le boosting est à égalité avec la v2 (0,441 contre 0,436) et à rebours il est meilleur (0,437 contre 0,464) : son abandon repose sur l'extrapolation de durée, la fuite en validation naïve et la complexité.
- Le boosting a gagné sur la phase test en croisée par objet (0,368) : non expliqué.

**Questions du jury.**

- **Le boosting n'est-il pas meilleur que la loi ?** Pas de façon prouvée : intervalle de gain −0,016 à +0,055 dex. Dans le temps (0,441 contre 0,436) et en extrapolation de durée (0,968 contre 0,379) il est pire ; à rebours (0,437 contre 0,464) il est meilleur, mais l'écart est petit.
- **L'effondrement en extrapolation tient-il au réglage ?** À la nature des arbres : au-delà de la plage apprise, la prédiction est constante. Avec d'autres réglages l'effet resterait. Non testé avec d'autres hyperparamètres.
- **Comment éviter qu'un modèle gagne par fuite ?** Par objet ou par groupe : la fuite naïve (0,355 contre 0,427) en donne la mesure. La règle ajoutée par le projet est de juger aussi dans le temps et en extrapolation.
- **Pourquoi ne pas utiliser le boosting pour compléter la loi ?** Un gain de 0,02 dex non prouvé ne justifie pas 300 arbres ; une v3 devrait plutôt utiliser des variables propres à l'objet (distance à la Terre, angle de phase, vitesse, magnitude absolue H, docs/tournoi-lois.md) : à tester.
