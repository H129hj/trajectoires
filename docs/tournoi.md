# Tournoi des algorithmes d'orbite

> Question d'Hugo : mettre 5 à 10 algorithmes au défi sur les mêmes cas, les comparer cas par cas, garder le meilleur et dire pourquoi, comment et sur quoi il gagne.
> Jusqu'ici les méthodes avaient été comparées une itération à la fois. Ici elles passent toutes sur exactement les mêmes cas.

Tout est rejouable : `pipeline/40_tournoi_orbites.py` (paramètres dans `configs/tournoi_orbites.json`, méthodes nouvelles dans `src/trajectoires/candidats.py`, tests dans `tests/test_candidats.py`).
Sorties : `results/tournoi_orbites_brut.json` (une ligne par cas), `results/tournoi_orbites.json` (tableaux, intervalles, tests), `results/tournoi_orbites_resume.md` (tous les tableaux, y compris les variantes d'ablation par horizon).

## 1. Protocole

- **Objets** : 15 géocroiseurs de 2025 tirés (graine fixe 20261209) parmi les 28 objets d'APPRENTISSAGE éligibles du préenregistrement de la loi de précision (éligibilité : au moins 3 mesures dans les 3 premières heures, 6 dans les 24 premières, 3 horizons disponibles, plus de mesures à 8 jours qu'à 24 h ; elle ne regarde jamais un résultat). Aucun objet de test ni de réplication. Les objets pilotes de mise au point (SM, SE4) sont hors de ces 15.
- **Mêmes cas pour tous** : une graine par objet (`graine(des)`, comme `pipeline/26`), chaque méthode repart de cette graine. Chaque cas = objet × fenêtre × horizon ; la vérité est la première vraie mesure MPC à `t0 + max(h, fenêtre + 0,5 j)` (règle de `corps_neuf.teste3`).
- **Tâche A, une nuit** : fenêtres 3 h et 24 h, horizons J+1, J+3, J+7, J+30. 50 cas par fenêtre.
- **Tâche B, plusieurs nuits** : L = 2, 4, 8 jours, vérité = toutes les mesures postérieures d'au moins 0,5 j. 15, 13 et 12 objets (les durées sans mesure nouvelle sont exclues, comme dans `pipeline/28`).
- **Couverture d'une région nuage** : rang de `corps_neuf.rang_noyau` (le nuage est convolué avec le bruit de la mesure de vérité, σ = max(0,5″, σ estimé) ; le tableau d'ablation montre que ce bruit ne change aucun rang). **Couverture d'une ellipse** : d² ≤ 5,991 (95 %) ou 1,386 (50 %). **Taille** : rayon du disque de même aire que la région à 95 %.
- **Statistiques** : intervalles de confiance à 95 % par bootstrap sur les OBJETS (5 000 tirages, on retire des objets avec tous leurs cas) ; tests appariés de Wilcoxon par objet ; correction de Holm, une famille par tableau.
- **Règle de désignation du gagnant, écrite dans la config avant le calcul.** A : parmi les méthodes à région, taux d'échec ≤ 10 % et couverture à 95 % ≥ 90 % dans CHAQUE fenêtre, puis plus petite taille médiane. B : couverture à 95 % ≥ 90 % pour CHAQUE L, puis plus petit NLL médian.

Les 8 candidats de la tâche A : (1) extrapolation linéaire de α et δ, (2) grand cercle, (3) Gauss + corrections différentielles, solution nominale, (4) idem + ellipse de la covariance linéaire, (5) Monte-Carlo de 1 000 VA tirés de cette covariance, propagés non linéairement, (6) Line of Variations de Milani (1999), 1 000 VA sur la courbe, (7) grille sur la région admissible (`grille_adaptative`), (8) MCMC (`mcmc3`, `corps_neuf.py`). Les 5 estimateurs de la tâche B : covariance formelle, sandwich par blocs station × nuit (CR0), jackknife par bloc (CR3), formelle gonflée d'un facteur appris sur les AUTRES objets (même L), bootstrap par bloc.


## 2. Tâche A : une nuit

Format des cases : valeur [IC 95 % bootstrap sur les objets]. « échec » = part des cas où la méthode n'a rien rendu (aucune racine de Gauss, covariance inutilisable, intégration interrompue, délai de 900 s). Les erreurs et tailles sont calculées sur les cas réussis seulement : une méthode qui échoue sur les cas difficiles paraît meilleure qu'elle n'est, d'où la colonne « échec ». Les temps sont mesurés avec 6 processus en parallèle (valeurs relatives).
Les variantes d'ablation par horizon sont dans `results/tournoi_orbites_resume.md`.

#### Fenêtre 3 h


**J+1**

| Méthode | n | échec | erreur médiane (″) | couv. 50 % (%) | couv. 95 % (%) | taille région 95 % (″) | temps (s) |
|---|---|---|---|---|---|---|---|
| 1 linéaire | 14 | 0 % | 362 [121 ; 511] | — | — | — | 0 |
| 2 grand cercle | 14 | 0 % | 304 [173 ; 438] | — | — | — | 0 |
| 3 Gauss+DC | 14 | 29 % | 2093 [411 ; 317565] | — | — | — | 2 |
| 4 Gauss+DC + ellipse | 14 | 29 % | 2093 [411 ; 317565] | 70 [40 ; 100] | 80 [50 ; 100] | 5052 [1731 ; 12350] | 2 |
| 5 Monte-Carlo VA | 14 | 43 % | 12054 [1798 ; 590450] | 62 [25 ; 88] | 100 [100 ; 100] | 77649 [70099 ; 116960] | 20 |
| 6 LOV | 14 | 50 % | 228 [162 ; 2503] | 14 [0 ; 43] | 29 [0 ; 57] | 299 [76 ; 1532] | 21 |
| 7 grille | 14 | 0 % | 940 [414 ; 3083] | 57 [29 ; 86] | 100 [100 ; 100] | 1945 [515 ; 18970] | 27 |
| 8 MCMC | 14 | 0 % | 660 [353 ; 1505] | 50 [29 ; 79] | 100 [100 ; 100] | 1271 [515 ; 7247] | 16 |

**J+3**

| Méthode | n | échec | erreur médiane (″) | couv. 50 % (%) | couv. 95 % (%) | taille région 95 % (″) | temps (s) |
|---|---|---|---|---|---|---|---|
| 1 linéaire | 10 | 0 % | 752 [231 ; 2466] | — | — | — | 0 |
| 2 grand cercle | 10 | 0 % | 650 [232 ; 1735] | — | — | — | 0 |
| 3 Gauss+DC | 10 | 30 % | 38413 [4172 ; 323455] | — | — | — | 2 |
| 4 Gauss+DC + ellipse | 10 | 30 % | 38413 [4172 ; 323455] | 71 [43 ; 100] | 71 [29 ; 100] | 10703 [3351 ; 1352837] | 2 |
| 5 Monte-Carlo VA | 10 | 50 % | 262232 [6032 ; 630857] | 60 [20 ; 100] | 100 [100 ; 100] | 82694 [71941 ; 192403] | 17 |
| 6 LOV | 10 | 50 % | 4199 [209 ; 624946] | 0 [0 ; 0] | 20 [0 ; 60] | 779 [15 ; 22985] | 25 |
| 7 grille | 10 | 0 % | 10530 [1471 ; 18506] | 70 [40 ; 90] | 100 [100 ; 100] | 43581 [1645 ; 83395] | 20 |
| 8 MCMC | 10 | 0 % | 6618 [1438 ; 13547] | 70 [40 ; 100] | 100 [100 ; 100] | 26357 [1702 ; 66984] | 15 |

**J+7**

| Méthode | n | échec | erreur médiane (″) | couv. 50 % (%) | couv. 95 % (%) | taille région 95 % (″) | temps (s) |
|---|---|---|---|---|---|---|---|
| 1 linéaire | 13 | 0 % | 4561 [1530 ; 5858] | — | — | — | 0 |
| 2 grand cercle | 13 | 0 % | 2785 [1332 ; 5561] | — | — | — | 0 |
| 3 Gauss+DC | 13 | 38 % | 187053 [4727 ; 620835] | — | — | — | 1 |
| 4 Gauss+DC + ellipse | 13 | 38 % | 187053 [4727 ; 620835] | 62 [25 ; 88] | 62 [25 ; 88] | 16869 [1598 ; 58023] | 1 |
| 5 Monte-Carlo VA | 13 | 46 % | 535074 [50115 ; 598951] | 43 [14 ; 86] | 71 [43 ; 100] | 116704 [76348 ; 157488] | 17 |
| 6 LOV | 13 | 62 % | 31321 [2569 ; 608527] | 20 [0 ; 60] | 60 [20 ; 100] | 4394 [78 ; 76171] | 20 |
| 7 grille | 13 | 0 % | 35569 [11310 ; 96078] | 69 [46 ; 92] | 100 [100 ; 100] | 103044 [79312 ; 112632] | 24 |
| 8 MCMC | 13 | 0 % | 30208 [11289 ; 77009] | 62 [38 ; 85] | 100 [100 ; 100] | 91326 [36251 ; 110101] | 18 |

**J+30**

| Méthode | n | échec | erreur médiane (″) | couv. 50 % (%) | couv. 95 % (%) | taille région 95 % (″) | temps (s) |
|---|---|---|---|---|---|---|---|
| 1 linéaire | 13 | 0 % | 43758 [21339 ; 121445] | — | — | — | 0 |
| 2 grand cercle | 13 | 0 % | 30718 [20139 ; 91588] | — | — | — | 0 |
| 3 Gauss+DC | 13 | 38 % | 152669 [54879 ; 522349] | — | — | — | 4 |
| 4 Gauss+DC + ellipse | 13 | 38 % | 152669 [54879 ; 522349] | 38 [12 ; 75] | 38 [12 ; 75] | 35238 [4139 ; 147049] | 4 |
| 5 Monte-Carlo VA | 13 | 46 % | 195993 [84526 ; 513186] | 0 [0 ; 0] | 43 [14 ; 86] | 79584 [55270 ; 153930] | 22 |
| 6 LOV | 13 | 54 % | 108899 [51771 ; 329382] | 0 [0 ; 0] | 50 [17 ; 83] | 73119 [9182 ; 101797] | 23 |
| 7 grille | 13 | 0 % | 123002 [96879 ; 256089] | 15 [0 ; 38] | 100 [100 ; 100] | 100159 [77681 ; 111505] | 30 |
| 8 MCMC | 13 | 0 % | 121297 [97942 ; 235131] | 31 [8 ; 54] | 85 [62 ; 100] | 97963 [57732 ; 110368] | 18 |

**Tous horizons**

| Méthode | n | échec | erreur médiane (″) | couv. 50 % (%) | couv. 95 % (%) | taille région 95 % (″) | temps (s) |
|---|---|---|---|---|---|---|---|
| 1 linéaire | 50 | 0 % | 2034 [1050 ; 4403] | — | — | — | 0 |
| 2 grand cercle | 50 | 0 % | 1358 [935 ; 2874] | — | — | — | 0 |
| 3 Gauss+DC | 50 | 34 % | 54879 [4955 ; 396236] | — | — | — | 2 |
| 4 Gauss+DC + ellipse | 50 | 34 % | 54879 [4955 ; 396236] | 61 [33 ; 87] | 64 [39 ; 88] | 10703 [4724 ; 38012] | 2 |
| 5 Monte-Carlo VA | 50 | 46 % | 195993 [28594 ; 583231] | 41 [17 ; 62] | 78 [60 ; 93] | 82694 [77171 ; 116960] | 17 |
| 6 LOV | 50 | 54 % | 24457 [2536 ; 329382] | 9 [0 ; 27] | 39 [12 ; 68] | 1458 [299 ; 26066] | 21 |
| 7 grille | 50 | 0 % | 13001 [9703 ; 35569] | 52 [35 ; 69] | 100 [100 ; 100] | 75796 [15199 ; 92935] | 24 |
| 8 MCMC | 50 | 0 % | 12471 [6186 ; 30542] | 52 [31 ; 72] | 96 [90 ; 100] | 55341 [15933 ; 78971] | 16 |

#### Fenêtre 24 h


**J+1**

| Méthode | n | échec | erreur médiane (″) | couv. 50 % (%) | couv. 95 % (%) | taille région 95 % (″) | temps (s) |
|---|---|---|---|---|---|---|---|
| 1 linéaire | 14 | 0 % | 68 [41 ; 152] | — | — | — | 0 |
| 2 grand cercle | 14 | 0 % | 59 [32 ; 115] | — | — | — | 0 |
| 3 Gauss+DC | 14 | 0 % | 4 [1 ; 19] | — | — | — | 1 |
| 4 Gauss+DC + ellipse | 14 | 0 % | 4 [1 ; 17] | 86 [64 ; 100] | 100 [100 ; 100] | 9 [4 ; 19] | 1 |
| 5 Monte-Carlo VA | 14 | 0 % | 4 [1 ; 22] | 79 [57 ; 100] | 100 [100 ; 100] | 7 [4 ; 17] | 3 |
| 6 LOV | 14 | 0 % | 4 [1 ; 15] | 64 [36 ; 86] | 100 [100 ; 100] | 8 [4 ; 31] | 19 |
| 7 grille | 14 | 0 % | 3 [1 ; 14] | 79 [57 ; 100] | 100 [100 ; 100] | 11 [4 ; 24] | 124 |
| 8 MCMC | 14 | 0 % | 5 [2 ; 19] | 71 [50 ; 93] | 93 [79 ; 100] | 9 [5 ; 18] | 43 |

**J+3**

| Méthode | n | échec | erreur médiane (″) | couv. 50 % (%) | couv. 95 % (%) | taille région 95 % (″) | temps (s) |
|---|---|---|---|---|---|---|---|
| 1 linéaire | 10 | 0 % | 229 [108 ; 2074] | — | — | — | 0 |
| 2 grand cercle | 10 | 0 % | 250 [88 ; 1357] | — | — | — | 0 |
| 3 Gauss+DC | 10 | 0 % | 40 [19 ; 153] | — | — | — | 1 |
| 4 Gauss+DC + ellipse | 10 | 0 % | 40 [19 ; 157] | 90 [70 ; 100] | 100 [100 ; 100] | 52 [22 ; 98] | 1 |
| 5 Monte-Carlo VA | 10 | 0 % | 39 [19 ; 299] | 90 [70 ; 100] | 100 [100 ; 100] | 74 [38 ; 581] | 3 |
| 6 LOV | 10 | 0 % | 24 [13 ; 159] | 50 [20 ; 80] | 100 [100 ; 100] | 62 [36 ; 332] | 20 |
| 7 grille | 10 | 0 % | 23 [6 ; 147] | 90 [70 ; 100] | 100 [100 ; 100] | 78 [37 ; 310] | 122 |
| 8 MCMC | 10 | 0 % | 51 [16 ; 249] | 70 [40 ; 100] | 90 [70 ; 100] | 63 [37 ; 305] | 48 |

**J+7**

| Méthode | n | échec | erreur médiane (″) | couv. 50 % (%) | couv. 95 % (%) | taille région 95 % (″) | temps (s) |
|---|---|---|---|---|---|---|---|
| 1 linéaire | 13 | 0 % | 2890 [1108 ; 3666] | — | — | — | 0 |
| 2 grand cercle | 13 | 0 % | 2593 [1032 ; 3724] | — | — | — | 0 |
| 3 Gauss+DC | 13 | 0 % | 277 [48 ; 877] | — | — | — | 1 |
| 4 Gauss+DC + ellipse | 13 | 0 % | 277 [48 ; 877] | 85 [62 ; 100] | 100 [100 ; 100] | 177 [79 ; 303] | 1 |
| 5 Monte-Carlo VA | 13 | 0 % | 273 [52 ; 826] | 77 [54 ; 100] | 100 [100 ; 100] | 305 [182 ; 2188] | 3 |
| 6 LOV | 13 | 0 % | 152 [64 ; 834] | 54 [31 ; 77] | 100 [100 ; 100] | 210 [147 ; 1490] | 18 |
| 7 grille | 13 | 0 % | 152 [65 ; 863] | 77 [54 ; 100] | 100 [100 ; 100] | 303 [181 ; 932] | 124 |
| 8 MCMC | 13 | 0 % | 332 [61 ; 710] | 54 [31 ; 77] | 92 [77 ; 100] | 291 [190 ; 738] | 43 |

**J+30**

| Méthode | n | échec | erreur médiane (″) | couv. 50 % (%) | couv. 95 % (%) | taille région 95 % (″) | temps (s) |
|---|---|---|---|---|---|---|---|
| 1 linéaire | 13 | 0 % | 33098 [18394 ; 114653] | — | — | — | 0 |
| 2 grand cercle | 13 | 0 % | 38721 [18148 ; 81842] | — | — | — | 0 |
| 3 Gauss+DC | 13 | 0 % | 1545 [769 ; 7406] | — | — | — | 1 |
| 4 Gauss+DC + ellipse | 13 | 0 % | 1545 [769 ; 7406] | 77 [54 ; 100] | 85 [62 ; 100] | 2150 [1153 ; 4036] | 1 |
| 5 Monte-Carlo VA | 13 | 0 % | 2272 [830 ; 8020] | 69 [46 ; 92] | 100 [100 ; 100] | 6407 [2432 ; 15426] | 3 |
| 6 LOV | 13 | 0 % | 1466 [694 ; 7733] | 54 [23 ; 77] | 100 [100 ; 100] | 5481 [2298 ; 14678] | 19 |
| 7 grille | 13 | 0 % | 2115 [772 ; 7476] | 62 [31 ; 85] | 100 [100 ; 100] | 6138 [2561 ; 9887] | 135 |
| 8 MCMC | 13 | 0 % | 1160 [729 ; 21406] | 69 [46 ; 92] | 92 [77 ; 100] | 5476 [2559 ; 11467] | 43 |

**Tous horizons**

| Méthode | n | échec | erreur médiane (″) | couv. 50 % (%) | couv. 95 % (%) | taille région 95 % (″) | temps (s) |
|---|---|---|---|---|---|---|---|
| 1 linéaire | 50 | 0 % | 1123 [433 ; 2890] | — | — | — | 0 |
| 2 grand cercle | 50 | 0 % | 1075 [431 ; 2593] | — | — | — | 0 |
| 3 Gauss+DC | 50 | 0 % | 94 [33 ; 255] | — | — | — | 1 |
| 4 Gauss+DC + ellipse | 50 | 0 % | 94 [33 ; 255] | 84 [66 ; 98] | 96 [90 ; 100] | 90 [55 ; 130] | 1 |
| 5 Monte-Carlo VA | 50 | 0 % | 143 [41 ; 308] | 78 [55 ; 96] | 100 [100 ; 100] | 215 [118 ; 583] | 3 |
| 6 LOV | 50 | 0 % | 73 [27 ; 249] | 56 [33 ; 78] | 100 [100 ; 100] | 167 [63 ; 402] | 19 |
| 7 grille | 50 | 0 % | 68 [27 ; 237] | 76 [55 ; 94] | 100 [100 ; 100] | 187 [115 ; 421] | 124 |
| 8 MCMC | 50 | 0 % | 110 [39 ; 376] | 66 [42 ; 88] | 92 [76 ; 100] | 185 [104 ; 470] | 43 |

### Ce que disent les tableaux de la tâche A

**Fenêtre 3 h : personne ne sait prédire, et c'est le résultat.** Les erreurs médianes des méthodes d'orbite se comptent en milliers de secondes d'arc (grille 13 000″, MCMC 12 000″, soit 3 à 4 degrés) ; les régions à 95 % font 55 000 à 76 000″ de rayon (15 à 21 degrés). Elles couvrent à peu près tout (100 % pour la grille, 96 % pour le MCMC) parce qu'elles sont énormes. La méthode de Gauss ne trouve aucune racine pour 5 des 15 objets, et les candidats 5 et 6 (qui en dépendent) échouent dans 46 % et 54 % des cas, dont des intégrations interrompues et un délai dépassé. Seuls la grille et le MCMC ont 0 % d'échec. Sur la précision du centre, les deux méthodes naïves battent les méthodes d'orbite : grand cercle moins grille = −0,61 en log10 de l'erreur (p de Holm 0,002), grand cercle moins MCMC = −0,52 (p de Holm 0,040) ; elles n'annoncent en revanche aucune région.

**Fenêtre 24 h : tout fonctionne, et les méthodes d'orbite sont ex æquo.** Erreur médiane tous horizons : Gauss+DC 94″, LOV 73″, grille 68″, MCMC 110″, Monte-Carlo 143″, contre 1 100″ pour les deux naïves (douze paires naïve/orbite significatives, p de Holm ≤ 0,026). Aucune paire entre méthodes d'orbite n'est significative sur le centre. Sur la taille de la région, Gauss+DC avec ellipse (90″) est significativement plus petite que la grille (p de Holm 0,001), le Monte-Carlo (0,001) et le MCMC (0,002), avec une couverture à 95 % de 96 % [90 ; 100] et un temps de 1 s contre 124 s pour la grille. Sa couverture est de 85 % [62 ; 100] à J+30 : c'est son point faible.

## 3. Tâche B : plusieurs nuits

Couverture réelle de l'ellipse à 95 % sur les vraies mesures futures, tous horizons confondus (une valeur par objet, puis moyenne sur les objets). NLL = ½(d² + ln det S), médiane par objet : score propre, qui punit à la fois l'excès de confiance et l'excès de largeur. Le tableau complet par classe d'horizon est dans `results/tournoi_orbites_resume.md`.

| L (j) | Méthode | couv. 95 % (%) | couv. 50 % (%) | NLL médian | taille région 95 % (″) | objets |
|---|---|---|---|---|---|---|
| 2 | formelle | 88 [70 ; 100] | 64 [41 ; 85] | 9.5 [7.6 ; 11.9] | 252 [63 ; 713] | 15 |
| 2 | cr0 | 26 [11 ; 44] | 15 [1 ; 33] | 19.1 [10.4 ; 21.8] | 55 [15 ; 343] | 15 |
| 2 | cr3 | 89 [76 ; 99] | 58 [37 ; 79] | 12.5 [8.0 ; 14.5] | 510 [58 ; 1591] | 15 |
| 2 | gonflee | 90 [76 ; 100] | 87 [69 ; 100] | 10.7 [7.8 ; 14.8] | 489 [122 ; 1018] | 15 |
| 2 | bootstrap | 97 [91 ; 100] | 88 [76 ; 99] | 18.7 [11.5 ; 20.2] | 26558 [1620 ; 58420] | 15 |
| 4 | formelle | 85 [62 ; 100] | 54 [28 ; 79] | 7.8 [4.8 ; 11.5] | 91 [19 ; 441] | 13 |
| 4 | cr0 | 40 [17 ; 64] | 6 [2 ; 10] | 14.1 [5.3 ; 20.5] | 31 [10 ; 74] | 13 |
| 4 | cr3 | 70 [48 ; 91] | 38 [16 ; 61] | 8.5 [5.7 ; 12.9] | 45 [23 ; 555] | 13 |
| 4 | gonflee | 94 [82 ; 100] | 84 [61 ; 100] | 9.2 [6.2 ; 13.4] | 242 [52 ; 694] | 13 |
| 4 | bootstrap | 100 [99 ; 100] | 80 [62 ; 97] | 13.2 [7.6 ; 15.0] | 1463 [78 ; 4434] | 13 |
| 8 | formelle | 100 [100 ; 100] | 90 [77 ; 99] | 6.2 [3.8 ; 8.0] | 47 [18 ; 128] | 12 |
| 8 | cr0 | 70 [45 ; 91] | 36 [16 ; 59] | 6.4 [3.8 ; 8.3] | 20 [5 ; 37] | 12 |
| 8 | cr3 | 100 [99 ; 100] | 63 [37 ; 85] | 7.0 [3.4 ; 8.7] | 38 [10 ; 139] | 12 |
| 8 | gonflee | 91 [78 ; 100] | 47 [24 ; 71] | 5.8 [3.0 ; 7.4] | 23 [9 ; 68] | 12 |
| 8 | bootstrap | 100 [100 ; 100] | 99 [98 ; 100] | 8.1 [4.6 ; 14.9] | 134 [23 ; 5541] | 12 |

Facteur appris de gonflement de la formelle (médiane des facteurs hors objet) : 1,94 à L = 2, 2,66 à L = 4, 0,53 à L = 8. Il n'est donc pas constant : à 8 jours la formelle est déjà trop large. Rapport CR0 / formelle (racine du rapport des traces) : 0,32, 0,47, 0,51 en médiane, c'est-à-dire que le sandwich CR0 est PLUS PETIT que la formelle.

Tests de Wilcoxon appariés (Holm) : à L = 2, le bootstrap a un NLL pire que CR3 (+4,7, p de Holm 0,001) et que la formelle gonflée (+4,0, 0,001) ; à L = 8, pire que la formelle (+2,0, 0,005), CR3 (+1,1, 0,008) et la formelle gonflée (+1,8, 0,005) ; CR0 s'éloigne de 95 % significativement plus que la formelle, CR3, la gonflée et le bootstrap à L = 2, et que la gonflée et le bootstrap à L = 4. Aucune autre paire n'est séparée.

## 4. Gagnants

### Tâche A

**Selon la règle écrite avant le calcul : le MCMC** (couverture 96 % et 92 %, taille moyenne des deux fenêtres 27 800″, devant la grille, 38 000″). Éligibles : seulement la grille et le MCMC, parce que les candidats 4, 5 et 6 échouent trop en 3 h (34 %, 46 %, 54 %) et couvrent trop peu (4 : 64 % ; 6 : 39 %).

**Cette désignation est fragile et je ne la présente pas comme une victoire.** La différence MCMC / grille n'est pas significative (taille : +0,14 en log10 [−0,03 ; +0,30] à 3 h, +0,00 [−0,18 ; +0,28] à 24 h ; centre : −0,20 [−0,49 ; +0,07] à 24 h), elle vient presque entièrement de la fenêtre de 3 h où les deux régions font 15 à 20 degrés, et à 24 h le MCMC couvre moins (92 % contre 100 %). En revanche il est trois fois plus rapide (43 s contre 124 s). La grille, notre méthode retenue, n'est donc pas battue ni confirmée par ce tournoi.

**Ce que le tournoi établit plus solidement :**
- À 24 h, la méthode simple Gauss + corrections différentielles avec ellipse linéaire suffit : région significativement plus petite que celles de la grille, du Monte-Carlo et du MCMC, centre indiscernable du meilleur, 1 s de calcul. Seule faiblesse : 85 % de couverture à J+30.
- À 3 h, la seule chose qui différencie les méthodes est de pouvoir tourner : les méthodes qui partent d'une solution de Gauss ou d'une covariance de 6 paramètres échouent ou donnent des régions inutilisables parce qu'un arc de 3 h ne contraint pas la distance.

### Tâche B

**Selon la règle : le bootstrap par bloc**, seul à avoir une couverture ≥ 90 % pour chaque L (97, 100, 100 %). **Cette désignation est un artefact du seuil et je la déconseille** : ses ellipses sont environ 100 fois plus larges que la formelle (taille médiane 26 600″ contre 252″ à L = 2), son NLL est le moins bon avec CR0 (13,4 en moyenne contre 7,8 pour la formelle), et il est significativement moins bon que CR3 et que la formelle gonflée au NLL. La formelle gonflée est à 0,8999, 0,936, 0,913 : elle manque le seuil de 0,90 à L = 2 de 0,0001. CR3 est à 0,89, 0,70, 0,996.

**Lecture raisonnable (post hoc, à ne pas prendre pour le verdict préenregistré) : la formelle gonflée d'un facteur appris ou CR3.** Les deux sont environ 2 fois plus larges que la formelle (489″ et 510″ contre 252″ à L = 2) pour une couverture de 90 % et 89 %. Mais les intervalles de confiance sont très larges (12 à 15 objets) et ni la formelle (88, 85, 100 %), ni CR3, ni la gonflée ne sont séparées statistiquement.

## 5. Pourquoi : ablation des facteurs

Différences appariées sur les mêmes cas, IC 95 % bootstrap sur les objets. « Δ log10 taille » = log10 du rapport des tailles (+0,3 = deux fois plus grand). Tableau complet dans `results/tournoi_orbites_resume.md`.

| Facteur (de → vers) | Fenêtre | Effet mesuré |
|---|---|---|
| Propagation non linéaire de la même covariance (4 → 5) | 24 h | région 2,6 fois plus grande (+0,41 [+0,19 ; +0,73]), couverture +4 points [0 ; +10], erreur non significativement changée. La linéarisation suffit à 24 h |
| | 3 h | région 9 fois plus grande (+0,96 [+0,51 ; +1,38]) |
| A priori physique « lié au Soleil » (5 → 5 admissible, 6 → 6 admissible) | 3 h et 24 h | aucun effet significatif, sauf une taille de LOV un peu plus petite à 3 h (−0,39 [−1,12 ; −0,01], limite) |
| Tirage 1D le long de la LOV au lieu de 6D (5 → 6) | 3 h | région 100 fois plus petite (−2,04 [−3,17 ; −0,66]) mais couverture −35 points [−63 ; 0] : la LOV est trop étroite |
| | 24 h | région 1,35 fois plus petite (−0,13 [−0,41 ; −0,01]), couverture inchangée |
| A posteriori sur la fibre (ρ, ρ̇) au lieu d'un tirage gaussien (5 admissible → 7) | 3 h | erreur du centre 15 fois plus petite (−1,17 [−1,44 ; −0,28]), couverture +19 points [0 ; +42] : le seul facteur qui améliore le centre à 3 h |
| | 24 h | aucun effet significatif |
| Zoom adaptatif | 3 h et 24 h | aucun (résultats identiques à 3 h) |
| Bruit a priori sig0 0,25″ → 0,5″ | 3 h et 24 h | aucun effet significatif sur la couverture ; taille +0,16 [0 ; +0,28] à 24 h |
| sig0 0,5″ → 1,0″ | 24 h | région 1,9 fois plus grande (+0,27 [+0,12 ; +0,33]), couverture déjà à 100 % |
| Erreurs systématiques station × nuit (`corps_neuf5`) | 3 h et 24 h | aucun effet significatif |
| Taille du nuage, 300 → 1 200 points | 3 h et 24 h | aucun effet significatif |
| Bruit de la mesure de vérité ajouté au nuage | 3 h et 24 h | aucun : tous les rangs sont identiques |
| Centre = centre du nuage au lieu de l'orbite nominale | 3 h et 24 h | non significatif (+0,67 [−0,04 ; +1,20] à 3 h, −0,12 [−0,45 ; +0,24] à 24 h) |
| Grille au lieu du MCMC | 3 h et 24 h | couverture +4 et +8 points, taille et erreur non significatives |

Lecture : une seule chose change nettement le résultat au-delà de « la méthode tourne ou non ». À 3 h, c'est de pondérer les orbites candidates par leur accord avec la nuit sur la fibre (ρ, ρ̇) (gain de précision du centre ×15), pas la physique ajoutée ni la taille du nuage ni la sophistication du modèle d'erreur. Tous les autres facteurs sont soit sans effet détectable avec 15 objets, soit des compromis largeur / couverture.

Tâche B : le facteur déterminant est la prise en compte de la corrélation par blocs avec peu de blocs. CR0 (6 à 9 blocs) sous-estime (couverture 26, 40, 70 %), le jackknife CR3 corrige le biais de levier (89, 70, 99,6 %), le facteur appris corrige globalement (90, 94, 91 %) mais varie selon L, et le bootstrap par bloc sur-corrige jusqu'à l'inutilité. Je n'ai pas isolé ces facteurs dans une ablation séparée à partir des estimateurs : elle découle seulement de la comparaison de ces cinq estimateurs.

## 6. Où un candidat simple fait aussi bien

- **À 24 h, le centre** : Gauss + corrections différentielles (1 s) est indiscernable de la grille (124 s), du MCMC et de la LOV. Aucune paire d'orbite n'est significative.
- **À 24 h, la région** : l'ellipse linéaire du candidat 4 est significativement plus petite que celles des méthodes non linéaires, avec une couverture de 96 %.
- **À 3 h, le centre** : le grand cercle et l'extrapolation linéaire sont significativement meilleurs que la grille et le MCMC (erreur médiane tous horizons 1 360″ et 2 030″ contre 13 000″ et 12 500″). Ils ne donnent aucune région.
- **Tâche B** : la formelle seule (88, 85, 100 % de couverture, meilleur NLL moyen 7,8) n'est séparée statistiquement ni de CR3 ni de la formelle gonflée ; seul CR0 est clairement à côté.

## 7. Ce qui reste incertain

- **15 objets seulement** (12 à 15 en tâche B) : les intervalles de confiance sont larges, la plupart des différences entre méthodes ne sont pas significatives, et le résultat de la règle de désignation (MCMC, bootstrap) tient à des seuils qu'un objet de plus ou de moins peut déplacer. Le plan prévoyait de commencer à 15 ; la suite naturelle est de passer à 30 puis 60 objets d'apprentissage. Le calcul complet de ce lot a pris 51 minutes avec 6 processus.
- **Objets d'apprentissage seulement** : rien ici n'est une confirmation à l'aveugle. Les objets d'aucun test préenregistré n'ont été touchés.
- **Échecs de la LOV et du Monte-Carlo** : à 3 h, 3 cas LOV échouent avec « TypeError : NoneType » (le message est trompeur : très probablement une intégration interrompue, que `yarkovsky.integre7` ne signale pas), un Monte-Carlo dépasse le délai de 900 s. Je n'ai pas cherché à rendre ces méthodes plus robustes (pas de reprise avec un pas plus petit, pas de LOV partant d'une autre solution). Une LOV mieux réglée (`n_par_cote`, portée, nombre de pas de correction) pourrait avoir de meilleurs résultats ; ses paramètres sont ceux écrits dans la config, non ajustés.
- **Métrique de taille** : le rayon équivalent est calculé avec un noyau gaussien et une grille plane dans le plan tangent. C'est une approximation, grossière pour des régions de plus de quelques dizaines de degrés (cas de 3 h).
- **σ de mesure** : plancher de 0,5″ pour tous, et estimateur σ² = Σr² / (2n − 6) pour la covariance formelle. `pipeline/28` utilisait le rms sans correction des degrés de liberté ; la formelle est donc ici un peu plus large que dans ce script.
- **Bootstrap par bloc de la tâche B** : version « paires » du modèle linéarisé (blocs rééchantillonnés avec leurs lignes de jacobienne). La version « résidus seuls à effet fixe » avec poids de Rademacher revient exactement à CR0, ce qui n'aurait rien apporté ; le résultat du bootstrap dépend de ce choix.
- **Formelle gonflée** : un seul facteur par L, appris hors objet. Il n'est pas stable (1,94 ; 2,66 ; 0,53) ; ni un facteur par horizon, ni un facteur transféré d'un L à l'autre n'ont été essayés.
- **Cas sans mesure nouvelle** : à L = 4 et 8, 5 durées d'objets sont exclues (pas de mesure nouvelle), donc 13 et 12 objets.
- **Mêmes données que la loi de précision** : l'erreur est ici mesurée contre UNE mesure par horizon (tâche A), pas la médiane de toutes les mesures d'une classe d'horizon comme dans `pipeline/26`.
- **Temps de calcul** : mesurés avec 6 processus simultanés, donc comparables entre eux mais pas absolus.
