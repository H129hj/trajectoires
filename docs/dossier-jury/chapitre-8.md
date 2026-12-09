# Chapitre 8 : Bien tester : validation croisée contre validation dans le temps

15 fiches. Écrites et vérifiées contre le code par un agent en lecture seule, fusionnées par l’orchestratrice. Les corrections faites après coup sont dans [ecarts.md](ecarts.md), qui fait foi.

### Les mêmes modèles sous cinq façons de tester : les cinq schémas (croisée naïve, par objet, machine à remonter le temps, temps à rebours, extrapolation en durée)

*graphique principal* · identifiant `tester-cinq-schemas-expliques`

**En une phrase.** Cinq façons de partager les mêmes 1 839 lignes de données entre « ce que le modèle apprend » et « ce sur quoi on le juge », de la plus indulgente (hasard) à la plus exigeante (prédire des arcs plus longs que tout ce qu'il a vu).

**Ce qui est calculé.** Ici, un « modèle » ne prédit pas la position d'un astéroïde : il prédit l'ERREUR d'une prédiction d'orbite, à partir de la durée observée (L), de l'horizon (H) et de quelques compteurs. Une « cellule » est un triplet (objet, durée observée, classe d'horizon) avec l'erreur médiane réellement mesurée. Le score d'un schéma est l'écart absolu médian, en dex, entre l'erreur prédite et l'erreur vraie. Chaque schéma ne change que la façon de répartir les cellules entre apprentissage et test.

**Formule.**

`score(modèle, schéma) = médiane sur les cellules testées de | log10(erreur prédite) − log10(erreur vraie) |   (en dex ; facteur = 10^score)`

| Symbole | Sens |
|---|---|
| dex | unité logarithmique : 1 dex = un facteur 10 ; 0,3 dex ≈ facteur 2 ; 0,44 dex ≈ facteur 2,75 |
| cellule | (objet, durée observée L, classe d'horizon H) avec son erreur médiane vraie en ″ |
| L | durée de l'arc observé, en jours |
| H | horizon : combien de jours dans le futur on prédit |

**Pas à pas, avec nos valeurs.**

1. Les données : 1 839 cellules, 660 lignes (objet × durée), 179 objets (60 d'apprentissage de la loi, 20 de test, 99 de réplication), objets découverts du 01/06/2025 au 12/11/2025 environ.
2. 1. CROISÉE NAÏVE : on mélange les 1 839 cellules et on les répartit en 10 plis de 184 cellules environ (permutation numpy de graine 2026, pli = rang mod 10). Un même objet a des cellules dans l'apprentissage ET dans le test. 1 839 cellules testées. (pipeline/44:47-48)
3. 2. CROISÉE PAR OBJET : on mélange les 179 objets, 18 par pli (17 pour le dernier) ; toutes les cellules d'un objet vont du même côté. 1 839 cellules testées. (pipeline/44:50-51)
4. 3. MACHINE À REMONTER LE TEMPS : on classe les objets par date de découverte. À l'origine de quantile q = 0,3 ; 0,4 ; … ; 0,9 on apprend sur les objets découverts avant (53, 71, 89, 107, 125, 143 puis 161 objets) et on teste sur les 18 objets suivants. 126 objets, 1 526 cellules testées. (pipeline/44:53-58)
5. 4. TEMPS À REBOURS : même découpage mais en sens inverse : on apprend sur les objets les plus récents (53 à 161) et on teste sur les 18 précédents. 1 034 cellules testées. C'est le sens de la vraie réplication T11 (loi apprise sur septembre-novembre, testée sur juin-août). (pipeline/44:60-62)
6. 5. EXTRAPOLATION EN DURÉE : sur la partition par objet, on apprend seulement sur les cellules de durée L ≤ 2 jours des objets hors pli (886 à 926 cellules) et on teste sur les cellules de durée L ≥ 4 jours des objets du pli. 586 cellules testées (111 objets). Les durées entre 2 et 4 jours ne servent jamais (zone tampon). (pipeline/44:64-67)
7. 6. Je les ai tous rejoués sans écrire dans le dépôt : les 35 scores et les 5 nombres de cellules sont identiques à results/cross_contre_temps.json (écart nul au 1/10 000 près).

**Algorithme : Validation croisée à 10 plis (variantes naïve, par objet) et validation dans le temps (origine glissante).** Pour tester un modèle, on le règle sur une partie des données (l'apprentissage) et on l'évalue sur une autre partie qu'il n'a jamais vue (le test). La validation croisée répète l'opération 10 fois en changeant la partie test, puis regroupe les résultats. La façon de couper les données décide de ce que le test vérifie : couper au hasard vérifie « sait-il dire quelque chose d'un point voisin d'un point connu ? » ; couper par objet vérifie « sait-il traiter un objet jamais vu ? » ; couper dans le temps vérifie « tiendra-t-il demain ? ». (Les cinq schémas détaillés sont dans le pas à pas.)

*Pourquoi lui :* Le tournoi des lois jugeait en croisée par objet (pipeline/41). pipeline/44 ajoute les trois coupes dans le temps et en durée pour vérifier que le classement ne change pas. Résultat : la croisée naïve aurait désigné le gradient boosting à tort ; une règle est ajoutée au projet : un candidat ne gagne un tournoi que s'il gagne aussi dans le temps et en extrapolation de durée (docs/cross-contre-temps.md).

| Alternative | Résultat | Pourquoi écartée |
|---|---|---|
| Un seul découpage apprentissage / test | non utilisé | une seule coupe, dépend du hasard du tirage |
| Bootstrap hors sac | non utilisé | mêle les objets comme la croisée naïve |

*Référence :* Stone, M. (1974), « Cross-validatory choice and assessment of statistical predictions », Journal of the Royal Statistical Society B 36(2), 111-147 ; Bergmeir, C. et Benítez, J. M. (2012), « On the use of cross-validation for time series predictor evaluation », Information Sciences 191, 192-213 ; Roberts, D. R. et al. (2017), « Cross-validation strategies for data with temporal, spatial, hierarchical, or phylogenetic structure », Ecography 40(8), 913-929.

**Données.** source : results/loi_precision_apprentissage.json, loi_precision_test.json, loi_precision_replication.json (lues par pipeline/41:27-39), vérité = vraies mesures MPC futures de chaque objet ; combien : 1 839 cellules (objet × durée observée × classe d'horizon), 660 lignes objet × durée, 179 objets (60 apprentissage, 20 test, 99 réplication) ; periode : objets découverts entre le 01/06/2025 et le 12/11/2025 environ (jd 2460827,9 à 2460991,8 pour la date de découverte, results/cross_contre_temps.json) ; nettoyage : pipeline/41:31-35 : lignes sans cellule ou à arc nul écartées ; cellules à erreur médiane ou horizon nuls écartées ; la date de découverte (pipeline/44:21-25) est la première mesure de l'année de désignation (les mesures plus anciennes sont des retrouvailles sur archives)

**Preuve.**

- code : `pipeline/44_cross_contre_temps.py:28-38 — evalue : pour chaque pli, ajuste chaque modèle sur l'apprentissage, prédit le test, score = médiane |écart| en dex ; ne compte que les cellules testées`
- code : `pipeline/44_cross_contre_temps.py:41-67 — construction des cinq jeux de plis`
- code : `pipeline/44_cross_contre_temps.py:21-25 — date de découverte = première mesure de l'année de désignation (≥ jd 2460676,5 = 01/01/2025)`
- code : `pipeline/41_tournoi_lois.py:27-39 — lecture des cellules : y = log10(erreur médiane en ″), la = log10(arc), lh = log10(horizon), ln, ls, lm`
- code : `configs/cross_contre_temps.json:1-17 — graine 2026, 10 plis, origines 0,3 à 0,9, pas 0,1, durée courte ≤ 2 j, durée longue ≥ 4 j`
- test : `tests/test_configs.py::test_config_valide_et_sourcee[cross_contre_temps] et ::test_scripts_migres_lisent_leur_config[44_cross_contre_temps] — la config de pipeline/44 est valide et le script la lit`
- test : `tests/test_candidats.py::test_holm_et_bootstrap_objets — vérifie la correction de Holm et le bootstrap par objet utilisés par le tournoi (pas par pipeline/44)`
- test : `AUCUN test unitaire ne construit les plis de pipeline/44 ni ne vérifie la calibration de pipeline/45 : les chiffres sont prouvés par un rejeu complet de ma part (script : /private/tmp/claude-501/s/239419387922/scratchpad/labo-v4/rejeu44.py ; sans écriture dans le dépôt ; 35 écarts identiques au 1/10 000 près, 5 nombres de cellules identiques)`
- sceau : non scellé (exploratoire) : pipeline/44 et 45 ne figurent dans aucun préenregistrement (commit c490145, 18:02:43, sans tag ; config cross_contre_temps classée « sans scellé » dans tests/test_configs.py:314)
- rejouer : `make validation (Makefile:113-115) = .venv/bin/python -u pipeline/44_cross_contre_temps.py puis pipeline/45_calibration_dans_le_temps.py ; ÉCRASE results/cross_contre_temps.json et results/calibration_dans_le_temps.json ; le 45 relit des images ZTF du champ 520 (cache data/external/ztf)`
- résultat : `results/cross_contre_temps.json › schemas`

**Hypothèses.**

- Une cellule est l'unité d'évaluation, mais l'unité d'indépendance est l'objet : d'où les plis par objet.
- La date de découverte est la première mesure de l'année : une approximation de la date réelle de découverte.

**Limites.**

- Pas d'intervalle de confiance dans results/cross_contre_temps.json : un seul tirage de plis (graine 2026) par schéma.
- Aucune zone tampon entre apprentissage et test dans les schémas temporels (objets découverts juste avant et juste après l'origine partagent des conditions d'observation).
- Le schéma « temps » ne teste que le décile suivant l'origine (18 objets), pas tout le futur.
- Les 3 variables ln, ls, lm et la sont constantes sur une ligne (objet × durée) : elles identifient la ligne (voir la fiche sur la fuite).

**Questions du jury.**

- **Pourquoi cinq schémas et pas simplement « dans le temps » ?** Chacun sépare un facteur différent : le passage de la croisée naïve à la croisée par objet mesure la fuite due à l'identité de l'objet (GB : +0,0715 dex) ; du par-objet au temps, l'effet du changement d'époque (+0,0147) ; l'extrapolation teste l'usage réel (arc court connu, arc long à prédire). Les confondre ferait attribuer au temps ce qui vient de l'objet.
- **Le test « dans le temps » est-il un vrai test du futur ?** Il l'est pour les objets (apprendre avant, tester après), pas pour chaque cellule : les poses d'un même objet vont du même côté. Les erreurs vraies sont mesurées sur des mesures déjà archivées, pas sur des mesures qui n'existent pas encore : c'est une simulation du futur, pas le futur. Le seul vrai futur du projet est Apophis 2029.
- **Un seul tirage de plis (graine 2026) : les écarts sont-ils stables ?** Non vérifié. Les écarts entre modèles proches (moins de 0,03 dex) sont dans le bruit : pour le même 1 839 cellules, le tournoi des lois donne un IC bootstrap à 95 % de ±0,04 sur l'écart de chaque modèle (results/tournoi_lois.json). Seules les grandes différences (GB 0,355 → 0,968) sont solides.
- **Pourquoi 10 plis ?** Convention (configs/cross_contre_temps.json : plis = 10), non justifiée dans le dépôt ; elle donne 18 objets par pli, qui est aussi la taille du bloc d'évaluation des schémas temporels.

### Les mêmes modèles sous cinq façons de tester (graphique : loi v2 figée et gradient boosting)

*graphique principal* · identifiant `tester-graphique-cinq-schemas`

**En une phrase.** Deux courbes sur les cinq schémas : la loi v2 figée (bleu) reste à peu près plate, le gradient boosting (orange) part plus bas à gauche (en validation croisée naïve) puis monte et s'envole à droite (extrapolation en durée).

**Ce qui est calculé.** Pour chaque schéma (en abscisse) et chaque modèle, le score en dex converti en facteur (10^score, en ordonnée : de combien l'erreur annoncée se trompe, ×1 serait parfait). Le modèle nul est hors graphique (il se trompe de ×15 à ×508) et se lit dans le tableau.

**Formule.**

`ordonnée = 10^score ; score = médiane | log10(prédit) − log10(vrai) | sur les cellules testées`

| Symbole | Sens |
|---|---|
| score | écart absolu médian en dex |
| facteur | 10^score : écart typique entre l'erreur annoncée et l'erreur réelle |

**Pas à pas, avec nos valeurs.**

1. 1. Loi v2 figée : 0,4386 ; 0,4386 ; 0,4359 ; 0,4635 ; 0,3791 dex, soit ×2,75 ; ×2,75 ; ×2,73 ; ×2,91 ; ×2,39.
2. 2. Gradient boosting : 0,3552 ; 0,4267 ; 0,4414 ; 0,4372 ; 0,9676 dex, soit ×2,27 ; ×2,67 ; ×2,76 ; ×2,74 ; ×9,28.
3. 3. Naïve : le boosting a 0,0834 dex d'avance (0,4386 − 0,3552), soit ×1,21. Par objet : il garde 0,0119 d'avance (0,4267 contre 0,4386), ×2,67 contre ×2,75 : indiscernable.
4. 4. Extrapolation : v2 figée ×2,39 contre ×9,28 pour le boosting : il se trompe 3,9 fois plus (10^(0,9676 − 0,3791) = 3,88).
5. 5. Texte de la page : « le gradient boosting paraît le meilleur (×2,3) ; dans le temps il tombe à ×2,8, en extrapolation à ×9,3 ; la loi v2 figée reste entre ×2,4 et ×2,9 » : tous ces nombres sont retrouvés ci-dessus.

**Algorithme : Gradient boosting par arbres de décision à histogrammes (scikit-learn HistGradientBoostingRegressor).** On construit 300 petits arbres l'un après l'autre : chaque arbre corrige les erreurs de la somme des précédents. Un arbre découpe l'espace des variables par des seuils (par exemple « durée ≤ 2 jours ») et, dans chaque zone, prédit une valeur constante. La somme de 300 arbres reste une fonction en escalier : elle peut épouser des formes compliquées dans la plage vue à l'apprentissage, mais hors de cette plage elle reste constante, égale à la dernière marche.

*Pourquoi lui :* Choisi comme challenger d'apprentissage automatique du tournoi des lois (pipeline/41). Réglages fixes écrits dans configs/tournoi_lois.json : max_iter 300, learning_rate 0,05, max_leaf_nodes 15, min_samples_leaf 20, loss absolute_error (médiane), random_state 0, 5 variables : log10 de la durée (la), de l'horizon (lh), du nombre de nuits (ln), du nombre de stations (ls), du nombre de mesures (lm). Résultat : meilleur en croisée naïve (0,355) mais au niveau de la loi v2 par objet (0,427 contre 0,439) et très mauvais en extrapolation de durée (0,968). Les réglages n'ont pas été optimisés ; aucun autre jeu d'hyperparamètres n'est testé : non prouvé qu'un autre réglage n'extrapole pas mieux (un arbre ne le fera pas, voir fiche dédiée).

| Alternative | Résultat | Pourquoi écartée |
|---|---|---|
| Loi v2 figée (forme physique) | 0,439 par objet, 0,379 en extrapolation | n'est pas écartée : c'est la référence |
| Régression linéaire complète | 0,462 par objet, 0,557 en extrapolation | extrapole (droite) mais moins bien que la forme physique |

*Référence :* Friedman, J. H. (2001), « Greedy function approximation: a gradient boosting machine », Annals of Statistics 29(5), 1189-1232 ; implémentation HistGradientBoostingRegressor de scikit-learn (inspirée de LightGBM : Ke, G. et al., 2017, NeurIPS).

**Données.** source : results/loi_precision_apprentissage.json, loi_precision_test.json, loi_precision_replication.json (lues par pipeline/41:27-39), vérité = vraies mesures MPC futures de chaque objet ; combien : 1 839 cellules (objet × durée observée × classe d'horizon), 660 lignes objet × durée, 179 objets (60 apprentissage, 20 test, 99 réplication) ; periode : objets découverts entre le 01/06/2025 et le 12/11/2025 environ (jd 2460827,9 à 2460991,8 pour la date de découverte, results/cross_contre_temps.json) ; nettoyage : pipeline/41:31-35 : lignes sans cellule ou à arc nul écartées ; cellules à erreur médiane ou horizon nuls écartées ; la date de découverte (pipeline/44:21-25) est la première mesure de l'année de désignation (les mesures plus anciennes sont des retrouvailles sur archives)

**Preuve.**

- code : `index.html:1524-1543 — crossDonnees et drawCross : deux séries (v2 figée, boosting), ordonnée = fx(écart)`
- code : `index.html:1544-1562 — chTester : phrase de réponse et « À retenir »`
- code : `pipeline/44_cross_contre_temps.py:28-38 et :41-76 — calcul des scores`
- code : `pipeline/41_tournoi_lois.py:62-71 — v2_fige et gbm`
- test : `tests/test_configs.py::test_config_valide_et_sourcee[cross_contre_temps] et ::test_scripts_migres_lisent_leur_config[44_cross_contre_temps] — la config de pipeline/44 est valide et le script la lit`
- test : `tests/test_candidats.py::test_holm_et_bootstrap_objets — vérifie la correction de Holm et le bootstrap par objet utilisés par le tournoi (pas par pipeline/44)`
- test : `AUCUN test unitaire ne construit les plis de pipeline/44 ni ne vérifie la calibration de pipeline/45 : les chiffres sont prouvés par un rejeu complet de ma part (script : /private/tmp/claude-501/s/239419387922/scratchpad/labo-v4/rejeu44.py ; sans écriture dans le dépôt ; 35 écarts identiques au 1/10 000 près, 5 nombres de cellules identiques)`
- sceau : non scellé (exploratoire) : pipeline/44 et 45 ne figurent dans aucun préenregistrement (commit c490145, 18:02:43, sans tag ; config cross_contre_temps classée « sans scellé » dans tests/test_configs.py:314)
- rejouer : `make validation (Makefile:113-115) = .venv/bin/python -u pipeline/44_cross_contre_temps.py puis pipeline/45_calibration_dans_le_temps.py ; ÉCRASE results/cross_contre_temps.json et results/calibration_dans_le_temps.json ; le 45 relit des images ZTF du champ 520 (cache data/external/ztf)`
- résultat : `results/cross_contre_temps.json › schemas › modeles › ecart`

**Hypothèses.**

- Le facteur 10^score est une lecture « typique » (médiane) : la moitié des cellules se trompent davantage.

**Limites.**

- Pas de barre d'incertitude sur le graphique.
- Le graphique n'affiche que 2 des 7 modèles ; dans le schéma « temps », v2 + nuits + stations + mesures (0,4141) bat v2 figée (0,4359) et en « à rebours » le boosting (0,4372) bat v2 figée (0,4635). La loi v2 n'est la meilleure que dans le schéma « extrapolation ».
- L'axe est linéaire en dex mais étiqueté en facteur : l'espacement entre ×2 et ×3 n'est pas le même qu'entre ×8 et ×9.

**Questions du jury.**

- **Le titre dit « la loi v2 reste la meilleure dans le temps » : est-ce vrai ?** Pas exactement. Dans le schéma « dans le temps » le meilleur est v2 + nuits + stations + mesures (0,4141 contre 0,4359 pour v2 figée) ; à rebours, le boosting (0,4372 contre 0,4635). Ces écarts (≈ 0,02-0,03 dex) sont du même ordre que le bruit (IC ±0,04). La loi v2 est stable (0,436 à 0,464 sur quatre schémas) et meilleure en extrapolation, pas meilleure partout.
- **Le gradient boosting a-t-il été mal réglé ?** Les hyperparamètres ne sont pas optimisés (configs/tournoi_lois.json). Mais en croisée par objet il est déjà à égalité avec les modèles simples (0,427). L'effondrement en extrapolation tient à la nature d'un arbre, pas au réglage (fiche dédiée).
- **Un score de 0,44 dex (×2,75) est-il bon ?** C'est le niveau de la loi v2 : elle annonce l'erreur d'un objet à un facteur 2,75 près en typique. Le modèle nul fait ×15,6. Le cap « 70 % des cellules à un facteur 2 » du préenregistrement n'est pas atteint à la réplication (65,4 %, M22).

### Gradient boosting, croisée naïve (tuile : ×2,3 ; 0,355 dex · par objet ×2,7 · dans le temps ×2,8)

*tuile* · identifiant `tester-tuile-gb-croisee-naive`

**En une phrase.** En mélangeant les cellules au hasard, le gradient boosting a l'air excellent : il se trompe de ×2,3 ; dès qu'on le teste sur d'autres objets ou plus tard, il retombe à ×2,7 et ×2,8.

**Ce qui est calculé.** Le score du gradient boosting sous trois schémas, converti en facteur : 10^0,3552 = 2,27 ; 10^0,4267 = 2,67 ; 10^0,4414 = 2,76.

**Formule.**

`facteur = 10^écart`

| Symbole | Sens |
|---|---|
| écart | score en dex du schéma |

**Pas à pas, avec nos valeurs.**

1. 1. Naïve : 0,3552 dex → ×2,27 (affiché ×2,3).
2. 2. Par objet : 0,4267 → ×2,67 (×2,7).
3. 3. Dans le temps : 0,4414 → ×2,76 (×2,8).
4. 4. Écart naïve → par objet : 0,0715 dex ; par objet → temps : 0,0147 dex.

**Algorithme : Gradient boosting par arbres de décision à histogrammes (scikit-learn HistGradientBoostingRegressor).** On construit 300 petits arbres l'un après l'autre : chaque arbre corrige les erreurs de la somme des précédents. Un arbre découpe l'espace des variables par des seuils (par exemple « durée ≤ 2 jours ») et, dans chaque zone, prédit une valeur constante. La somme de 300 arbres reste une fonction en escalier : elle peut épouser des formes compliquées dans la plage vue à l'apprentissage, mais hors de cette plage elle reste constante, égale à la dernière marche.

*Pourquoi lui :* Choisi comme challenger d'apprentissage automatique du tournoi des lois (pipeline/41). Réglages fixes écrits dans configs/tournoi_lois.json : max_iter 300, learning_rate 0,05, max_leaf_nodes 15, min_samples_leaf 20, loss absolute_error (médiane), random_state 0, 5 variables : log10 de la durée (la), de l'horizon (lh), du nombre de nuits (ln), du nombre de stations (ls), du nombre de mesures (lm). Résultat : meilleur en croisée naïve (0,355) mais au niveau de la loi v2 par objet (0,427 contre 0,439) et très mauvais en extrapolation de durée (0,968). Les réglages n'ont pas été optimisés ; aucun autre jeu d'hyperparamètres n'est testé : non prouvé qu'un autre réglage n'extrapole pas mieux (un arbre ne le fera pas, voir fiche dédiée).

| Alternative | Résultat | Pourquoi écartée |
|---|---|---|
| Loi v2 figée (forme physique) | 0,439 par objet, 0,379 en extrapolation | n'est pas écartée : c'est la référence |
| Régression linéaire complète | 0,462 par objet, 0,557 en extrapolation | extrapole (droite) mais moins bien que la forme physique |

*Référence :* Friedman, J. H. (2001), « Greedy function approximation: a gradient boosting machine », Annals of Statistics 29(5), 1189-1232 ; implémentation HistGradientBoostingRegressor de scikit-learn (inspirée de LightGBM : Ke, G. et al., 2017, NeurIPS).

**Données.** source : results/loi_precision_apprentissage.json, loi_precision_test.json, loi_precision_replication.json (lues par pipeline/41:27-39), vérité = vraies mesures MPC futures de chaque objet ; combien : 1 839 cellules (objet × durée observée × classe d'horizon), 660 lignes objet × durée, 179 objets (60 apprentissage, 20 test, 99 réplication) ; periode : objets découverts entre le 01/06/2025 et le 12/11/2025 environ (jd 2460827,9 à 2460991,8 pour la date de découverte, results/cross_contre_temps.json) ; nettoyage : pipeline/41:31-35 : lignes sans cellule ou à arc nul écartées ; cellules à erreur médiane ou horizon nuls écartées ; la date de découverte (pipeline/44:21-25) est la première mesure de l'année de désignation (les mesures plus anciennes sont des retrouvailles sur archives)

**Preuve.**

- code : `index.html:1116 — tuile ; pipeline/44_cross_contre_temps.py:47-58`
- code : `pipeline/41_tournoi_lois.py:68-71 — gbm : HistGradientBoostingRegressor(**gbm, loss='absolute_error', random_state=0)`
- test : `tests/test_configs.py::test_config_valide_et_sourcee[cross_contre_temps] et ::test_scripts_migres_lisent_leur_config[44_cross_contre_temps] — la config de pipeline/44 est valide et le script la lit`
- test : `tests/test_candidats.py::test_holm_et_bootstrap_objets — vérifie la correction de Holm et le bootstrap par objet utilisés par le tournoi (pas par pipeline/44)`
- test : `AUCUN test unitaire ne construit les plis de pipeline/44 ni ne vérifie la calibration de pipeline/45 : les chiffres sont prouvés par un rejeu complet de ma part (script : /private/tmp/claude-501/s/239419387922/scratchpad/labo-v4/rejeu44.py ; sans écriture dans le dépôt ; 35 écarts identiques au 1/10 000 près, 5 nombres de cellules identiques)`
- sceau : non scellé (exploratoire) : pipeline/44 et 45 ne figurent dans aucun préenregistrement (commit c490145, 18:02:43, sans tag ; config cross_contre_temps classée « sans scellé » dans tests/test_configs.py:314)
- rejouer : `make validation (Makefile:113-115) = .venv/bin/python -u pipeline/44_cross_contre_temps.py puis pipeline/45_calibration_dans_le_temps.py ; ÉCRASE results/cross_contre_temps.json et results/calibration_dans_le_temps.json ; le 45 relit des images ZTF du champ 520 (cache data/external/ztf)`
- résultat : `results/cross_contre_temps.json › schemas › croisée naïve (cellules) › modèles › gradient boosting (5 variables) = 0,3552`

**Hypothèses.**

- Le score médian résume bien la qualité : choix de la médiane contre les queues.

**Limites.**

- Le boosting « paraît le meilleur » sous le schéma naïf seulement parce que 4 de ses 5 variables identifient la ligne (objet × durée) : ce n'est pas une généralisation.

**Questions du jury.**

- **Avez-vous reproduit 0,3552 ?** Oui : j'ai relancé le boosting avec les mêmes plis (graine 2026, permutation des cellules) : 0,3552 en naïve et 0,4267 par objet, identiques à results/cross_contre_temps.json.
- **Que se passe-t-il avec seulement 2 variables (durée et horizon) ?** Mon essai hors dépôt (script : /private/tmp/claude-501/s/239419387922/scratchpad/labo-v4/verif_gb.py) : 0,4132 en naïve et 0,4635 par objet : l'écart n'est plus que de 0,050 dex au lieu de 0,0715. Même la durée seule suffit à reconnaître une ligne (la durée en jours est un nombre presque unique par objet) : la fuite n'est donc pas seulement due aux compteurs ln, ls, lm.
- **Le boosting a-t-il un avantage réel quelque part ?** Seulement quand le test ressemble à l'apprentissage (croisée naïve). Dans les tests exigeants il ne bat pas les modèles simples : 0,4414 dans le temps, contre 0,4359 pour v2 figée.

### Avance perdue par le boosting (tuile : ×1,22 ; +0,086 dex ; loi v2 figée ×0,99)

*tuile* · identifiant `tester-tuile-avance-perdue`

**En une phrase.** De combien le gradient boosting empire quand on le teste dans le temps au lieu du hasard : +0,086 dex (×1,22), alors que la loi v2 figée, qui n'apprend rien dans les plis, ne bouge pas (×0,99).

**Ce qui est calculé.** Pour chaque modèle, écart « dans le temps » moins écart « croisée naïve », en dex, puis converti en facteur. C'est une mesure de la fuite : ce que le modèle croyait savoir en voyant le même objet des deux côtés.

**Formule.**

`fuite(m) = score_temps(m) − score_naïve(m) ;  ×10^fuite`

| Symbole | Sens |
|---|---|
| score_temps | écart du modèle m dans la machine à remonter le temps (1 526 cellules) |
| score_naïve | écart du modèle m en croisée naïve (1 839 cellules) |

**Pas à pas, avec nos valeurs.**

1. 1. Gradient boosting : 0,4414 − 0,3552 = +0,0862 dex → 10^0,0862 = ×1,22.
2. 2. Loi v2 figée : 0,4359 − 0,4386 = −0,0027 dex → ×0,994 (affiché ×0,99).
3. 3. Différence des différences : 0,0862 − (−0,0027) = 0,0889 dex : la part de l'avance du boosting due à la fuite est environ 0,089 dex (×1,23).
4. 4. Autres : régression linéaire +0,0142 ; v2 + nuits +0,0202 ; v2 + nuits + stations + mesures −0,0037 ; v2 réajustée −0,0053 ; modèle nul +0,0569 (hors graphique).

**Algorithme : Validation croisée à 10 plis (variantes naïve, par objet) et validation dans le temps (origine glissante).** Pour tester un modèle, on le règle sur une partie des données (l'apprentissage) et on l'évalue sur une autre partie qu'il n'a jamais vue (le test). La validation croisée répète l'opération 10 fois en changeant la partie test, puis regroupe les résultats. La façon de couper les données décide de ce que le test vérifie : couper au hasard vérifie « sait-il dire quelque chose d'un point voisin d'un point connu ? » ; couper par objet vérifie « sait-il traiter un objet jamais vu ? » ; couper dans le temps vérifie « tiendra-t-il demain ? ». (Les cinq schémas détaillés sont dans le pas à pas.)

*Pourquoi lui :* Le tournoi des lois jugeait en croisée par objet (pipeline/41). pipeline/44 ajoute les trois coupes dans le temps et en durée pour vérifier que le classement ne change pas. Résultat : la croisée naïve aurait désigné le gradient boosting à tort ; une règle est ajoutée au projet : un candidat ne gagne un tournoi que s'il gagne aussi dans le temps et en extrapolation de durée (docs/cross-contre-temps.md).

| Alternative | Résultat | Pourquoi écartée |
|---|---|---|
| Un seul découpage apprentissage / test | non utilisé | une seule coupe, dépend du hasard du tirage |
| Bootstrap hors sac | non utilisé | mêle les objets comme la croisée naïve |

*Référence :* Stone, M. (1974), « Cross-validatory choice and assessment of statistical predictions », Journal of the Royal Statistical Society B 36(2), 111-147 ; Bergmeir, C. et Benítez, J. M. (2012), « On the use of cross-validation for time series predictor evaluation », Information Sciences 191, 192-213 ; Roberts, D. R. et al. (2017), « Cross-validation strategies for data with temporal, spatial, hierarchical, or phylogenetic structure », Ecography 40(8), 913-929.

**Données.** source : results/loi_precision_apprentissage.json, loi_precision_test.json, loi_precision_replication.json (lues par pipeline/41:27-39), vérité = vraies mesures MPC futures de chaque objet ; combien : 1 839 cellules (objet × durée observée × classe d'horizon), 660 lignes objet × durée, 179 objets (60 apprentissage, 20 test, 99 réplication) ; periode : objets découverts entre le 01/06/2025 et le 12/11/2025 environ (jd 2460827,9 à 2460991,8 pour la date de découverte, results/cross_contre_temps.json) ; nettoyage : pipeline/41:31-35 : lignes sans cellule ou à arc nul écartées ; cellules à erreur médiane ou horizon nuls écartées ; la date de découverte (pipeline/44:21-25) est la première mesure de l'année de désignation (les mesures plus anciennes sont des retrouvailles sur archives)

**Preuve.**

- code : `index.html:1105 et :1117 — fuite = e(tp, m) − e(nv, m) ; tuile`
- code : `pipeline/44_cross_contre_temps.py:47-58`
- test : `tests/test_configs.py::test_config_valide_et_sourcee[cross_contre_temps] et ::test_scripts_migres_lisent_leur_config[44_cross_contre_temps] — la config de pipeline/44 est valide et le script la lit`
- test : `tests/test_candidats.py::test_holm_et_bootstrap_objets — vérifie la correction de Holm et le bootstrap par objet utilisés par le tournoi (pas par pipeline/44)`
- test : `AUCUN test unitaire ne construit les plis de pipeline/44 ni ne vérifie la calibration de pipeline/45 : les chiffres sont prouvés par un rejeu complet de ma part (script : /private/tmp/claude-501/s/239419387922/scratchpad/labo-v4/rejeu44.py ; sans écriture dans le dépôt ; 35 écarts identiques au 1/10 000 près, 5 nombres de cellules identiques)`
- sceau : non scellé (exploratoire) : pipeline/44 et 45 ne figurent dans aucun préenregistrement (commit c490145, 18:02:43, sans tag ; config cross_contre_temps classée « sans scellé » dans tests/test_configs.py:314)
- rejouer : `make validation (Makefile:113-115) = .venv/bin/python -u pipeline/44_cross_contre_temps.py puis pipeline/45_calibration_dans_le_temps.py ; ÉCRASE results/cross_contre_temps.json et results/calibration_dans_le_temps.json ; le 45 relit des images ZTF du champ 520 (cache data/external/ztf)`
- résultat : `results/cross_contre_temps.json › schemas`

**Hypothèses.**

- Les cellules jugées dans le temps ne sont pas plus difficiles que les autres : mesuré par la loi v2 figée (−0,0027 dex sur un sous-ensemble de 1 526 cellules).

**Limites.**

- Un seul tirage de plis : la fuite de 0,086 dex n'a pas d'intervalle de confiance.
- Les deux scores ne portent pas sur les mêmes cellules (1 839 contre 1 526) ; la loi v2 figée sert à contrôler cet effet.
- Le nom « avance perdue » suppose que l'avance naïve est de la fuite. Une partie peut être de l'apprentissage réel de l'époque.

**Questions du jury.**

- **Pourquoi la loi v2 figée sert-elle de référence ?** Parce que ses coefficients sont fixes : aucun pli ne peut lui apprendre quoi que ce soit, donc son score ne peut pas être gonflé par la façon de couper. Si son score change entre deux schémas, c'est que les cellules évaluées sont plus ou moins difficiles. Elle passe de 0,4386 à 0,4359 : les cellules du schéma temporel ne sont pas plus dures. Le modèle nul, lui, est réajusté à chaque pli (médiane par horizon) : son score change aussi parce que sa distribution d'apprentissage change (+0,0569 dex, biais +0,151).
- **La loi v2 figée n'a vraiment « rien appris de ces données » ?** C'est faux à la lettre. Ses coefficients ont été ajustés sur les 60 objets d'apprentissage (903 cellules), qui font partie des 179 objets (1 839 cellules) évalués : 49 % des cellules sont « vues ». Elle ne dépend pas des plis (aucune fuite à travers eux), mais elle est un peu favorisée sur ces objets : écart médian 0,4207 sur les 903 cellules d'apprentissage contre 0,4722 sur les 936 autres (mon calcul avec la même fonction ; par phase, results/tournoi_lois.json donne 0,4605 pour le test et 0,4853 pour la réplication), avec les réserves de composition.
- **Pourquoi pas le modèle nul comme référence ?** Parce qu'il apprend (une médiane par classe d'horizon) donc il est lui-même exposé à la dérive de la distribution : son biais vaut +0,151 dex dans le temps et −0,220 à rebours. Ce changement de signe selon le sens du temps ressemble à une dérive du niveau d'erreur entre les objets anciens et récents. L'explication du doc (« mélange d'horizons différent ») n'est pas testée.

### Loi v2 figée, extrapolation en durée (tuile : ×2,4 ; 0,379 dex · boosting ×9,3 · nul ×508)

*tuile* · identifiant `tester-tuile-v2-extrapolation`

**En une phrase.** Quand on apprend sur des arcs courts (≤ 2 jours) et qu'on prédit l'erreur d'arcs longs (≥ 4 jours), la loi v2 reste juste à un facteur 2,4 près, le gradient boosting se trompe de ×9,3 et le modèle nul de ×508.

**Ce qui est calculé.** Le score en dex des trois modèles sur les 586 cellules de longue durée, converti en facteur : 10^0,3791 = 2,39 ; 10^0,9676 = 9,28 ; 10^2,706 = 508.

**Formule.**

`facteur = 10^score ; score = médiane | log10(prédit) − log10(vrai) | sur les 586 cellules de durée L ≥ 4 j`

| Symbole | Sens |
|---|---|
| L | durée de l'arc observé, en jours |

**Pas à pas, avec nos valeurs.**

1. 1. Loi v2 figée : 0,3791 dex → ×2,39 (biais +0,0956 dex).
2. 2. Gradient boosting : 0,9676 dex → ×9,28 ; biais +0,9488 : il sur-estime l'erreur dans presque tous les cas.
3. 3. Modèle nul : 2,706 dex → ×508 ; biais +2,706 : il prédit des erreurs d'arcs courts pour des arcs longs.
4. 4. Rapport boosting / v2 : 10^(0,9676 − 0,3791) = 3,88.

**Algorithme : Gradient boosting par arbres de décision à histogrammes (scikit-learn HistGradientBoostingRegressor).** On construit 300 petits arbres l'un après l'autre : chaque arbre corrige les erreurs de la somme des précédents. Un arbre découpe l'espace des variables par des seuils (par exemple « durée ≤ 2 jours ») et, dans chaque zone, prédit une valeur constante. La somme de 300 arbres reste une fonction en escalier : elle peut épouser des formes compliquées dans la plage vue à l'apprentissage, mais hors de cette plage elle reste constante, égale à la dernière marche.

*Pourquoi lui :* Choisi comme challenger d'apprentissage automatique du tournoi des lois (pipeline/41). Réglages fixes écrits dans configs/tournoi_lois.json : max_iter 300, learning_rate 0,05, max_leaf_nodes 15, min_samples_leaf 20, loss absolute_error (médiane), random_state 0, 5 variables : log10 de la durée (la), de l'horizon (lh), du nombre de nuits (ln), du nombre de stations (ls), du nombre de mesures (lm). Résultat : meilleur en croisée naïve (0,355) mais au niveau de la loi v2 par objet (0,427 contre 0,439) et très mauvais en extrapolation de durée (0,968). Les réglages n'ont pas été optimisés ; aucun autre jeu d'hyperparamètres n'est testé : non prouvé qu'un autre réglage n'extrapole pas mieux (un arbre ne le fera pas, voir fiche dédiée).

| Alternative | Résultat | Pourquoi écartée |
|---|---|---|
| Loi v2 figée (forme physique) | 0,439 par objet, 0,379 en extrapolation | n'est pas écartée : c'est la référence |
| Régression linéaire complète | 0,462 par objet, 0,557 en extrapolation | extrapole (droite) mais moins bien que la forme physique |

*Référence :* Friedman, J. H. (2001), « Greedy function approximation: a gradient boosting machine », Annals of Statistics 29(5), 1189-1232 ; implémentation HistGradientBoostingRegressor de scikit-learn (inspirée de LightGBM : Ke, G. et al., 2017, NeurIPS).

**Données.** source : results/loi_precision_apprentissage.json, loi_precision_test.json, loi_precision_replication.json (lues par pipeline/41:27-39), vérité = vraies mesures MPC futures de chaque objet ; combien : 1 839 cellules (objet × durée observée × classe d'horizon), 660 lignes objet × durée, 179 objets (60 apprentissage, 20 test, 99 réplication) ; periode : objets découverts entre le 01/06/2025 et le 12/11/2025 environ (jd 2460827,9 à 2460991,8 pour la date de découverte, results/cross_contre_temps.json) ; nettoyage : pipeline/41:31-35 : lignes sans cellule ou à arc nul écartées ; cellules à erreur médiane ou horizon nuls écartées ; la date de découverte (pipeline/44:21-25) est la première mesure de l'année de désignation (les mesures plus anciennes sont des retrouvailles sur archives)

**Preuve.**

- code : `pipeline/44_cross_contre_temps.py:64-67 — extrapolation : apprentissage (autres plis) ∧ L ≤ 2 ; test (pli) ∧ L ≥ 4`
- code : `index.html:1118 — tuile`
- test : `tests/test_configs.py::test_config_valide_et_sourcee[cross_contre_temps] et ::test_scripts_migres_lisent_leur_config[44_cross_contre_temps] — la config de pipeline/44 est valide et le script la lit`
- test : `tests/test_candidats.py::test_holm_et_bootstrap_objets — vérifie la correction de Holm et le bootstrap par objet utilisés par le tournoi (pas par pipeline/44)`
- test : `AUCUN test unitaire ne construit les plis de pipeline/44 ni ne vérifie la calibration de pipeline/45 : les chiffres sont prouvés par un rejeu complet de ma part (script : /private/tmp/claude-501/s/239419387922/scratchpad/labo-v4/rejeu44.py ; sans écriture dans le dépôt ; 35 écarts identiques au 1/10 000 près, 5 nombres de cellules identiques)`
- sceau : non scellé (exploratoire) : pipeline/44 et 45 ne figurent dans aucun préenregistrement (commit c490145, 18:02:43, sans tag ; config cross_contre_temps classée « sans scellé » dans tests/test_configs.py:314)
- rejouer : `make validation (Makefile:113-115) = .venv/bin/python -u pipeline/44_cross_contre_temps.py puis pipeline/45_calibration_dans_le_temps.py ; ÉCRASE results/cross_contre_temps.json et results/calibration_dans_le_temps.json ; le 45 relit des images ZTF du champ 520 (cache data/external/ztf)`
- résultat : `results/cross_contre_temps.json › schemas › extrapolation en durée`

**Hypothèses.**

- Prédire l'erreur d'un arc long à partir d'arcs courts est le cas d'usage (« en production, on ne connaît un objet que sur un arc court »).

**Limites.**

- La loi v2 figée n'extrapole pas vraiment : ses coefficients ont été ajustés sur les 60 objets d'apprentissage, dont 319 cellules de durée L ≥ 4 j sont parmi les 586 cellules testées (54 %). Sur ces 319 cellules « vues » son écart est 0,3566 ; sur les 267 cellules jamais vues (test et réplication) 0,3953 (mon calcul, hors dépôt). Même sur ces dernières elle reste très loin devant le boosting (0,9676).
- 586 cellules, 111 objets ; pas d'IC.

**Questions du jury.**

- **La comparaison est-elle équitable pour la loi v2 figée ?** Non à 100 % : la v2 figée n'est pas réentraînée sur les arcs courts, donc elle ne subit pas la restriction des autres, et ses coefficients ont vu des arcs longs (319 des 586 cellules testées appartiennent aux objets sur lesquels elle a été ajustée). La comparaison honnête est la « v2 réajustée », apprise sur L ≤ 2 j : 0,5332 dex (×3,41), pire que la figée (0,3791). Lecture prudente : la même forme physique réapprise sur des arcs courts extrapole moins bien que ses coefficients scellés, appris sur des arcs variés ; mais elle reste meilleure que le boosting (0,9676).
- **Un facteur 508 pour le modèle nul est-il plausible ?** Oui : il prédit la médiane d'erreur par classe d'horizon apprise sur des arcs ≤ 2 jours, très élevée, pour des arcs ≥ 4 jours où l'erreur est bien plus petite ; son biais (+2,706) égale son score : il se trompe toujours dans le même sens.
- **Quelle est l'incertitude de 0,3791 ?** Non calculée dans pipeline/44. L'ordre de grandeur est celui de l'IC du tournoi (±0,04 dex pour 1 839 cellules) ; avec 586 cellules, plus large. La différence avec le boosting (0,59 dex) est bien au-dessus.

### Les sept modèles sous cinq schémas (tableau)

*tableau* · identifiant `tester-tableau-sept-modeles`

**En une phrase.** Le tableau complet : sept façons de prédire l'erreur d'une prédiction d'orbite, jugées sous cinq schémas de test ; en gras, le meilleur de chaque colonne.

**Ce qui est calculé.** Chaque case est l'écart absolu médian en dex (et son facteur ×) entre l'erreur annoncée et l'erreur réelle, sur les cellules testées du schéma ; sous le nom de chaque schéma, le nombre de cellules testées (1 839 ; 1 839 ; 1 526 ; 1 034 ; 586).

**Formule.**

`case(m, s) = médiane_{cellules testées} | f_m(L, H, …) − log10(erreur vraie) | ;  affichage : ×10^case et case en dex`

| Symbole | Sens |
|---|---|
| f_m | la prédiction (log10 de l'erreur) du modèle m |
| L, H | durée observée (jours) et horizon (jours) |

**Pas à pas, avec nos valeurs.**

1. Sept modèles, en notation log10 : nul = médiane de y dans la classe d'horizon (sinon médiane globale) ; v2 figée = formule scellée sans rien apprendre ; v2 réajustée = même forme, 4 coefficients refaits (moindres carrés robustes soft_l1, f_scale 0,3) ; v2 + nuits = + un coefficient sur log10(nuits) ; v2 + nuits + stations + mesures = + 3 coefficients ; régression linéaire = 7 coefficients sur [1, la, lh, ln, ls, lm, la·lh] ; gradient boosting = 300 arbres sur 5 variables.
2. Naïve : nul 1,1945 ; v2 figée 0,4386 ; v2 réajustée 0,4567 ; v2 + nuits 0,4269 ; v2 + n + s + m 0,4178 ; linéaire 0,4529 ; boosting 0,3552 (gras).
3. Par objet : 1,1938 ; 0,4386 ; 0,4575 ; 0,4287 ; 0,4215 (gras) ; 0,4623 ; 0,4267.
4. Dans le temps : 1,2514 ; 0,4359 ; 0,4514 ; 0,4471 ; 0,4141 (gras) ; 0,4671 ; 0,4414.
5. À rebours : 1,2164 ; 0,4635 ; 0,4778 ; 0,4608 ; 0,4604 ; 0,4814 ; 0,4372 (gras).
6. Extrapolation en durée : 2,7060 ; 0,3791 (gras) ; 0,5332 ; 0,4300 ; 0,4182 ; 0,5574 ; 0,9676.
7. Facteurs : 0,4386 dex = ×2,75 ; 0,3552 = ×2,27 ; 0,9676 = ×9,28 ; 1,1945 = ×15,6 ; 2,706 = ×508.

**Algorithme : Tournoi de sept modèles de la loi de précision, jugés par validation croisée et validation dans le temps.** Les mêmes sept modèles (du plus simple au plus flexible) sont ré-entraînés à chaque pli et notés avec la même mesure. On compare ainsi la qualité sous plusieurs règles du jeu.

*Pourquoi lui :* Le tournoi des lois (M23) montre qu'aucun modèle ne bat clairement la v2 figée par objet : meilleur candidat 0,418 (v2 + n + s + m) pour un gain de −0,008 à +0,054 dex (IC 95 %, non prouvé). Il fallait vérifier que ce classement tienne dans le temps.

| Alternative | Résultat | Pourquoi écartée |
|---|---|---|
| Modèle nul (médiane par horizon) | 1,19 à 2,71 dex | témoin : montre que la loi apprend quelque chose (×15 contre ×2,75) |
| Loi v2 figée (référence) | 0,379 à 0,464 | référence |
| Gradient boosting (5 variables) | 0,355 (naïve) à 0,968 (extrapolation) | voir les fiches dédiées |
| Régression linéaire complète | 0,453 à 0,557 | toujours derrière v2 figée par objet, sans gain |

*Référence :* Hastie, T., Tibshirani, R. et Friedman, J. (2009), The Elements of Statistical Learning, 2e éd., Springer, chap. 7 (choix de modèle et validation) ; Huber, P. J. (1981), Robust Statistics, Wiley (pertes robustes en général ; soft_l1 est la perte lisse de SciPy).

**Données.** source : results/loi_precision_apprentissage.json, loi_precision_test.json, loi_precision_replication.json (lues par pipeline/41:27-39), vérité = vraies mesures MPC futures de chaque objet ; combien : 1 839 cellules (objet × durée observée × classe d'horizon), 660 lignes objet × durée, 179 objets (60 apprentissage, 20 test, 99 réplication) ; periode : objets découverts entre le 01/06/2025 et le 12/11/2025 environ (jd 2460827,9 à 2460991,8 pour la date de découverte, results/cross_contre_temps.json) ; nettoyage : pipeline/41:31-35 : lignes sans cellule ou à arc nul écartées ; cellules à erreur médiane ou horizon nuls écartées ; la date de découverte (pipeline/44:21-25) est la première mesure de l'année de désignation (les mesures plus anciennes sont des retrouvailles sur archives)

**Preuve.**

- code : `pipeline/41_tournoi_lois.py:55-78 — candidats() : les sept modèles`
- code : `pipeline/41_tournoi_lois.py:42-44 — v2_forme : plafond log10(648 000) (180° en ″)`
- code : `pipeline/41_tournoi_lois.py:47-52 — ajuste_v2 : least_squares(loss='soft_l1', f_scale=0,3)`
- code : `index.html:1109-1110 — construction du tableau, gras = minimum de la colonne`
- test : `tests/test_configs.py::test_config_valide_et_sourcee[cross_contre_temps] et ::test_scripts_migres_lisent_leur_config[44_cross_contre_temps] — la config de pipeline/44 est valide et le script la lit`
- test : `tests/test_candidats.py::test_holm_et_bootstrap_objets — vérifie la correction de Holm et le bootstrap par objet utilisés par le tournoi (pas par pipeline/44)`
- test : `AUCUN test unitaire ne construit les plis de pipeline/44 ni ne vérifie la calibration de pipeline/45 : les chiffres sont prouvés par un rejeu complet de ma part (script : /private/tmp/claude-501/s/239419387922/scratchpad/labo-v4/rejeu44.py ; sans écriture dans le dépôt ; 35 écarts identiques au 1/10 000 près, 5 nombres de cellules identiques)`
- sceau : non scellé (exploratoire) : pipeline/44 et 45 ne figurent dans aucun préenregistrement (commit c490145, 18:02:43, sans tag ; config cross_contre_temps classée « sans scellé » dans tests/test_configs.py:314) La loi v2 figée est, elle, scellée (registry/loi_precision_v2_scellee_2026-12-09.json).
- rejouer : `make validation (Makefile:113-115) = .venv/bin/python -u pipeline/44_cross_contre_temps.py puis pipeline/45_calibration_dans_le_temps.py ; ÉCRASE results/cross_contre_temps.json et results/calibration_dans_le_temps.json ; le 45 relit des images ZTF du champ 520 (cache data/external/ztf)`
- résultat : `results/cross_contre_temps.json › schemas ; results/tournoi_lois.json (même 1 839 cellules, croisée par objet seule, avec IC)`

**Hypothèses.**

- Même cellules, mêmes plis pour tous les modèles : comparaison appariée par construction.
- Le score ne dépend pas de l'échelle de l'erreur car on travaille sur log10.

**Limites.**

- Pas d'intervalle de confiance : sous le tournoi des lois (même données), l'IC à 95 % d'un écart par objet est de ±0,04 dex ; deux cases à moins de 0,03 dex ne se distinguent pas.
- Le gras ne dit pas « significativement meilleur » : par objet, le gras (v2 + n + s + m, 0,4215) est à 0,0171 dex de la v2 figée (0,4386).
- Le modèle nul n'est pas comparable d'un schéma à l'autre : il est réajusté sur des sous-ensembles différents (biais +0,151 dans le temps, −0,220 à rebours).

**Questions du jury.**

- **Quel est le « meilleur » modèle d'après ce tableau ?** Cela dépend de la colonne : boosting en naïve (0,3552) et à rebours (0,4372), v2 + nuits + stations + mesures par objet (0,4215) et dans le temps (0,4141), v2 figée en extrapolation (0,3791). Hors naïve et hors extrapolation, tous les écarts sont inférieurs à 0,05 dex : indiscernables au vu des IC du tournoi. Le tableau ne désigne donc pas un vainqueur ; il montre que la v2 figée n'est jamais loin du meilleur : à moins de 0,027 dex dans les schémas par objet, temps et à rebours (0,0171 ; 0,0218 ; 0,0263), et première en extrapolation.
- **Pourquoi la v2 réajustée est-elle moins bonne que la v2 figée ?** Elle n'est réajustée que sur les cellules d'apprentissage de chaque pli, alors que la figée a été ajustée sur 60 objets choisis et 903 cellules. Avec la même forme et moins de données par pli, ses coefficients sont plus bruités ; en extrapolation elle est apprise sur des arcs courts et dérive (0,5332). C'est cohérent mais l'effet « figée a déjà vu 49 % des cellules » y contribue : non séparé.
- **Les 7 modèles ont-ils le même nombre de paramètres ?** Non : nul (une médiane par classe d'horizon), v2 figée 0, v2 réajustée 4, v2 + nuits 5, v2 + nuits + stations + mesures 7, linéaire 7, boosting plusieurs milliers de valeurs de feuilles. Aucun critère d'information (AIC/BIC) n'est utilisé : le test hors échantillon tient lieu de pénalisation.

### Ce que la croisée naïve cache (graphique en barres)

*pour aller plus loin* · identifiant `tester-graphique-ce-que-la-croisee-cache`

**En une phrase.** Une barre par modèle : l'écart entre son score « dans le temps » et son score en croisée naïve, c'est-à-dire de combien la croisée naïve le flattait.

**Ce qui est calculé.** Pour chaque modèle autre que le nul, fuite = score_temps − score_naïve ; la barre est max(0, fuite), son libellé est le facteur ×10^fuite et la valeur en dex avec signe. La loi v2 figée en bleu, le boosting en orange.

**Formule.**

`barre(m) = max(0 ; score_temps(m) − score_naïve(m)) ; libellé = ×10^(score_temps − score_naïve)`

| Symbole | Sens |
|---|---|
| score_temps | écart dans la machine à remonter le temps |

**Pas à pas, avec nos valeurs.**

1. Boosting : +0,0862 dex, ×1,22 (barre la plus longue).
2. v2 + nuits : +0,0202, ×1,05. Régression linéaire : +0,0142, ×1,03.
3. v2 figée : −0,0027 (barre vide, ×0,99) ; v2 réajustée −0,0053 (×0,99) ; v2 + nuits + stations + mesures −0,0037 (×0,99).
4. Décomposition pour le boosting (mon calcul sur results/cross_contre_temps.json) : naïve → par objet = +0,0715 ; par objet → temps = +0,0147 ; total +0,0862.
5. Le modèle nul (+0,0569 ; ×1,14) est hors graphique : il est réajusté sur des horizons différents et son biais change de signe (+0,151 dans le temps).

**Algorithme : Validation croisée à 10 plis (variantes naïve, par objet) et validation dans le temps (origine glissante).** Pour tester un modèle, on le règle sur une partie des données (l'apprentissage) et on l'évalue sur une autre partie qu'il n'a jamais vue (le test). La validation croisée répète l'opération 10 fois en changeant la partie test, puis regroupe les résultats. La façon de couper les données décide de ce que le test vérifie : couper au hasard vérifie « sait-il dire quelque chose d'un point voisin d'un point connu ? » ; couper par objet vérifie « sait-il traiter un objet jamais vu ? » ; couper dans le temps vérifie « tiendra-t-il demain ? ». (Les cinq schémas détaillés sont dans le pas à pas.)

*Pourquoi lui :* Le tournoi des lois jugeait en croisée par objet (pipeline/41). pipeline/44 ajoute les trois coupes dans le temps et en durée pour vérifier que le classement ne change pas. Résultat : la croisée naïve aurait désigné le gradient boosting à tort ; une règle est ajoutée au projet : un candidat ne gagne un tournoi que s'il gagne aussi dans le temps et en extrapolation de durée (docs/cross-contre-temps.md).

| Alternative | Résultat | Pourquoi écartée |
|---|---|---|
| Un seul découpage apprentissage / test | non utilisé | une seule coupe, dépend du hasard du tirage |
| Bootstrap hors sac | non utilisé | mêle les objets comme la croisée naïve |

*Référence :* Stone, M. (1974), « Cross-validatory choice and assessment of statistical predictions », Journal of the Royal Statistical Society B 36(2), 111-147 ; Bergmeir, C. et Benítez, J. M. (2012), « On the use of cross-validation for time series predictor evaluation », Information Sciences 191, 192-213 ; Roberts, D. R. et al. (2017), « Cross-validation strategies for data with temporal, spatial, hierarchical, or phylogenetic structure », Ecography 40(8), 913-929.

**Données.** source : results/loi_precision_apprentissage.json, loi_precision_test.json, loi_precision_replication.json (lues par pipeline/41:27-39), vérité = vraies mesures MPC futures de chaque objet ; combien : 1 839 cellules (objet × durée observée × classe d'horizon), 660 lignes objet × durée, 179 objets (60 apprentissage, 20 test, 99 réplication) ; periode : objets découverts entre le 01/06/2025 et le 12/11/2025 environ (jd 2460827,9 à 2460991,8 pour la date de découverte, results/cross_contre_temps.json) ; nettoyage : pipeline/41:31-35 : lignes sans cellule ou à arc nul écartées ; cellules à erreur médiane ou horizon nuls écartées ; la date de découverte (pipeline/44:21-25) est la première mesure de l'année de désignation (les mesures plus anciennes sont des retrouvailles sur archives)

**Preuve.**

- code : `index.html:1105 et :1111 — fuite(m) = e(tp, m) − e(nv, m) ; barres des modèles non nuls`
- code : `pipeline/44_cross_contre_temps.py:47-58`
- test : `tests/test_configs.py::test_config_valide_et_sourcee[cross_contre_temps] et ::test_scripts_migres_lisent_leur_config[44_cross_contre_temps] — la config de pipeline/44 est valide et le script la lit`
- test : `tests/test_candidats.py::test_holm_et_bootstrap_objets — vérifie la correction de Holm et le bootstrap par objet utilisés par le tournoi (pas par pipeline/44)`
- test : `AUCUN test unitaire ne construit les plis de pipeline/44 ni ne vérifie la calibration de pipeline/45 : les chiffres sont prouvés par un rejeu complet de ma part (script : /private/tmp/claude-501/s/239419387922/scratchpad/labo-v4/rejeu44.py ; sans écriture dans le dépôt ; 35 écarts identiques au 1/10 000 près, 5 nombres de cellules identiques)`
- sceau : non scellé (exploratoire) : pipeline/44 et 45 ne figurent dans aucun préenregistrement (commit c490145, 18:02:43, sans tag ; config cross_contre_temps classée « sans scellé » dans tests/test_configs.py:314)
- rejouer : `make validation (Makefile:113-115) = .venv/bin/python -u pipeline/44_cross_contre_temps.py puis pipeline/45_calibration_dans_le_temps.py ; ÉCRASE results/cross_contre_temps.json et results/calibration_dans_le_temps.json ; le 45 relit des images ZTF du champ 520 (cache data/external/ztf)`
- résultat : `results/cross_contre_temps.json › schemas`

**Hypothèses.**

- La fuite est la part de l'avance naïve qui disparaît quand l'objet n'est plus des deux côtés : lecture standard.

**Limites.**

- Les barres ne portent pas d'IC.
- Une barre vide (−0,003) ne prouve pas l'absence de fuite : le modèle figé n'apprend pas, donc n'en a aucune par construction.
- Un score « dans le temps » plus bas peut venir aussi d'un sous-ensemble plus facile : la v2 figée est le contrôle.

**Questions du jury.**

- **Comment savoir que la perte du boosting est de la fuite et pas de la dérive temporelle ?** La décomposition aide : 0,0715 des 0,0862 dex apparaissent déjà entre la croisée naïve et la croisée par objet, où il n'y a aucune dérive temporelle (mêmes époques des deux côtés). Seuls 0,0147 dex s'ajoutent en passant au temps. Donc 83 % de la perte tient à l'identité de l'objet.
- **Vérifiez-vous le mécanisme ?** Oui, en partie (hors dépôt) : sur 660 lignes (objet × durée), les quatre variables (durée, nuits, stations, mesures) donnent 653 combinaisons distinctes : elles identifient presque chaque ligne. Et avec seulement 2 variables (durée et horizon) la perte naïve → objet est encore de 0,050 dex (0,4132 → 0,4635) : la durée en jours suffit presque à reconnaître la ligne.
- **Pourquoi une barre est-elle remise à zéro quand la fuite est négative ?** Choix de la page : max(0, fuite). La valeur signée est dans le libellé (−0,003 dex). Un modèle qui s'améliore dans le temps (−0,005) n'a pas de « fuite » à montrer.

### Ce que la croisée naïve cache : la fuite, et pourquoi la loi v2 figée sert de référence (pas le modèle nul)

*pour aller plus loin* · identifiant `tester-fuite-et-reference-v2-figee`

**En une phrase.** Il y a « fuite » quand le modèle a déjà vu, sous une autre forme, ce qu'on lui demande de deviner : ici le même objet des deux côtés du partage. Pour la mesurer on compare à un modèle qui ne peut pas fuir, la loi v2 figée.

**Ce qui est calculé.** On mesure la fuite d'un modèle par le surplus d'erreur quand on supprime la possibilité de voir le même objet (ou le même futur) : score_test_honnête − score_naïf. Un modèle sans paramètre appris dans les plis (la v2 figée) sert de baromètre : s'il change quand on change de schéma, c'est la difficulté des cellules testées ; le surplus du modèle flexible au-delà est la fuite.

**Formule.**

`fuite(m) = [score_temps(m) − score_naïf(m)] ;  fuite_nette(m) = fuite(m) − fuite(v2 figée)`

| Symbole | Sens |
|---|---|
| fuite_nette | la fuite corrigée de la difficulté des cellules ; pour le boosting : 0,0862 − (−0,0027) = 0,0889 dex |

**Pas à pas, avec nos valeurs.**

1. 1. Pourquoi ça fuit : une cellule est (objet, durée, classe d'horizon). Un objet a en moyenne 10 cellules (7 en médiane, 1 à 30) ; une ligne (objet × durée) 3 cellules (1 à 5). Les variables durée, nuits, stations et mesures sont les mêmes pour toutes les cellules d'une ligne : en croisée naïve le boosting retrouve les cellules sœurs dans l'apprentissage et interpole entre elles.
2. 2. Preuve de l'ordre de grandeur (mon calcul, hors dépôt) : 660 lignes, 653 empreintes distinctes (durée, nuits, stations, mesures) : 99 % des lignes sont uniques ; 104 lignes n'ont qu'une cellule : pour elles la fuite par cellule sœur de la même ligne n'existe pas.
3. 3. Mesure : boosting 0,3552 (naïve) → 0,4267 (par objet) → 0,4414 (temps). La v2 figée ne bouge pas : 0,4386 → 0,4386 → 0,4359. L'écart de la v2 (−0,0027) dit que les cellules du schéma temporel ne sont pas plus dures.
4. 4. Pourquoi pas le modèle nul comme référence : il apprend, donc il peut fuir aussi (médiane par classe d'horizon) ; surtout son biais change de signe selon le sens du temps (+0,151 en avançant, −0,220 à rebours), signe d'une dérive du niveau d'erreur entre objets anciens et récents. Son score varie de +0,0569 dex entre naïve et temps, soit un effet de distribution, pas de fuite.
5. 5. Réserve : la v2 figée n'a pas « rien appris de ces données » : elle a été ajustée sur les 60 objets d'apprentissage, soit 903 des 1 839 cellules évaluées (49 %). Sur ces 903 cellules son score est 0,4207, sur les 936 autres 0,4722 (mon calcul). Elle ne dépend pas des plis (donc aucune fuite à travers eux) mais elle est un peu avantagée sur la moitié des cellules : l'avantage absolu de la v2 sur les autres modèles peut être surestimé, jusqu'à environ 0,05 dex (écart entre phases, confondu avec la difficulté propre de chaque phase) ; la comparaison naïf → temps est peu touchée.

**Algorithme : Validation croisée à 10 plis (variantes naïve, par objet) et validation dans le temps (origine glissante).** Pour tester un modèle, on le règle sur une partie des données (l'apprentissage) et on l'évalue sur une autre partie qu'il n'a jamais vue (le test). La validation croisée répète l'opération 10 fois en changeant la partie test, puis regroupe les résultats. La façon de couper les données décide de ce que le test vérifie : couper au hasard vérifie « sait-il dire quelque chose d'un point voisin d'un point connu ? » ; couper par objet vérifie « sait-il traiter un objet jamais vu ? » ; couper dans le temps vérifie « tiendra-t-il demain ? ». (Les cinq schémas détaillés sont dans le pas à pas.)

*Pourquoi lui :* Le tournoi des lois jugeait en croisée par objet (pipeline/41). pipeline/44 ajoute les trois coupes dans le temps et en durée pour vérifier que le classement ne change pas. Résultat : la croisée naïve aurait désigné le gradient boosting à tort ; une règle est ajoutée au projet : un candidat ne gagne un tournoi que s'il gagne aussi dans le temps et en extrapolation de durée (docs/cross-contre-temps.md).

| Alternative | Résultat | Pourquoi écartée |
|---|---|---|
| Un seul découpage apprentissage / test | non utilisé | une seule coupe, dépend du hasard du tirage |
| Bootstrap hors sac | non utilisé | mêle les objets comme la croisée naïve |

*Référence :* Stone, M. (1974), « Cross-validatory choice and assessment of statistical predictions », Journal of the Royal Statistical Society B 36(2), 111-147 ; Bergmeir, C. et Benítez, J. M. (2012), « On the use of cross-validation for time series predictor evaluation », Information Sciences 191, 192-213 ; Roberts, D. R. et al. (2017), « Cross-validation strategies for data with temporal, spatial, hierarchical, or phylogenetic structure », Ecography 40(8), 913-929.

**Données.** source : results/loi_precision_apprentissage.json, loi_precision_test.json, loi_precision_replication.json (lues par pipeline/41:27-39), vérité = vraies mesures MPC futures de chaque objet ; combien : 1 839 cellules (objet × durée observée × classe d'horizon), 660 lignes objet × durée, 179 objets (60 apprentissage, 20 test, 99 réplication) ; periode : objets découverts entre le 01/06/2025 et le 12/11/2025 environ (jd 2460827,9 à 2460991,8 pour la date de découverte, results/cross_contre_temps.json) ; nettoyage : pipeline/41:31-35 : lignes sans cellule ou à arc nul écartées ; cellules à erreur médiane ou horizon nuls écartées ; la date de découverte (pipeline/44:21-25) est la première mesure de l'année de désignation (les mesures plus anciennes sont des retrouvailles sur archives)

**Preuve.**

- code : `pipeline/41_tournoi_lois.py:27-39 — lignes() : la, ln, ls, lm sont calculés par ligne (objet × L_nom), copiés dans chaque cellule`
- code : `pipeline/41_tournoi_lois.py:62-63 — v2_fige : coefficients de registry/loi_precision_v2_scellee, aucun apprentissage`
- code : `pipeline/41_tournoi_lois.py:68-71 — gbm : les 5 variables`
- code : `registry/loi_precision_v2_scellee_2026-12-09.json « objet » : « ajustée sur les 60 objets d'apprentissage SEULS »`
- code : `docs/cross-contre-temps.md:62-66 — « La référence est la loi v2 figée : elle n'a rien appris de ces données et ne peut donc pas fuir »`
- test : `tests/test_configs.py::test_config_valide_et_sourcee[cross_contre_temps] et ::test_scripts_migres_lisent_leur_config[44_cross_contre_temps] — la config de pipeline/44 est valide et le script la lit`
- test : `tests/test_candidats.py::test_holm_et_bootstrap_objets — vérifie la correction de Holm et le bootstrap par objet utilisés par le tournoi (pas par pipeline/44)`
- test : `AUCUN test unitaire ne construit les plis de pipeline/44 ni ne vérifie la calibration de pipeline/45 : les chiffres sont prouvés par un rejeu complet de ma part (script : /private/tmp/claude-501/s/239419387922/scratchpad/labo-v4/rejeu44.py ; sans écriture dans le dépôt ; 35 écarts identiques au 1/10 000 près, 5 nombres de cellules identiques)`
- sceau : non scellé (exploratoire) : pipeline/44 et 45 ne figurent dans aucun préenregistrement (commit c490145, 18:02:43, sans tag ; config cross_contre_temps classée « sans scellé » dans tests/test_configs.py:314)
- rejouer : `make validation (Makefile:113-115) = .venv/bin/python -u pipeline/44_cross_contre_temps.py puis pipeline/45_calibration_dans_le_temps.py ; ÉCRASE results/cross_contre_temps.json et results/calibration_dans_le_temps.json ; le 45 relit des images ZTF du champ 520 (cache data/external/ztf) ; vérifications de ma part : décompte des empreintes de lignes et score de la v2 par phase (script : /private/tmp/claude-501/s/239419387922/scratchpad/labo-v4/verif_ch8.py, hors dépôt)`
- résultat : `results/cross_contre_temps.json ; results/tournoi_lois.json › ecart_median_par_phase`

**Hypothèses.**

- La v2 figée est un étalon fixe : un étalon qui change selon le schéma signale un changement de difficulté. Vrai à condition que ses coefficients ne soient pas eux-mêmes corrélés au schéma : ce n'est pas tout à fait le cas (49 % des cellules en commun avec son apprentissage).

**Limites.**

- La fuite nette (0,089 dex) est une valeur ponctuelle, sans IC.
- L'écart entre l'effet « identité de l'objet » (0,0715) et « époque » (0,0147) suppose que l'ordre des coupes est neutre : la coupe par objet change aussi le nombre de cellules d'apprentissage.

**Questions du jury.**

- **La phrase « elle n'a rien appris de ces données » est-elle exacte ?** Non, c'est la phrase du doc (docs/cross-contre-temps.md:58 et :62) mais le registre dit que la v2 a été ajustée sur 60 objets d'apprentissage, qui sont dans les 179. La bonne phrase : « elle ne dépend d'aucun pli ». Conséquence : 49 % des cellules sont « vues » et le score absolu de la v2 est favorisé, d'environ 0,05 dex entre phases (0,4207 contre 0,4722). La mesure de fuite (différences entre schémas) reste valable car la v2 est constante.
- **Le modèle nul serait-il une meilleure référence ?** Non : il se réajuste à chaque pli et mesure de la dérive, pas de la fuite. Son score augmente de 0,0569 dex entre naïve et temps alors que son biais passe à +0,151 (à rebours −0,220). L'explication du doc (« le mélange d'horizons diffère ») n'est pas testée ; la dérive est une explication compatible. Non prouvé.
- **Qu'est-ce qui prouve que c'est de la fuite et pas un vrai apprentissage de la loi ?** Trois indices : 1) la perte apparaît dès la croisée par objet (+0,0715 dex), qui supprime l'objet mais pas l'époque ; 2) les modèles simples (v2 figée, réajustée) n'en subissent aucune ; 3) en extrapolation de durée il s'effondre (0,9676). Mais aucun test contrôlé ne retire les variables-empreintes : mon essai à 2 variables laisse 0,050 dex de fuite, preuve que la durée seule suffit.
- **Cela invalide-t-il le tournoi des lois ?** Non : il jugeait en croisée par objet, déjà exempte de cette fuite. Les conclusions (« aucun modèle ne bat la v2 », M23) tiennent. Un tournoi en croisée naïve aurait désigné le boosting à tort.

### Extrapolation vers des arcs plus longs (graphique en barres)

*pour aller plus loin* · identifiant `tester-graphique-extrapolation-arcs-longs`

**En une phrase.** On apprend sur des arcs de 2 jours au plus et on juge sur des arcs de 4 jours et plus : la loi v2 figée reste juste (×2,4), le boosting se trompe de ×9,3, le modèle nul de ×508.

**Ce qui est calculé.** Une barre par modèle : score dans le schéma « extrapolation en durée » (586 cellules), en dex et en facteur, avec la mention « meilleur » pour la v2 figée.

**Formule.**

`barre(m) = score_extrapolation(m) ; libellé ×10^score`

| Symbole | Sens |
|---|---|
| extrapolation | apprentissage L ≤ 2 j sur les objets hors pli, test L ≥ 4 j sur les objets du pli |

**Pas à pas, avec nos valeurs.**

1. 1. v2 figée 0,3791 (×2,4) ; v2 + nuits + stations + mesures 0,4182 ; v2 + nuits 0,4300 ; v2 réajustée 0,5332 ; linéaire 0,5574 ; boosting 0,9676 (×9,3) ; nul 2,706 (×508).
2. 2. Cellules d'apprentissage par pli : 886 à 926 ; cellules testées : 586.
3. 3. Biais (prédit moins vrai, médiane) : v2 figée +0,096 ; boosting +0,949 ; nul +2,706 : les deux derniers prédisent des erreurs trop grandes, comme si l'arc était encore court.

**Algorithme : Gradient boosting par arbres de décision à histogrammes (scikit-learn HistGradientBoostingRegressor).** On construit 300 petits arbres l'un après l'autre : chaque arbre corrige les erreurs de la somme des précédents. Un arbre découpe l'espace des variables par des seuils (par exemple « durée ≤ 2 jours ») et, dans chaque zone, prédit une valeur constante. La somme de 300 arbres reste une fonction en escalier : elle peut épouser des formes compliquées dans la plage vue à l'apprentissage, mais hors de cette plage elle reste constante, égale à la dernière marche.

*Pourquoi lui :* Choisi comme challenger d'apprentissage automatique du tournoi des lois (pipeline/41). Réglages fixes écrits dans configs/tournoi_lois.json : max_iter 300, learning_rate 0,05, max_leaf_nodes 15, min_samples_leaf 20, loss absolute_error (médiane), random_state 0, 5 variables : log10 de la durée (la), de l'horizon (lh), du nombre de nuits (ln), du nombre de stations (ls), du nombre de mesures (lm). Résultat : meilleur en croisée naïve (0,355) mais au niveau de la loi v2 par objet (0,427 contre 0,439) et très mauvais en extrapolation de durée (0,968). Les réglages n'ont pas été optimisés ; aucun autre jeu d'hyperparamètres n'est testé : non prouvé qu'un autre réglage n'extrapole pas mieux (un arbre ne le fera pas, voir fiche dédiée).

| Alternative | Résultat | Pourquoi écartée |
|---|---|---|
| Loi v2 figée (forme physique) | 0,439 par objet, 0,379 en extrapolation | n'est pas écartée : c'est la référence |
| Régression linéaire complète | 0,462 par objet, 0,557 en extrapolation | extrapole (droite) mais moins bien que la forme physique |

*Référence :* Friedman, J. H. (2001), « Greedy function approximation: a gradient boosting machine », Annals of Statistics 29(5), 1189-1232 ; implémentation HistGradientBoostingRegressor de scikit-learn (inspirée de LightGBM : Ke, G. et al., 2017, NeurIPS).

**Données.** source : results/loi_precision_apprentissage.json, loi_precision_test.json, loi_precision_replication.json (lues par pipeline/41:27-39), vérité = vraies mesures MPC futures de chaque objet ; combien : 1 839 cellules (objet × durée observée × classe d'horizon), 660 lignes objet × durée, 179 objets (60 apprentissage, 20 test, 99 réplication) ; periode : objets découverts entre le 01/06/2025 et le 12/11/2025 environ (jd 2460827,9 à 2460991,8 pour la date de découverte, results/cross_contre_temps.json) ; nettoyage : pipeline/41:31-35 : lignes sans cellule ou à arc nul écartées ; cellules à erreur médiane ou horizon nuls écartées ; la date de découverte (pipeline/44:21-25) est la première mesure de l'année de désignation (les mesures plus anciennes sont des retrouvailles sur archives)

**Preuve.**

- code : `pipeline/44_cross_contre_temps.py:64-67`
- code : `index.html:1112 et :1122 — barres et phrase « un arbre ne prolonge pas une tendance »`
- test : `tests/test_configs.py::test_config_valide_et_sourcee[cross_contre_temps] et ::test_scripts_migres_lisent_leur_config[44_cross_contre_temps] — la config de pipeline/44 est valide et le script la lit`
- test : `tests/test_candidats.py::test_holm_et_bootstrap_objets — vérifie la correction de Holm et le bootstrap par objet utilisés par le tournoi (pas par pipeline/44)`
- test : `AUCUN test unitaire ne construit les plis de pipeline/44 ni ne vérifie la calibration de pipeline/45 : les chiffres sont prouvés par un rejeu complet de ma part (script : /private/tmp/claude-501/s/239419387922/scratchpad/labo-v4/rejeu44.py ; sans écriture dans le dépôt ; 35 écarts identiques au 1/10 000 près, 5 nombres de cellules identiques)`
- sceau : non scellé (exploratoire) : pipeline/44 et 45 ne figurent dans aucun préenregistrement (commit c490145, 18:02:43, sans tag ; config cross_contre_temps classée « sans scellé » dans tests/test_configs.py:314)
- rejouer : `make validation (Makefile:113-115) = .venv/bin/python -u pipeline/44_cross_contre_temps.py puis pipeline/45_calibration_dans_le_temps.py ; ÉCRASE results/cross_contre_temps.json et results/calibration_dans_le_temps.json ; le 45 relit des images ZTF du champ 520 (cache data/external/ztf)`
- résultat : `results/cross_contre_temps.json › schemas › extrapolation en durée`

**Hypothèses.**

- L'usage réel est de prédire l'erreur d'un objet qu'on suivra plus longtemps : une extrapolation en durée.

**Limites.**

- La v2 figée n'est pas réentraînée sur des arcs courts et 319 des 586 cellules testées sont dans son propre apprentissage (voir la tuile) ; sur les 267 cellules jamais vues, 0,3953.
- Pas d'IC.

**Questions du jury.**

- **Qu'apprend-on de la comparaison avec la v2 réajustée (0,5332) ?** Que la forme physique à elle seule ne garantit pas l'extrapolation : réajustée sur des arcs courts, elle fait ×3,4. La force de la v2 figée vient de coefficients appris sur des durées variées.
- **La régression linéaire extrapole-t-elle ?** Oui : elle est linéaire sur les logarithmes, donc elle prolonge une loi de puissance. Mais sa pente est apprise sur des arcs ≤ 2 jours et elle n'a ni le plancher de bruit de la v2 (l'erreur ne descend pas sous ≈ 0,42″) ni les coefficients appris sur des arcs longs : 0,5574 dex (×3,6), moins mal que l'arbre, moins bien que la v2 figée.
- **Pourquoi une zone tampon entre 2 et 4 jours ?** Pour que l'extrapolation soit nette : aucune cellule de durée entre 2 et 4 jours n'est utilisée (241 cellules, soit 13 % des 1 839, ne servent ni à l'apprentissage ni au test : 116 + 43 + 82 par phase). Valeurs de configs/cross_contre_temps.json, non justifiées autrement.

### Extrapolation vers des arcs plus longs : « Un arbre ne prolonge pas une tendance hors de la plage apprise » (pourquoi un arbre de gradient boosting n'extrapole pas)

*pour aller plus loin* · identifiant `tester-pourquoi-un-arbre-n-extrapole-pas`

**En une phrase.** Un arbre de décision prédit une valeur fixe par case découpée sur les données d'apprentissage ; au-delà de la dernière case, il répète la dernière valeur au lieu de continuer la pente.

**Ce qui est calculé.** On observe l'effet : entraîné sur des arcs ≤ 2 jours, le boosting prédit pour des arcs ≥ 4 jours une erreur égale à celle d'un arc de 2 jours environ, donc trop grande ; son biais médian est de +0,949 dex, quasi égal à son écart (0,968).

**Formule.**

`arbre(x) = valeur de la feuille contenant x ; pour x > max(x_apprentissage) : arbre(x) = arbre(max) ; boosting(x) = Σ_t η · arbre_t(x) (donc aussi constant hors plage)`

| Symbole | Sens |
|---|---|
| η | taux d'apprentissage (0,05) |
| feuille | une case de l'espace des variables, délimitée par des seuils |

**Pas à pas, avec nos valeurs.**

1. 1. Données d'apprentissage : durées L ≤ 2 jours ; l'erreur vraie baisse comme L^−1,58 (loi v2) quand L augmente.
2. 2. Chaque arbre découpe par des seuils (« L ≤ 1,3 ? ») ; la dernière case est « L ≤ 2 » ou « L > seuil le plus grand vu » : tout L ≥ 4 tombe dans cette dernière case.
3. 3. La prédiction pour L ≥ 4 est donc celle de L ≈ 2 : trop élevée. La vraie erreur à L = 4 serait environ 2^1,58 = 3 fois plus basse (10^0,48 dex), et plus encore à L = 8, 16…
4. 4. Résultat mesuré : biais +0,949 dex, score 0,9676 (×9,3) ; la médiane de l'erreur vraie diminue avec L mais celle du boosting non.
5. 5. La loi v2 a une forme en puissance, donc elle continue la pente : 0,3791 (avec des coefficients appris sur des arcs variés). La régression linéaire sur les logarithmes continue aussi une loi de puissance, mais avec une pente apprise sur arcs courts : 0,5574.

**Algorithme : Gradient boosting par arbres de décision à histogrammes (scikit-learn HistGradientBoostingRegressor).** On construit 300 petits arbres l'un après l'autre : chaque arbre corrige les erreurs de la somme des précédents. Un arbre découpe l'espace des variables par des seuils (par exemple « durée ≤ 2 jours ») et, dans chaque zone, prédit une valeur constante. La somme de 300 arbres reste une fonction en escalier : elle peut épouser des formes compliquées dans la plage vue à l'apprentissage, mais hors de cette plage elle reste constante, égale à la dernière marche.

*Pourquoi lui :* Choisi comme challenger d'apprentissage automatique du tournoi des lois (pipeline/41). Réglages fixes écrits dans configs/tournoi_lois.json : max_iter 300, learning_rate 0,05, max_leaf_nodes 15, min_samples_leaf 20, loss absolute_error (médiane), random_state 0, 5 variables : log10 de la durée (la), de l'horizon (lh), du nombre de nuits (ln), du nombre de stations (ls), du nombre de mesures (lm). Résultat : meilleur en croisée naïve (0,355) mais au niveau de la loi v2 par objet (0,427 contre 0,439) et très mauvais en extrapolation de durée (0,968). Les réglages n'ont pas été optimisés ; aucun autre jeu d'hyperparamètres n'est testé : non prouvé qu'un autre réglage n'extrapole pas mieux (un arbre ne le fera pas, voir fiche dédiée).

| Alternative | Résultat | Pourquoi écartée |
|---|---|---|
| Loi v2 figée (forme physique) | 0,439 par objet, 0,379 en extrapolation | n'est pas écartée : c'est la référence |
| Régression linéaire complète | 0,462 par objet, 0,557 en extrapolation | extrapole (droite) mais moins bien que la forme physique |

*Référence :* Friedman, J. H. (2001), « Greedy function approximation: a gradient boosting machine », Annals of Statistics 29(5), 1189-1232 ; implémentation HistGradientBoostingRegressor de scikit-learn (inspirée de LightGBM : Ke, G. et al., 2017, NeurIPS).

**Données.** source : results/loi_precision_apprentissage.json, loi_precision_test.json, loi_precision_replication.json (lues par pipeline/41:27-39), vérité = vraies mesures MPC futures de chaque objet ; combien : 1 839 cellules (objet × durée observée × classe d'horizon), 660 lignes objet × durée, 179 objets (60 apprentissage, 20 test, 99 réplication) ; periode : objets découverts entre le 01/06/2025 et le 12/11/2025 environ (jd 2460827,9 à 2460991,8 pour la date de découverte, results/cross_contre_temps.json) ; nettoyage : pipeline/41:31-35 : lignes sans cellule ou à arc nul écartées ; cellules à erreur médiane ou horizon nuls écartées ; la date de découverte (pipeline/44:21-25) est la première mesure de l'année de désignation (les mesures plus anciennes sont des retrouvailles sur archives)

**Preuve.**

- code : `pipeline/41_tournoi_lois.py:68-71 — gbm : HistGradientBoostingRegressor, 5 variables`
- code : `pipeline/44_cross_contre_temps.py:64-67 — apprentissage L ≤ 2 j, test L ≥ 4 j`
- code : `results/cross_contre_temps.json › extrapolation en durée › gradient boosting : {ecart 0,9676 ; facteur_2 0,137 ; biais 0,9488}`
- test : `tests/test_configs.py::test_config_valide_et_sourcee[cross_contre_temps] et ::test_scripts_migres_lisent_leur_config[44_cross_contre_temps] — la config de pipeline/44 est valide et le script la lit`
- test : `tests/test_candidats.py::test_holm_et_bootstrap_objets — vérifie la correction de Holm et le bootstrap par objet utilisés par le tournoi (pas par pipeline/44)`
- test : `AUCUN test unitaire ne construit les plis de pipeline/44 ni ne vérifie la calibration de pipeline/45 : les chiffres sont prouvés par un rejeu complet de ma part (script : /private/tmp/claude-501/s/239419387922/scratchpad/labo-v4/rejeu44.py ; sans écriture dans le dépôt ; 35 écarts identiques au 1/10 000 près, 5 nombres de cellules identiques)`
- sceau : non scellé (exploratoire) : pipeline/44 et 45 ne figurent dans aucun préenregistrement (commit c490145, 18:02:43, sans tag ; config cross_contre_temps classée « sans scellé » dans tests/test_configs.py:314)
- rejouer : `make validation (Makefile:113-115) = .venv/bin/python -u pipeline/44_cross_contre_temps.py puis pipeline/45_calibration_dans_le_temps.py ; ÉCRASE results/cross_contre_temps.json et results/calibration_dans_le_temps.json ; le 45 relit des images ZTF du champ 520 (cache data/external/ztf)`
- résultat : `results/cross_contre_temps.json`

**Hypothèses.**

- Un arbre n'extrapole pas par construction : c'est une propriété connue des modèles à arbres, pas une particularité de nos données.

**Limites.**

- Je n'ai pas testé un boosting à feuilles linéaires (LightGBM linear_tree) ou un boosting sur le logarithme de la durée avec terme de pente : ils pourraient extrapoler un peu. Non essayé.
- Le biais +0,949 est une médiane ; il ne dit pas si le boosting plafonne exactement à la dernière valeur : ce n'est pas vérifié cellule par cellule.

**Questions du jury.**

- **Cet effondrement n'est-il pas simplement dû à un mauvais réglage ?** Non : aucun réglage d'hyperparamètres d'un arbre ne produit de pente hors plage. Un réglage plus fin (plus d'arbres, plus de feuilles) donnerait des marches plus fines mais le même plateau. Seul un autre type de modèle (linéaire, loi de puissance) prolonge une tendance.
- **Le boosting ne pourrait-il pas apprendre la tendance si on lui donne la variable en logarithme ?** Non : les arbres sont invariants aux transformations monotones des variables (log, racine). Ils ne regardent que l'ordre des valeurs. Le travail en log10 dans pipeline/41 ne change donc rien à leur extrapolation.
- **Que vaudrait le boosting en validation par objet sur des arcs de même plage ?** 0,4267 dex (croisée par objet) : au niveau des modèles simples. Le problème est donc l'extrapolation, pas le modèle en général.

### Calibration reprise d'une autre nuit (tuile : 0,054″ ; même pose 0,050″ ; brute 9,3″)

*tuile* · identifiant `tester-tuile-calibration-autre-nuit`

**En une phrase.** Si on garde la forme de la distorsion apprise une autre nuit et qu'on ne rajuste que 6 nombres sur la pose du jour, la calibration reste à 0,054″, presque aussi bonne que celle de la même pose (0,050″) ; reprise telle quelle, elle serait à 9,3″.

**Ce qui est calculé.** Médiane, sur 6 paires ordonnées de poses, de l'erreur de position des étoiles Gaia tenues à l'écart (validation croisée à 5 plis sur la pose cible) avec la distorsion de l'autre pose et une affine réajustée.

**Formule.**

`tuile = médiane_{paires (A→B)} [ médiane_étoiles_test de |ξη_pred − ξη_Gaia| ] avec ξη_pred = Affine_B( Polynôme_A(x, y) )`

| Symbole | Sens |
|---|---|
| Polynôme_A | polynôme de degré 3 appris sur les étoiles de la pose A |
| Affine_B | transformation à 6 paramètres réajustée sur 4/5 des étoiles de la pose B, évaluée sur 1/5 |

**Pas à pas, avec nos valeurs.**

1. 1. Degré 3, 6 valeurs : 0,0607 ; 0,0353 ; 0,0542 ; 0,0348 ; 0,0535 ; 0,0619 ; médiane = (0,0535 + 0,0542) / 2 = 0,05385″, affiché 0,054″.
2. 2. Même pose (3 valeurs) : 0,0498 ; 0,0545 ; 0,0333 → médiane 0,0498″ (0,050″).
3. 3. Brute (6 valeurs) : 7,81 ; 7,81 ; 9,28 ; 9,28 ; 10,45 ; 10,46 → médiane 9,2817″ (9,3″).
4. 4. Rapport brute / même pose : 9,28 / 0,0498 = 186 (le doc dit « cent fois pire »).

**Algorithme : Calibration astrométrique : polynôme 2D en moindres carrés (degré 3 = 20 paramètres) contre affine (6 paramètres).** On cherche la fonction qui transforme la position d'une étoile dans l'image (x, y en pixels) en sa position dans le ciel (ξ, η, un plan tangent au ciel). Un polynôme de degré 3 en x et y a 10 coefficients pour ξ et 10 pour η, soit 20 paramètres : il corrige à la fois le pointage et la distorsion des lentilles. Une transformation affine a 3 coefficients pour ξ et 3 pour η, soit 6 paramètres : elle ne sait que décaler, tourner, changer d'échelle et cisailler. On ajuste par moindres carrés, avec rejet itératif à 3 σ, sur des étoiles Gaia dont on connaît la position.

*Pourquoi lui :* Le polynôme de degré 3 est celui choisi par validation croisée dans la pose pour le champ de développement (docs/chaine-images.md) : 0,050″ contre 0,102″ pour l'affine seule. Pour une pose pauvre en étoiles, on peut garder la distorsion d'une autre pose et n'ajuster que l'affine (6 paramètres) : 0,054″, soit 92 % du gain.

| Alternative | Résultat | Pourquoi écartée |
|---|---|---|
| Polynôme de degré 2 (12 paramètres) | même pose 0,0503″ ; distorsion gardée 0,0551″ | pas de différence nette avec le degré 3 sur ce champ (0,0005″) |
| Affine seule (6 paramètres), témoin | 0,1024″ (degré 1 en validation croisée) | 2 fois plus d'erreur : la distorsion compte |
| WCS livré par ZTF | voir chapitre 6 (0,176″ de médiane en T12) | moins juste que notre régression |

*Référence :* Calabretta, M. R. et Greisen, E. W. (2002), « Representations of celestial coordinates in FITS », Astronomy & Astrophysics 395, 1077 (plan tangent) ; Gaia Collaboration (2023), Gaia DR3, Astronomy & Astrophysics 674, A1.

**Données.** source : images ZTF du champ de développement (champ 520, CCD 11, quadrant 4), étoiles Gaia DR3 propagées à la date de chaque pose (pipeline/45:21-28) ; combien : 3 poses : 19/12/2025 filtre zg (20251219524051), 21/12/2025 zg (20251221442778), 21/12/2025 zr (20251221505232) ; 6 paires ordonnées ; nombre d'étoiles par pose non conservé dans le résultat (non prouvé) ; periode : 19 et 21 décembre 2025 ; nettoyage : sources détectées à 4,5 σ, non saturées (< 0,8 × SATURATE), appariées à Gaia à 2″, isolées (second voisin à plus de 6″), Gaia G < 19 dans 0,75° ; calibration avec rejet itératif à 3 σ (images.py:129-138)

**Preuve.**

- code : `pipeline/45_calibration_dans_le_temps.py:40-48 — affine_sur : distorsion de cal gardée, 3 coefficients par axe ajustés par lstsq sur le masque d'apprentissage`
- code : `pipeline/45_calibration_dans_le_temps.py:61-67 — brute et distorsion gardée, pour chaque paire`
- code : `pipeline/45_calibration_dans_le_temps.py:31-37 — cv : 5 plis, médiane des distances sur étoiles tenues à l'écart`
- code : `index.html:1106-1107 et :1119 — médiane des lignes de degré 3 par schéma`
- test : `tests/test_configs.py::test_config_valide_et_sourcee[cross_contre_temps] et ::test_scripts_migres_lisent_leur_config[44_cross_contre_temps] — la config de pipeline/44 est valide et le script la lit`
- test : `tests/test_candidats.py::test_holm_et_bootstrap_objets — vérifie la correction de Holm et le bootstrap par objet utilisés par le tournoi (pas par pipeline/44)`
- test : `AUCUN test unitaire ne construit les plis de pipeline/44 ni ne vérifie la calibration de pipeline/45 : les chiffres sont prouvés par un rejeu complet de ma part (script : /private/tmp/claude-501/s/239419387922/scratchpad/labo-v4/rejeu44.py ; sans écriture dans le dépôt ; 35 écarts identiques au 1/10 000 près, 5 nombres de cellules identiques)`
- sceau : non scellé (exploratoire) : pipeline/44 et 45 ne figurent dans aucun préenregistrement (commit c490145, 18:02:43, sans tag ; config cross_contre_temps classée « sans scellé » dans tests/test_configs.py:314)
- rejouer : `make validation (Makefile:113-115) = .venv/bin/python -u pipeline/44_cross_contre_temps.py puis pipeline/45_calibration_dans_le_temps.py ; ÉCRASE results/cross_contre_temps.json et results/calibration_dans_le_temps.json ; le 45 relit des images ZTF du champ 520 (cache data/external/ztf)`
- résultat : `results/calibration_dans_le_temps.json (36 lignes)`

**Hypothèses.**

- Les étoiles Gaia isolées sont une vérité de position à 0,05″ près au moins : Gaia est bien plus précis (bien en dessous de 0,001″ pour G < 19, chiffre extérieur non vérifié ici).

**Limites.**

- 3 poses seulement, un champ, 2 nuits (19 et 21 décembre) et 2 filtres ; 6 valeurs ordonnées issues de 3 paires non indépendantes.
- Les étoiles de test de la pose B ont aussi servi à ajuster la distorsion sur la pose A (même champ) : fuite faible mais non contrôlée.
- Stabilité sur des mois ou après une intervention sur la caméra : non mesurée.

**Questions du jury.**

- **Avez-vous vérifié que l'écart 0,054 contre 0,050 est significatif ?** Non : les plages se recouvrent (0,035 à 0,062″ contre 0,033 à 0,055″) avec 3 poses. Ce que l'on peut dire : l'écart est petit devant les 0,102″ de l'affine seule. Aucune statistique n'est calculée.
- **Pourquoi un transfert « d'une nuit à l'autre » alors que 2 des 6 paires sont dans la même nuit ?** Les paires 21/12 zg ↔ 21/12 zr sont de la même nuit mais de filtre différent. La page parle d'« autre nuit » : à corriger (« autre pose »). La valeur brute de 9,28″ pour ces deux paires est justement la médiane du tableau : le pointage change même entre deux poses de la même nuit.
- **Que changerait ce résultat à la chaîne des pixels à l'orbite (chapitre 7) ?** Piste, non testée : dans la chaîne du chapitre 7, la calibration se fait sur des découpes de 15′ avec 43 à 108 étoiles et des degrés 1 ou 2 (aucun degré 3). La distorsion transférée pourrait aider les poses pauvres en étoiles ; ce n'est qu'une proposition de docs/cross-contre-temps.md.

### Calibration astrométrique : une nuit pour une autre (graphique en barres)

*pour aller plus loin* · identifiant `tester-graphique-calibration-une-nuit-pour-une-autre`

**En une phrase.** Quatre barres qui comparent l'erreur de position sur des étoiles Gaia selon qu'on calibre sur la même pose (0,050″), sur une autre pose en gardant la distorsion (0,054″), avec une simple affine (0,102″) ou en reprenant la calibration telle quelle (9,3″).

**Ce qui est calculé.** Pour chacune des quatre situations, la médiane (sur les poses ou les paires) de l'erreur médiane sur des étoiles tenues à l'écart, pour le polynôme de degré 3.

**Formule.**

`barre(s) = médiane_{poses ou paires} [ médiane_{étoiles tenues à l'écart} ‖ position prédite − position Gaia ‖ ]`

| Symbole | Sens |
|---|---|
| s | un des quatre schémas : même pose (croisée), distorsion gardée + affine réajustée, affine seule, transférée brute |

**Pas à pas, avec nos valeurs.**

1. 1. Même pose (validation croisée à 5 plis) : 0,0498″ (plage 0,033 à 0,055″ sur les 3 poses ; degré 2 : 0,0503″).
2. 2. Autre pose, distorsion gardée, seule l'affine réajustée : 0,0538″ (plage 0,035 à 0,062″ sur 6 paires ; degré 2 : 0,0551″).
3. 3. Témoin, affine seule (degré 1) : 0,1024″ (0,099 à 0,113″).
4. 4. Autre pose, calibration transférée telle quelle : 9,2817″ (7,81 à 10,46″).
5. 5. Part du gain de la distorsion récupérée : (0,1024 − 0,0538) / (0,1024 − 0,0498) = 0,0486 / 0,0526 = 92 %.
6. 6. Détail des paires, degré 3 (brute → distorsion gardée) : 19/12 zg → 21/12 zg 10,449″ → 0,0607″ ; 19/12 zg → 21/12 zr 7,810″ → 0,0353″ ; 21/12 zg → 19/12 zg 10,458″ → 0,0542″ ; 21/12 zg → 21/12 zr 9,283″ → 0,0348″ ; 21/12 zr → 19/12 zg 7,812″ → 0,0535″ ; 21/12 zr → 21/12 zg 9,280″ → 0,0619″.

**Algorithme : Calibration astrométrique : polynôme 2D en moindres carrés (degré 3 = 20 paramètres) contre affine (6 paramètres).** On cherche la fonction qui transforme la position d'une étoile dans l'image (x, y en pixels) en sa position dans le ciel (ξ, η, un plan tangent au ciel). Un polynôme de degré 3 en x et y a 10 coefficients pour ξ et 10 pour η, soit 20 paramètres : il corrige à la fois le pointage et la distorsion des lentilles. Une transformation affine a 3 coefficients pour ξ et 3 pour η, soit 6 paramètres : elle ne sait que décaler, tourner, changer d'échelle et cisailler. On ajuste par moindres carrés, avec rejet itératif à 3 σ, sur des étoiles Gaia dont on connaît la position.

*Pourquoi lui :* Le polynôme de degré 3 est celui choisi par validation croisée dans la pose pour le champ de développement (docs/chaine-images.md) : 0,050″ contre 0,102″ pour l'affine seule. Pour une pose pauvre en étoiles, on peut garder la distorsion d'une autre pose et n'ajuster que l'affine (6 paramètres) : 0,054″, soit 92 % du gain.

| Alternative | Résultat | Pourquoi écartée |
|---|---|---|
| Polynôme de degré 2 (12 paramètres) | même pose 0,0503″ ; distorsion gardée 0,0551″ | pas de différence nette avec le degré 3 sur ce champ (0,0005″) |
| Affine seule (6 paramètres), témoin | 0,1024″ (degré 1 en validation croisée) | 2 fois plus d'erreur : la distorsion compte |
| WCS livré par ZTF | voir chapitre 6 (0,176″ de médiane en T12) | moins juste que notre régression |

*Référence :* Calabretta, M. R. et Greisen, E. W. (2002), « Representations of celestial coordinates in FITS », Astronomy & Astrophysics 395, 1077 (plan tangent) ; Gaia Collaboration (2023), Gaia DR3, Astronomy & Astrophysics 674, A1.

**Données.** source : images ZTF du champ de développement (champ 520, CCD 11, quadrant 4), étoiles Gaia DR3 propagées à la date de chaque pose (pipeline/45:21-28) ; combien : 3 poses : 19/12/2025 filtre zg (20251219524051), 21/12/2025 zg (20251221442778), 21/12/2025 zr (20251221505232) ; 6 paires ordonnées ; nombre d'étoiles par pose non conservé dans le résultat (non prouvé) ; periode : 19 et 21 décembre 2025 ; nettoyage : sources détectées à 4,5 σ, non saturées (< 0,8 × SATURATE), appariées à Gaia à 2″, isolées (second voisin à plus de 6″), Gaia G < 19 dans 0,75° ; calibration avec rejet itératif à 3 σ (images.py:129-138)

**Preuve.**

- code : `pipeline/45_calibration_dans_le_temps.py:52-72 — boucle sur les poses et les degrés 2 et 3 : même pose (53-59), brute et distorsion gardée (60-67), témoin affine (68-72)`
- code : `src/trajectoires/images.py:124-138 — base polynomiale (u, v) = (x − 1540)/1540, degré d : (d+1)(d+2)/2 termes par axe ; ajuste_calibration avec rejet à 3 σ`
- code : `index.html:1123 — graphique en barres`
- test : `tests/test_configs.py::test_config_valide_et_sourcee[cross_contre_temps] et ::test_scripts_migres_lisent_leur_config[44_cross_contre_temps] — la config de pipeline/44 est valide et le script la lit`
- test : `tests/test_candidats.py::test_holm_et_bootstrap_objets — vérifie la correction de Holm et le bootstrap par objet utilisés par le tournoi (pas par pipeline/44)`
- test : `AUCUN test unitaire ne construit les plis de pipeline/44 ni ne vérifie la calibration de pipeline/45 : les chiffres sont prouvés par un rejeu complet de ma part (script : /private/tmp/claude-501/s/239419387922/scratchpad/labo-v4/rejeu44.py ; sans écriture dans le dépôt ; 35 écarts identiques au 1/10 000 près, 5 nombres de cellules identiques)`
- sceau : non scellé (exploratoire) : pipeline/44 et 45 ne figurent dans aucun préenregistrement (commit c490145, 18:02:43, sans tag ; config cross_contre_temps classée « sans scellé » dans tests/test_configs.py:314)
- rejouer : `make validation (Makefile:113-115) = .venv/bin/python -u pipeline/44_cross_contre_temps.py puis pipeline/45_calibration_dans_le_temps.py ; ÉCRASE results/cross_contre_temps.json et results/calibration_dans_le_temps.json ; le 45 relit des images ZTF du champ 520 (cache data/external/ztf)`
- résultat : `results/calibration_dans_le_temps.json`

**Hypothèses.**

- Gaia propagé aux dates des poses (mouvement propre, sans parallaxe) est la vérité.

**Limites.**

- Trois poses : « 6 paires » = 3 paires comptées deux fois.
- La médiane des 6 valeurs brutes est la valeur des deux paires de la même nuit (9,28″) : le libellé « autre nuit, transférée telle quelle » n'est pas exact.
- La part récupérée de 92 % est un rapport de médianes de 3 à 6 valeurs : pas d'intervalle.

**Questions du jury.**

- **Pourquoi le témoin « affine seule » est-il nécessaire ?** Pour savoir ce que vaut la distorsion : sans elle (6 paramètres) l'erreur est 0,102″ ; avec la distorsion de l'autre pose 0,054″ ; avec la sienne 0,050″. Sans le témoin on ne pourrait pas dire si le réajustement affine suffit à lui seul.
- **Le résultat est-il généralisable ?** Non prouvé : un champ, deux nuits rapprochées, 3 poses. Les auteurs le disent (limite 4 du doc). La stabilité de la distorsion sur des mois (température, remontage) n'est pas mesurée.
- **Les étoiles de validation sont-elles indépendantes de celles de l'apprentissage de la distorsion ?** Pas dans le cas « distorsion gardée » : la distorsion est ajustée sur toutes les étoiles de la pose A, et le champ est le même pour la pose B, donc les étoiles tenues à l'écart de B sont souvent les mêmes étoiles. Le polynôme de degré 3 (20 paramètres) ajusté sur des centaines d'étoiles ne les mémorise pas, mais l'effet n'est pas mesuré : un test propre exclurait ces étoiles de l'ajustement de A.

### Calibration astrométrique : « Le pointage change à chaque pose, la distorsion du télescope non » (pointage contre distorsion)

*pour aller plus loin* · identifiant `tester-pointage-contre-distorsion`

**En une phrase.** Deux choses déforment la correspondance pixels → ciel : où le télescope pointe (qui change un peu à chaque pose) et comment l'optique tord l'image (qui ne change pas) ; la seconde se réutilise, la première se refait à chaque fois.

**Ce qui est calculé.** On n'observe pas directement le pointage ni la distorsion : on les sépare par le calcul. Une transformation affine (6 paramètres : 2 translations, rotation, échelle, cisaillement) absorbe le pointage ; les termes d'ordre 2 et plus du polynôme absorbent la distorsion. Si garder les termes d'ordre ≥ 2 d'une autre pose et refaire l'affine rend l'erreur proche de celle de la même pose, c'est que la distorsion n'a pas changé.

**Formule.**

`(ξ, η) = Affine_pose( (x, y) )   [pointage, refait à chaque pose]   +   termes d'ordre ≥ 2 de (x, y)   [distorsion, gardée]  — séparation approchée ; en pratique : Affine_B ∘ Polynôme_A`

| Symbole | Sens |
|---|---|
| pointage | translation, rotation, échelle, cisaillement : où et comment le télescope est orienté pour cette pose |
| distorsion | déformation non linéaire de l'image par l'optique (courbure de champ, etc.) |

**Pas à pas, avec nos valeurs.**

1. 1. Si on ne change rien (calibration transférée brute), l'erreur monte à 9,28″ : environ 9 pixels, car le pointage a changé (translation et rotation).
2. 2. Si on refait seulement les 6 paramètres affines sur la pose cible, l'erreur retombe à 0,054″ : le reste de l'erreur était donc bien dans la partie affine (pointage).
3. 3. Ce que montre la valeur brute de 9,28″ pour 21/12 zg ↔ 21/12 zr : le pointage change même entre deux poses de la même nuit (changement de filtre).
4. 4. Si la distorsion changeait aussi, l'affine réajustée ne suffirait pas : l'erreur resterait proche de 0,10″ (celle de l'affine seule), ce qui n'est pas le cas : 0,054″.
5. 5. Conclusion (doc) : « la distorsion est stable d'une nuit à l'autre et d'un filtre à l'autre ». Preuve indirecte, par élimination.

**Algorithme : Calibration astrométrique : polynôme 2D en moindres carrés (degré 3 = 20 paramètres) contre affine (6 paramètres).** On cherche la fonction qui transforme la position d'une étoile dans l'image (x, y en pixels) en sa position dans le ciel (ξ, η, un plan tangent au ciel). Un polynôme de degré 3 en x et y a 10 coefficients pour ξ et 10 pour η, soit 20 paramètres : il corrige à la fois le pointage et la distorsion des lentilles. Une transformation affine a 3 coefficients pour ξ et 3 pour η, soit 6 paramètres : elle ne sait que décaler, tourner, changer d'échelle et cisailler. On ajuste par moindres carrés, avec rejet itératif à 3 σ, sur des étoiles Gaia dont on connaît la position.

*Pourquoi lui :* Le polynôme de degré 3 est celui choisi par validation croisée dans la pose pour le champ de développement (docs/chaine-images.md) : 0,050″ contre 0,102″ pour l'affine seule. Pour une pose pauvre en étoiles, on peut garder la distorsion d'une autre pose et n'ajuster que l'affine (6 paramètres) : 0,054″, soit 92 % du gain.

| Alternative | Résultat | Pourquoi écartée |
|---|---|---|
| Polynôme de degré 2 (12 paramètres) | même pose 0,0503″ ; distorsion gardée 0,0551″ | pas de différence nette avec le degré 3 sur ce champ (0,0005″) |
| Affine seule (6 paramètres), témoin | 0,1024″ (degré 1 en validation croisée) | 2 fois plus d'erreur : la distorsion compte |
| WCS livré par ZTF | voir chapitre 6 (0,176″ de médiane en T12) | moins juste que notre régression |

*Référence :* Calabretta, M. R. et Greisen, E. W. (2002), « Representations of celestial coordinates in FITS », Astronomy & Astrophysics 395, 1077 (plan tangent) ; Gaia Collaboration (2023), Gaia DR3, Astronomy & Astrophysics 674, A1.

**Données.** source : images ZTF du champ de développement (champ 520, CCD 11, quadrant 4), étoiles Gaia DR3 propagées à la date de chaque pose (pipeline/45:21-28) ; combien : 3 poses : 19/12/2025 filtre zg (20251219524051), 21/12/2025 zg (20251221442778), 21/12/2025 zr (20251221505232) ; 6 paires ordonnées ; nombre d'étoiles par pose non conservé dans le résultat (non prouvé) ; periode : 19 et 21 décembre 2025 ; nettoyage : sources détectées à 4,5 σ, non saturées (< 0,8 × SATURATE), appariées à Gaia à 2″, isolées (second voisin à plus de 6″), Gaia G < 19 dans 0,75° ; calibration avec rejet itératif à 3 σ (images.py:129-138)

**Preuve.**

- code : `pipeline/45_calibration_dans_le_temps.py:1-9 — commentaire : (b) mêle pointage et distorsion ; (c) distorsion apprise ailleurs + affine réajustée ; (d) témoin affine`
- code : `pipeline/45_calibration_dans_le_temps.py:40-48 — affine_sur`
- code : `docs/cross-contre-temps.md:99-110 — lecture`
- code : `src/trajectoires/images.py:124-126 — base polynomiale : le terme d'ordre 1 forme l'affine`
- test : `tests/test_configs.py::test_config_valide_et_sourcee[cross_contre_temps] et ::test_scripts_migres_lisent_leur_config[44_cross_contre_temps] — la config de pipeline/44 est valide et le script la lit`
- test : `tests/test_candidats.py::test_holm_et_bootstrap_objets — vérifie la correction de Holm et le bootstrap par objet utilisés par le tournoi (pas par pipeline/44)`
- test : `AUCUN test unitaire ne construit les plis de pipeline/44 ni ne vérifie la calibration de pipeline/45 : les chiffres sont prouvés par un rejeu complet de ma part (script : /private/tmp/claude-501/s/239419387922/scratchpad/labo-v4/rejeu44.py ; sans écriture dans le dépôt ; 35 écarts identiques au 1/10 000 près, 5 nombres de cellules identiques)`
- sceau : non scellé (exploratoire) : pipeline/44 et 45 ne figurent dans aucun préenregistrement (commit c490145, 18:02:43, sans tag ; config cross_contre_temps classée « sans scellé » dans tests/test_configs.py:314)
- rejouer : `make validation (Makefile:113-115) = .venv/bin/python -u pipeline/44_cross_contre_temps.py puis pipeline/45_calibration_dans_le_temps.py ; ÉCRASE results/cross_contre_temps.json et results/calibration_dans_le_temps.json ; le 45 relit des images ZTF du champ 520 (cache data/external/ztf)`
- résultat : `results/calibration_dans_le_temps.json`

**Hypothèses.**

- La séparation pointage / distorsion par « ordre 1 / ordres 2 et plus » est exacte pour un polynôme ; la distorsion réelle d'un télescope n'est pas rigoureusement polynomiale.

**Limites.**

- Je n'ai pas mesuré les paramètres du pointage (décalage en pixels, angle de rotation) : le texte du doc « translation, rotation et échelle changent à chaque fois » est une interprétation appuyée par l'erreur résiduelle, pas par une mesure directe.
- Trois poses, un champ.
- La composition Affine_B ∘ Polynôme_A est un modèle de pointage + distorsion appliqué dans le plan tangent ; une calibration complète refait les 20 paramètres.

**Questions du jury.**

- **Peut-on prouver qu'il s'agit du pointage et pas de dérive de l'optique ?** Par élimination : l'affine réajustée seule suffit à passer de 9,28″ à 0,054″, ce qui laisserait peu de place à autre chose qu'un décalage affine. Mais ni les décalages ni les rotations ne sont extraits du fichier : l'argument est indirect.
- **Pourquoi la même nuit, deux filtres, donne-t-elle 9,28″ ?** Parce que chaque exposition a son propre pointage ; le changement de filtre est aussi un changement d'optique (traversée du filtre). On ne peut pas séparer les deux causes avec 3 poses.
- **Quelle est la précision du résultat « la distorsion est stable » ?** 0,054″ contre 0,050″ : un écart de 0,004″ sur des plages de 0,03 à 0,06″, avec 3 poses. Compatible avec la stabilité, mais ne l'établit pas pour d'autres dates.

### Calibration astrométrique : l'affine à 6 paramètres contre le polynôme de degré 3 à 20 paramètres

*pour aller plus loin* · identifiant `tester-affine-6-contre-polynome-20`

**En une phrase.** Une calibration complète ajuste 20 nombres ; si on garde la distorsion d'une autre pose, il n'en reste que 6 à ajuster, ce qui demande bien moins d'étoiles : utile quand une pose est pauvre en étoiles (nuage, champ peu dense).

**Ce qui est calculé.** Le nombre de paramètres : degré d en deux dimensions : (d+1)(d+2)/2 coefficients par coordonnée, donc d = 3 → 10 par axe, 20 en tout ; d = 2 → 12 ; d = 1 (affine) → 3 par axe, 6 en tout. Les erreurs mesurées sont celles de la fiche précédente.

**Formule.**

`nombre de paramètres = 2 × (d+1)(d+2)/2 = (d+1)(d+2)  :  d = 1 → 6 ; d = 2 → 12 ; d = 3 → 20`

| Symbole | Sens |
|---|---|
| d | degré du polynôme en (x, y) |
| 2 | deux axes à calibrer : ξ et η |

**Pas à pas, avec nos valeurs.**

1. 1. Degré 3 : termes u^i v^j avec i + j ≤ 3 : 1, u, v, u², uv, v², u³, u²v, uv², v³ = 10 termes ; × 2 axes = 20.
2. 2. Affine (degré 1) : 1, u, v = 3 termes × 2 = 6.
3. 3. Il faut donc au moins 10 étoiles pour le degré 3 (une par coefficient d'un axe) ; la chaîne en exige 15 (pipeline/42:42). Pour l'affine, 3 suffisent en théorie.
4. 4. Erreur (degré 3) : calibration complète sur la même pose 0,0498″ avec 20 paramètres ; distorsion gardée + affine 0,0538″ avec 6 paramètres à ajuster ; affine seule 0,1024″.
5. 5. Dans la chaîne du chapitre 7 (découpes de 15′, 43 à 108 étoiles) le degré choisi par validation croisée est 1 ou 2, jamais 3 (11 poses en degré 1, 15 en degré 2).

**Algorithme : Calibration astrométrique : polynôme 2D en moindres carrés (degré 3 = 20 paramètres) contre affine (6 paramètres).** On cherche la fonction qui transforme la position d'une étoile dans l'image (x, y en pixels) en sa position dans le ciel (ξ, η, un plan tangent au ciel). Un polynôme de degré 3 en x et y a 10 coefficients pour ξ et 10 pour η, soit 20 paramètres : il corrige à la fois le pointage et la distorsion des lentilles. Une transformation affine a 3 coefficients pour ξ et 3 pour η, soit 6 paramètres : elle ne sait que décaler, tourner, changer d'échelle et cisailler. On ajuste par moindres carrés, avec rejet itératif à 3 σ, sur des étoiles Gaia dont on connaît la position.

*Pourquoi lui :* Le polynôme de degré 3 est celui choisi par validation croisée dans la pose pour le champ de développement (docs/chaine-images.md) : 0,050″ contre 0,102″ pour l'affine seule. Pour une pose pauvre en étoiles, on peut garder la distorsion d'une autre pose et n'ajuster que l'affine (6 paramètres) : 0,054″, soit 92 % du gain.

| Alternative | Résultat | Pourquoi écartée |
|---|---|---|
| Polynôme de degré 2 (12 paramètres) | même pose 0,0503″ ; distorsion gardée 0,0551″ | pas de différence nette avec le degré 3 sur ce champ (0,0005″) |
| Affine seule (6 paramètres), témoin | 0,1024″ (degré 1 en validation croisée) | 2 fois plus d'erreur : la distorsion compte |
| WCS livré par ZTF | voir chapitre 6 (0,176″ de médiane en T12) | moins juste que notre régression |

*Référence :* Calabretta, M. R. et Greisen, E. W. (2002), « Representations of celestial coordinates in FITS », Astronomy & Astrophysics 395, 1077 (plan tangent) ; Gaia Collaboration (2023), Gaia DR3, Astronomy & Astrophysics 674, A1.

**Données.** source : images ZTF du champ de développement (champ 520, CCD 11, quadrant 4), étoiles Gaia DR3 propagées à la date de chaque pose (pipeline/45:21-28) ; combien : 3 poses : 19/12/2025 filtre zg (20251219524051), 21/12/2025 zg (20251221442778), 21/12/2025 zr (20251221505232) ; 6 paires ordonnées ; nombre d'étoiles par pose non conservé dans le résultat (non prouvé) ; periode : 19 et 21 décembre 2025 ; nettoyage : sources détectées à 4,5 σ, non saturées (< 0,8 × SATURATE), appariées à Gaia à 2″, isolées (second voisin à plus de 6″), Gaia G < 19 dans 0,75° ; calibration avec rejet itératif à 3 σ (images.py:129-138)

**Preuve.**

- code : `src/trajectoires/images.py:124-126 — _base : u^i v^j, i + j ≤ deg`
- code : `pipeline/45_calibration_dans_le_temps.py:42-47 — A = [1, ξ_pred, η_pred] : 3 colonnes, deux lstsq = 6 paramètres`
- code : `pipeline/42_orbite_depuis_pixels.py:36-52 — degrés 1 et 2 choisis par validation croisée sur découpes de 15′`
- code : `configs/orbite_pixels.json:15-18 — degres_calibration [1, 2]`
- test : `tests/test_configs.py::test_config_valide_et_sourcee[cross_contre_temps] et ::test_scripts_migres_lisent_leur_config[44_cross_contre_temps] — la config de pipeline/44 est valide et le script la lit`
- test : `tests/test_candidats.py::test_holm_et_bootstrap_objets — vérifie la correction de Holm et le bootstrap par objet utilisés par le tournoi (pas par pipeline/44)`
- test : `AUCUN test unitaire ne construit les plis de pipeline/44 ni ne vérifie la calibration de pipeline/45 : les chiffres sont prouvés par un rejeu complet de ma part (script : /private/tmp/claude-501/s/239419387922/scratchpad/labo-v4/rejeu44.py ; sans écriture dans le dépôt ; 35 écarts identiques au 1/10 000 près, 5 nombres de cellules identiques)`
- sceau : non scellé (exploratoire) : pipeline/44 et 45 ne figurent dans aucun préenregistrement (commit c490145, 18:02:43, sans tag ; config cross_contre_temps classée « sans scellé » dans tests/test_configs.py:314)
- rejouer : `make validation (Makefile:113-115) = .venv/bin/python -u pipeline/44_cross_contre_temps.py puis pipeline/45_calibration_dans_le_temps.py ; ÉCRASE results/cross_contre_temps.json et results/calibration_dans_le_temps.json ; le 45 relit des images ZTF du champ 520 (cache data/external/ztf)`
- résultat : `results/calibration_dans_le_temps.json ; results/orbite_pixels.json › mesures[].degre`

**Hypothèses.**

- Moins de paramètres à ajuster = moins sensible au bruit avec peu d'étoiles : principe de parcimonie ; non testé sur des poses pauvres.

**Limites.**

- Le gain annoncé pour les poses pauvres en étoiles n'a pas été testé : toutes les poses de l'essai ont beaucoup d'étoiles.
- Non appliqué à la chaîne du chapitre 7 : c'est une piste (docs/cross-contre-temps.md, §2 point 3).

**Questions du jury.**

- **Pourquoi 6 paramètres plutôt que 20 aiderait-il ?** Parce qu'un ajustement à 20 paramètres sur 15 à 40 étoiles est bruité et peut sur-ajuster (et échoue en dessous de 10 étoiles), alors que 6 paramètres sur le même nombre d'étoiles sont mieux contraints. C'est un argument classique, non vérifié dans ce dépôt sur des poses pauvres.
- **Le degré 3 est-il vraiment utile ?** Peu sur ce champ : degré 2 0,0503″ contre degré 3 0,0498″ (même pose) ; la distorsion est donc déjà bien décrite à l'ordre 2. Le doc parle d'un degré 3 « choisi par validation croisée » mais l'écart est de 0,0005″.
- **L'affine du témoin (0,102″) et celle de la distorsion gardée (0,054″) ont-elles les mêmes 6 paramètres ?** Elles ont le même nombre, mais pas la même entrée : l'une prend les pixels (x, y), l'autre les coordonnées déjà corrigées de la distorsion de l'autre pose. C'est cette correction préalable qui divise l'erreur par presque 2.

### Tableau de tous nos tests : schéma de validation et risque de fuite (fiche transversale ; absent de la page actuelle, source docs/cross-contre-temps.md §3)

*tableau* · identifiant `transversal-tous-nos-tests-schema-et-fuite`

**En une phrase.** Pour chaque test du projet : ce qu'on cache au modèle avant de le juger, comment on partage les données, et quelle fuite (information du test qui glisse dans l'apprentissage) reste possible.

**Ce qui est calculé.** Rien n'est calculé : c'est un inventaire. Chaque ligne classe un test selon trois critères : ce qui est tenu à l'écart, le schéma de validation (hasard, objet, temps, durée, station, pose) et le risque de fuite. La colonne « ma vérification » dit ce que j'ai pu confronter aux fichiers du dépôt.

**Formule.**

`risque de fuite = (information partagée entre apprentissage et test) : identité de l'objet, de la pose, de la station, de l'époque ; nul si le test porte sur des mesures futures jamais utilisées`

| Symbole | Sens |
|---|---|
| fuite | le modèle a accès, sous une forme ou une autre, à ce qu'on lui demande de prédire |
| schéma | règle de partage entre apprentissage et test |

**Pas à pas, avec nos valeurs.**

1. 1. Apophis, fins d'arc (A7, A8, validation A à E) | tenu à l'écart : les observations après une coupure (2008, 2021) | schéma : temps, vrai futur | fuite (doc) : nulle | vérification : de données, oui ; mais A7 n'a aucun critère écrit d'avance et A8 est « appui faible : préenregistré mais conçu après l'échec de la validation croisée, avec un intervalle choisi en connaissant A2 » (docs/decouvertes.md) : risque de fuite de DÉCISION, non de données.
2. 2. Validation croisée par apparition (M11) | une apparition entière d'Apophis (A 2004-2008, B 2011-2015, C 2019-2021) | par époque | fuite : nulle ; mais le paramètre A2 devient non identifiable | vérification : registry/verdict_validation_croisee_2026-12-09.json, réfuté (préenregistré).
3. 3. O1, O1-bis (une nuit, à l'aveugle) | des objets jamais vus, une graine par cas | par objet | faible : objets disjoints, même période | vérification : plausible ; les itérations 4 et 5 ont été réglées sur des cas distincts (banc O3), non revérifié ici.
4. 4. T1, loi à l'aveugle | 20 objets de test | par objet, pas temporel | faible | vérification : le doc écrit « 20 objets tirés au hasard parmi 80 » ; le préenregistrement écrit « test = les 20 objets restants de data/raw/neo_recents.json » après les 60 déjà en cache : pas de tirage aléatoire écrit, requête d'origine non conservée, biais de survie (objets suivis ≥ 31 jours).
5. 5. T11, réplication de la loi | 99 objets neufs découverts AVANT ceux de l'apprentissage (juin-août contre septembre-novembre) | temps, à rebours | nul ; la dérive est mesurée | vérification : 65,4 % des cellules à un facteur 2 contre 70 % exigés, réfuté de peu (M22) ; le schéma « à rebours » de pipeline/44 retrouve la même direction (0,4635 contre 0,4386 dex).
6. 6. T2, honnêteté de l'ellipse | les observations futures de chaque objet | temps, dans chaque objet | nul | vérification : verdict H1 tenue, H2 réfutée (M21).
7. 7. T3, vérité indépendante | les stations partagées entre ajustement et vérité | par station | à contrôler : c'était l'objet du test | vérification : écarts de couverture de 1,3 et 3,9 points, critère tenu (M17).
8. 8. Tournoi des lois (M23, puis M27) | un objet entier par pli ; maintenant aussi temps et durée | par objet, temps, durée | la croisée naïve aurait fui de 0,0715 à 0,086 dex (le doc écrit 0,08) | vérification : rejeu de pipeline/44 identique ; la v2 figée n'est pas exempte de contact avec les données (49 % des cellules dans son apprentissage).
9. 9. Tournoi des orbites (T13, M26) | 15 objets d'apprentissage, les mêmes pour toutes les méthodes | par objet ; la prédiction porte sur le futur de chaque objet | faible | vérification : méthodes non apprises sauf la formelle gonflée dont le facteur est appris « hors objet » (docs/tournoi.md §3) ; objets d'apprentissage seulement : « rien ici n'est une confirmation à l'aveugle ».
10. 10. Tournoi des images, degré de calibration | des étoiles de la même pose | croisée dans la pose | modéré : même pose, mêmes conditions | vérification : 5 plis sur les étoiles d'une pose (pipeline/42:44-51 et 45:54-59).
11. 11. Calibration d'une nuit à l'autre (M27, pipeline/45) | la pose cible, étoiles tenues à l'écart (5 plis) pour l'affine | transfert dans le temps (3 poses) | modéré, non mesuré : la distorsion est ajustée sur les mêmes étoiles du même champ | vérification : non scellé ; 3 poses, un champ.
12. 12. T12, chaîne image | quadrants-nuits jamais vus, après le développement | temps et champ disjoints | faible | vérification : le doc écrit « 8 quadrants-nuits » mais le verdict dit « 6 quadrants-nuits sur 8, 14 poses : 2 quadrants sans résultat, téléchargement IRSA en échec (HTTP 408) » ; H2 tenue (0,087″ contre 0,176″), H1, H3, H4 réfutées.
13. 13. Des pixels à l'orbite, réplication T14 (M28, pipeline/43) | les positions Horizons après la fenêtre d'ajustement de 7 jours | temps, vrai futur | faible mais non nul : la détection de chaque pose n'est acceptée que si elle est à moins de 4″ de la position Horizons (pipeline/42:62) | vérification : le doc (cross-contre-temps.md) écrit encore « réplication préenregistrée en cours » : périmé, le verdict est rendu (tag verdict-orbite-pixels, 2 objets sur 10, non concluante).
14. 14. M25, premier essai sur Cindygraber (pipeline/42) | les poses après 7 jours | temps | faible | vérification : exploratoire, non scellé, un objet.

**Algorithme : Inventaire des schémas de validation et règle de conduite : « une validation croisée ne sert qu'à régler des hyperparamètres ; un test qui juge une prédiction se fait dans le temps ».** On classe chaque test selon la façon dont il sépare ce que le modèle sait de ce qu'on lui demande. La règle générale du projet : tout test qui juge une prédiction se fait dans le temps ; une validation croisée ne sert qu'à régler des hyperparamètres et, si elle le fait, elle tient à l'écart des groupes entiers (objet, pose, nuit).

*Pourquoi lui :* Mesuré : la croisée naïve donne au boosting 0,355 dex, contre 0,427 (par objet), 0,441 (temps) et 0,968 (extrapolation en durée). La règle est donc fondée sur un chiffre (+0,086 dex de fuite), pas seulement sur une convention.

| Alternative | Résultat | Pourquoi écartée |
|---|---|---|
| Tout juger en croisée naïve | désigne à tort le boosting (0,355 contre 0,439 pour la v2) | fuite par l'identité de l'objet |
| Tout juger dans le temps | règle retenue | n'est pas écarté : c'est la règle, avec extrapolation en durée |

*Référence :* Stone, M. (1974), « Cross-validatory choice and assessment of statistical predictions », Journal of the Royal Statistical Society B 36(2), 111-147 ; Bergmeir, C. et Benítez, J. M. (2012), « On the use of cross-validation for time series predictor evaluation », Information Sciences 191, 192-213 ; Roberts, D. R. et al. (2017), « Cross-validation strategies for data with temporal, spatial, hierarchical, or phylogenetic structure », Ecography 40(8), 913-929.

**Données.** source : docs/cross-contre-temps.md §3 ; docs/decouvertes.md ; registry/ ; results/ ; combien : 14 lignes (11 du doc, plus M11, M25 et la calibration) ; periode : 09/12/2026 (tous les verdicts datent du même jour) ; nettoyage : aucun : les lignes sont vérifiées une à une contre le registre ; les écarts sont signalés

**Preuve.**

- code : `docs/cross-contre-temps.md:111-129 — tableau d'origine et règle pour la suite`
- code : `pipeline/44_cross_contre_temps.py:41-67 — les cinq schémas rejoués`
- code : `registry/verdict_validation_croisee_2026-12-09.json, verdict_replication_loi, verdict_test_images, verdict_orbite_pixels — lignes confrontées`
- test : `tests/test_configs.py::test_config_valide_et_sourcee[cross_contre_temps] et ::test_scripts_migres_lisent_leur_config[44_cross_contre_temps] — la config de pipeline/44 est valide et le script la lit`
- test : `tests/test_candidats.py::test_holm_et_bootstrap_objets — vérifie la correction de Holm et le bootstrap par objet utilisés par le tournoi (pas par pipeline/44)`
- test : `AUCUN test unitaire ne construit les plis de pipeline/44 ni ne vérifie la calibration de pipeline/45 : les chiffres sont prouvés par un rejeu complet de ma part (script : /private/tmp/claude-501/s/239419387922/scratchpad/labo-v4/rejeu44.py ; sans écriture dans le dépôt ; 35 écarts identiques au 1/10 000 près, 5 nombres de cellules identiques)`
- test : `tests/test_gel.py::test_fichier_scelle[pipeline/42_orbite_depuis_pixels.py] (idem [pipeline/43_replication_orbite_pixels.py], [pipeline/46_reprise_orbite_pixels.py], [src/trajectoires/images.py], [src/trajectoires/initial.py]) — chaque script scellé garde l'empreinte écrite dans le registre`
- test : `tests/test_registre.py::test_empreinte[prereg_orbite_pixels_2026-12-09.json-…] (idem verdict, additif, résultat de reprise) — un fichier du registre ne se réécrit pas sans que le test casse`
- sceau : mixte : voir chaque ligne (T1, T2, T3, T11, T12, T14 scellés ; tournois, validation croisée contre temps, calibration d'une nuit à l'autre exploratoires)
- rejouer : `lecture du registre ; make validation pour les cinq schémas (Makefile:113-115)`
- résultat : `docs/cross-contre-temps.md §3 (version corrigée dans cette fiche)`

**Hypothèses.**

- Un test dans le temps sur des mesures archivées vaut un test du futur tant que les mesures n'ont pas servi à l'apprentissage : vrai pour A à E, T2, T14 ; moins pour les tournois.

**Limites.**

- Le risque de fuite de la colonne est celui écrit dans le doc, révisé ici seulement là où j'ai pu confronter aux fichiers.
- Les lignes 1 à 7 (tests antérieurs) n'ont pas été rejouées : j'ai lu leurs préenregistrements et verdicts, je ne les ai pas recalculés.
- Aucun test n'a été préenregistré avec un horodatage tiers.

**Questions du jury.**

- **Quel test reste le plus exposé à une fuite non mesurée ?** La calibration d'une nuit à l'autre (ligne 11) : la distorsion apprise sur la pose A a vu les mêmes étoiles que celles qui servent à juger la pose B ; l'effet n'est pas quantifié. Ensuite la v2 figée (ligne 8), partiellement ajustée sur les cellules qu'on lui fait évaluer (903 sur 1 839).
- **Pourquoi la croisée par objet ne suffit-elle pas pour juger une prédiction ?** Parce qu'elle mélange les époques : le modèle peut apprendre sur des objets récents pour juger des anciens (« à rebours »), ce qui n'est pas ce qu'on fait en production. Elle ne teste pas non plus l'extrapolation en durée. Pour le boosting, par objet donne 0,427 et en extrapolation 0,968.
- **Le tableau du doc est-il à jour ?** Pas entièrement : 1) T14 (pixels à l'orbite) y est « en cours » alors que le verdict est rendu ; 2) T12 y figure avec 8 quadrants-nuits alors que 6 ont été évalués ; 3) T1 y est « 20 objets tirés au hasard parmi 80 » alors que le préenregistrement parle des 20 restants ; 4) « la croisée naïve aurait fui de 0,08 dex » : 0,0715 (naïve → objet) à 0,086 (naïve → temps).
- **Que reste-t-il à faire pour un vrai test du futur ?** Les deux seuls tests sans fuite possible sont ceux qui attendent des mesures qui n'existent pas encore : le sceau Apophis 2029 (registry/apophis_2029_scelle.json, tag sceau-apophis-2029) et un tirage neuf préenregistré d'objets à découvrir. Un horodatage externe des sceaux (priorité 2 des questions ouvertes) est nécessaire pour que leur antériorité soit crédible.
