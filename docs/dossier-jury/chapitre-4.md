# Chapitre 4 : Plusieurs nuits : l’orbite se précise

11 fiches. Écrites et vérifiées contre le code par un agent en lecture seule, fusionnées par l’orchestratrice. Les corrections faites après coup sont dans [ecarts.md](ecarts.md), qui fait foi.

### Ajustement par moindres carrés, résidu et rms (explication de base, sous-jacente au graphique « Résidus au fil du temps » et aux quatre tuiles)

*explication demandée : absente de la page sous forme de bloc ; la page ne donne que les définitions au toucher « ajustement », « résidu » et « rms »* · identifiant `ch4-moindres-carres-residu-rms`

**En une phrase.** Ajuster, c'est choisir l'orbite qui s'écarte le moins possible de toutes les mesures ; le résidu est l'écart d'une mesure, et le rms est la taille typique de tous ces écarts.

**Ce qui est calculé.** On a des positions mesurées de l'astéroïde dans le ciel (deux nombres par mesure : ascension droite et déclinaison). Une orbite candidate, calculée avec la gravité du Soleil et des planètes, donne une position calculée pour chaque instant. Le résidu d'une mesure est « mesure moins calcul », en secondes d'arc. On cherche l'orbite qui rend la somme des carrés de tous les résidus la plus petite possible : c'est la méthode des moindres carrés. Le rms est la racine de la moyenne de ces carrés : une taille d'écart typique, dans la même unité que les mesures.

**Formule.**

`résidu = mesure − calcul ;  rms = √( Σ_i (rRA_i² + rDec_i²) / (2·n) ) ;  orbite retenue = celle qui minimise Σ_i (rRA_i² + rDec_i²)`

| Symbole | Sens |
|---|---|
| rRA_i | résidu en ascension droite de la mesure i, déjà multiplié par cos(déclinaison) pour être une vraie distance sur le ciel, en secondes d'arc |
| rDec_i | résidu en déclinaison de la mesure i, en secondes d'arc |
| n | nombre de mesures gardées ; chaque mesure donne deux nombres, d'où le 2·n |
| x | les 6 inconnues de l'orbite : position (3 nombres) et vitesse (3 nombres) à un instant de référence |

**Pas à pas, avec nos valeurs.**

1. Exemple réel, 2025 UV, ajustement sur 8 jours (labo.json › objets[0].ajustement.residus). Première mesure : résidu RA = −0,370″, Dec = −0,082″.
2. Écart total de cette mesure : √(0,370² + 0,082²) = √(0,1369 + 0,0067) = 0,379″.
3. Trois premières mesures (6 nombres) : somme des carrés = 0,370² + 0,082² + 0,324² + 0,189² + 0,380² + 0,125² = 0,4443 ; divisée par 6 = 0,0741 ; racine = 0,272″. Ce petit rms ne vaut que pour ces 3 mesures.
4. Les 24 mesures (48 nombres) : somme des carrés = 8,7469 ; divisée par 48 = 0,1822 ; racine = 0,4269″. La page affiche rms_final = 0,427″ (0,4268″ avant arrondi).
5. Pourquoi des carrés : un écart de 1″ pèse 4 fois plus qu'un écart de 0,5″, donc une mesure très fausse tire fort sur l'orbite. C'est aussi pourquoi on écarte les mesures aberrantes avant de conclure (fiche sur les corrections différentielles).
6. Cas le plus simple : avec un seul inconnu et des nombres x1, x2, …, la valeur qui minimise Σ(xi − m)² est la moyenne. L'orbite fait la même chose avec 6 inconnues à la place d'une.

**Algorithme : Moindres carrés non linéaires, par la méthode de Gauss-Newton (« corrections différentielles » en astronomie), avec rejet robuste des mesures aberrantes.** Il part d'une orbite approchée, mesure ses résidus, calcule de combien chaque mesure change quand on bouge chacune des 6 inconnues, puis résout un petit problème de moindres carrés pour trouver la correction. Il recommence jusqu'à ce que la correction devienne négligeable.

*Pourquoi lui :* C'est la méthode standard de détermination d'orbite et elle est rapide : sur les orbites à 24 h, Gauss suivi de corrections différentielles donne la plus petite région d'incertitude du tournoi des orbites (90″, couverture 96 %) en 1 s contre 124 s pour la grille (docs/decouvertes.md, M26 ; 15 objets, exploratoire). Sur des arcs de plusieurs jours elle atteint un rms de 0,23 à 0,52″ pour les 4 objets du chapitre.

| Alternative | Résultat | Pourquoi écartée |
|---|---|---|
| Grille adaptative sur la fibre (distance, vitesse radiale) | 124 s par objet à 24 h ; seule méthode qui ne s'effondre pas à 3 h (Gauss échoue pour 5 objets sur 15 à 3 h, docs/decouvertes.md M26) | gardée pour les arcs d'une nuit ; trop lente et inutile quand il y a plusieurs nuits |
| MCMC | choisi par la règle écrite avant le calcul pour la tâche A du tournoi, sans écart significatif avec la grille (M26) | coût de calcul sans gain mesuré pour l'ajustement à plusieurs nuits |
| Ligne de variations de Milani | testée dans le tournoi des orbites (docs/tournoi.md), pas de gagnant net | même raison : pas de gain net |

*Référence :* A. Milani et G. F. Gronchi, Theory of Orbit Determination, Cambridge University Press, 2010.

**Données.** source : Observations optiques brutes du Minor Planet Center (format 80 colonnes), téléchargées le 09/12/2026 ; éphémérides JPL DE440s pour la Terre, le Soleil et les planètes ; 5 objets listés dans configs/labo.json. ; combien : 5 géocroiseurs réels de 2025 (2025 UV, UQ4, SE4, RS5, SW). Ajustement sur les 8 premiers jours de chaque objet : 24, 28, 34, aucune (échec) et 95 mesures. Les cinq font partie des 60 objets d'apprentissage de la loi de précision (configs/loi_precision.json). ; periode : Premières mesures entre le 13/09/2025 et le 20/10/2025 (2025 RS5 le 13/09, SE4 le 21/09, SW le 17/09, UV le 16/10, UQ4 le 20/10). ; nettoyage : À la lecture (src/trajectoires/orbite.py:80-95) sont écartées les lignes de type satellite, radar, mobile (« roving ») et supprimée (colonne 15 dans « sSrRvVxX ») et les stations absentes de ObsCodes. Pour 2025 SW, 48 mesures « mobile » sur 338 sont écartées (labo.json, nettoyage). Pendant l'ajustement, un rejet robuste écarte encore les mesures dont l'écart dépasse 3 écarts typiques robustes (plancher 1″) : 0 mesure pour UV, UQ4 et SW, 1 pour SE4.

**Preuve.**

- code : `src/trajectoires/yarkovsky.py:34-48 — ajuste7 : corrections différentielles (7 trajectoires intégrées, jacobienne par différences finies, moindres carrés, rejet robuste à partir de l'itération 2).`
- code : `src/trajectoires/initial.py:39-62 — orbite_initiale : méthode de Gauss sur 3 mesures espacées, chaque racine est ajustée, on garde le rms le plus bas.`
- code : `pipeline/34_labo_donnees.py:156-171 — ajustement() : fenêtre de 8 jours, appel d'orbite_initiale, recalcul des résidus avec l'orbite finale et marquage des mesures gardées.`
- code : `src/trajectoires/orbite.py:122-137 — residus : écart observé moins calculé en ascension droite × cos(déclinaison) et en déclinaison, avec correction du temps de lumière.`
- test : `tests/test_initial.py::test_uf10_converge — l'orbite de départ par Gauss converge (rms < 1″) sur 2025 UF10 à 4 jours, cas où le départ précédent divergeait (marqué « lent », saute si les mesures de l'objet manquent).`
- test : `tests/test_gel.py::test_fichier_scelle[src/trajectoires/yarkovsky.py] — yarkovsky.py a l'empreinte scellée dans le registre.`
- test : `Aucun test unitaire de ajuste7 sur un cas à solution connue : non prouvé par test. Preuve de remplacement : rejeu de cette revue, rms retrouvés 0,4268 (UV), 0,2309 (UQ4), 0,5221 (SE4), 0,2571 (SW) contre 0,427, 0,231, 0,522, 0,257 dans labo.json.`
- sceau : non scellé (exploratoire) pour labo.json ; le code yarkovsky.py est scellé (sha256 13995d3c… dans registry/prereg_loi_precision_2026-12-09.json, tag git prereg-loi-precision)
- rejouer : `cd /Users/hugob/Dev/trajectoires && make labo   # = .venv/bin/python -u pipeline/34_labo_donnees.py > results/labo.log ; réécrit results/labo.json. Contrôle rapide d'un objet seul, sans rien écrire dans le dépôt : script de cette revue /private/tmp/claude-501/s/239419387922/scratchpad/labo-v4/w45/uv.py "2025 UV" (lancé avec .venv/bin/python).`
- résultat : `results/labo.json › objets[].ajustement (copie identique dans artifacts-pages/laboratoire/labo.json)`

**Hypothèses.**

- Les erreurs de mesure sont à peu près de même taille pour toutes les mesures (aucune pondération par station : ajuste7 donne le même poids à chaque mesure, yarkovsky.py:45). C'est une simplification raisonnable pour des mesures de 0,3 à 0,5″, fausse pour une station très mauvaise.
- Le modèle de forces (Soleil, 8 planètes, Pluton, Lune, relativité du Soleil) suffit à 0,4″ sur 8 jours ; la forme de Yarkovsky est ignorée (A2 = 0, libre_A2=False) : sur 8 jours son effet est négligeable devant le bruit, mais ce n'est pas mesuré pour ces 5 objets.
- L'orbite d'arrivée ne dépend pas de l'orbite de départ : on le vérifie en gardant le meilleur rms parmi toutes les racines de Gauss.

**Limites.**

- Un petit rms prouve que l'orbite colle aux mesures déjà vues, pas qu'elle prédira bien : l'erreur de prédiction est plus grande (voir chapitre 5 : même à 8 jours observés, 3″ à J+8 puis 32″ à J+36 pour 2025 UV).
- Six inconnues pour 48 nombres : peu de degrés de liberté quand il n'y a que 24 mesures ; le rms est un peu optimiste (il n'est pas corrigé des degrés de liberté, yarkovsky.py:46).
- Les erreurs de mesure sont groupées par station et par nuit (le signe des premiers résidus de UV est le même), donc le rms ne dit pas l'incertitude de l'orbite (voir fiche sandwich).

**Questions du jury.**

- **Pourquoi des moindres carrés et pas une médiane ou une autre norme ?** Les moindres carrés sont la norme standard en orbite et donnent une solution rapide et dérivable. Les mesures aberrantes sont traitées à part par un rejet à 3 écarts typiques robustes (yarkovsky.py:43), pas par la norme. Non prouvé : nous n'avons pas comparé avec une norme L1 ou un Huber sur ces 5 objets.
- **Le rms est-il corrigé du nombre de paramètres ?** Non. rms = √(Σr²/(2n)) (yarkovsky.py:46). Une version corrigée diviserait par (2n − 6) : pour UV, 48 → 42, soit un rms plus grand de 7 % (0,427 → 0,456″). L'estimateur corrigé existe dans candidats.py:126-132 (sigma_ajustement) mais n'est pas celui du chapitre 4.
- **Rejeter des mesures n'est-il pas tricher pour faire baisser le rms ?** Le rejet est écrit avant (3 × max(1″, 1,4826 × médiane)) et ne touche qu'une mesure sur les 181 des quatre ajustements réussis : celle de SE4 (7,2″ d'écart), qui fait passer le rms de 1,013″ à 0,522″. Le rms de SE4 serait donc doublé sans elle ; la page affiche bien « Résidus rejetés : 1 sur 34 ».
- **Le rms de 0,427″ est-il l'incertitude de la position prédite ?** Non. Il mesure l'écart sur des mesures utilisées pour ajuster. L'erreur de prédiction mesurée est bien supérieure (chapitre 5, loi v2) et l'incertitude annoncée par l'ajustement est elle-même trop optimiste (71,7 à 80,4 % de couverture à 95 % pour L = 4 à 16 j, registry/verdict_honnetete_2026-12-09.json).
- **Ce résultat se reproduit-il ?** Oui : cette revue a rejoué orbite_initiale sur les 4 objets ajustés et retrouvé le rms de labo.json à 0,001″ près. Les chaînes de 26_loi_precision.py (départ de la durée précédente) et de 34 (Gauss sur 3 mesures) convergent vers le même rms à 8 jours (0,427, 0,231, 0,522, 0,257).

### Corrections différentielles : ce que corrigent les itérations (explication de base, sous-jacente à « rms à chaque itération »)

*explication demandée : absente de la page ; la page définit seulement « itération » au toucher* · identifiant `ch4-corrections-differentielles-iterations`

**En une phrase.** À chaque tour (itération), l'ordinateur calcule de combien déplacer l'orbite pour que ses positions se rapprochent des mesures, puis il recommence jusqu'à ce que l'orbite ne bouge plus.

**Ce qui est calculé.** La position d'un astéroïde ne dépend pas de façon simple de ses 6 inconnues : il faut intégrer ses équations du mouvement. On ne peut donc pas résoudre d'un seul coup. On remplace le problème par un problème simple autour de l'orbite courante : on bouge chaque inconnue un tout petit peu, on voit de combien chaque position calculée change (c'est la jacobienne J), puis on résout par moindres carrés la correction dx telle que J·dx reproduise les résidus. On ajoute dx à l'orbite et on recommence : c'est une itération. À la fin, la correction est trop petite pour changer le rms.

**Formule.**

`J_k = [ C(x + D_k·e_k) − C(x) ] / D_k ;  dx = argmin ‖ J·dx − r ‖² ;  x ← x + dx ;  rejet : garder la mesure si √(rRA² + rDec²) < 3·max(1″, 1,4826·médiane)`

| Symbole | Sens |
|---|---|
| x | l'orbite : 6 nombres (position en UA, vitesse en UA par jour) à l'instant de référence t0 |
| C(x) | positions calculées (ascension droite et déclinaison) de toutes les mesures pour l'orbite x |
| D_k | petit pas appliqué à la k-ième inconnue : 1e-7 UA (≈ 14,96 km) pour chaque coordonnée de position, 1e-9 UA/jour (≈ 0,1496 km/jour) pour chaque coordonnée de vitesse (yarkovsky.py:11) |
| J | matrice des variations des positions calculées quand on bouge chaque inconnue : 2n lignes, 6 colonnes |
| r | vecteur des résidus (mesure moins calcul) de l'orbite courante |
| dx | correction de l'orbite trouvée à cette itération |
| 1,4826 | facteur qui rend la médiane des écarts comparable à un écart type quand les erreurs suivent une loi normale |

**Pas à pas, avec nos valeurs.**

1. Départ : méthode de Gauss sur trois mesures espacées (la première, celle du milieu et la dernière), qui donne une orbite approchée en résolvant une équation de degré 8 (initial.py:47-49, orbite.py:157-186). Cette équation peut avoir plusieurs racines ; chacune est ajustée et on garde la meilleure (initial.py:51-57).
2. Exemple 2025 UQ4, 28 mesures (56 nombres) pour 6 inconnues. Itération 1 : rms = 13,243″ (orbite de Gauss brute). Itération 2 : 0,347″. Itération 3 : 0,2309″. Itérations 4 à 6 : 0,2309″ (la correction est devenue trop petite pour changer le rms). Rejeu de cette revue, identique à labo.json (13,243 ; 0,347 ; 0,231 ; 0,231 ; 0,231 ; 0,231).
3. Chaque itération intègre 7 trajectoires (l'orbite courante et 6 orbites décalées d'un petit pas D_k) avec le solveur DOP853, tolérance relative 1e-11 et absolue 1e-14 (yarkovsky.py:23-31, 38-39). Elle calcule les résidus par rapport à l'orbite courante et déduit J = −(résidu décalé − résidu courant)/D_k (yarkovsky.py:41).
4. Les deux premières itérations gardent toutes les mesures : l'orbite de départ est trop fausse pour juger d'une mesure (yarkovsky.py:43, « if it >= 2 »). À partir de la troisième, on écarte toute mesure dont l'écart dépasse 3 × max(1″, 1,4826 × médiane des écarts). Exemple 2025 SE4 : médiane des écarts 0,463″, donc seuil = 3 × max(1 ; 0,686) = 3,0″ ; la première mesure (écart √(3,58² + 6,244²) = 7,20″) est écartée, et le rms passe de 1,013″ à 0,522″.
5. Le rms affiché à l'itération k est celui de l'orbite avant la k-ième correction (yarkovsky.py:40-46, r0 est calculé avant la mise à jour de x). Le dernier chiffre affiché est donc celui de l'orbite avant la dernière correction, qui est négligeable.
6. Cas 2025 UV : deux racines de Gauss. La première diverge (rms 22,3″ puis 128 449″, puis 2 232″, puis 435 852″, et le calcul s'arrête sur une erreur), la seconde converge (14,93″ ; 0,837″ ; 0,427″ ; 0,427″ ; 0,427″ ; 0,427″). Le rms final de 0,427″ vient de la seconde.
7. Échec 2025 RS5 : Gauss sur ses 3 mesures espacées (0 ; 2,01 ; 3,97 jours) ne donne aucune racine admissible (rejeu : racines = 0), donc « aucune racine de Gauss ne converge » (initial.py:58-59).

**Algorithme : Gauss-Newton avec jacobienne par différences finies, intégrateur DOP853, point de départ par la méthode de Gauss à trois mesures, rejet robuste à 3 écarts typiques robustes.** Il part d'une orbite approchée (Gauss), la corrige par petits pas en résolvant à chaque tour un problème linéaire, écarte les mesures aberrantes dès la troisième itération et s'arrête au bout de 6 tours.

*Pourquoi lui :* La même méthode (Gauss-Newton, jacobienne par différences finies, rejet à 3 écarts typiques robustes) est codée dans ajuste.py, qui a ajusté Apophis sur 2004-2020 puis prédit 3 511 mesures cachées de 2021 à 1,08″ médian (results/valide.log). Dans initial.py elle remplace un départ qui divergeait à 4 jours sur 2025 UF10 (tests/test_initial.py). Pour ces 8 jours, elle atteint les mêmes rms (0,427 ; 0,231 ; 0,522 ; 0,257″) que la chaîne de 26_loi_precision.py qui part de la durée précédente.

| Alternative | Résultat | Pourquoi écartée |
|---|---|---|
| Jacobienne analytique (équations aux variations) | non testée dans le dépôt | les différences finies avec 7 intégrations sont plus simples et exactes à la précision de l'intégrateur ; coût 7 fois plus élevé : non mesuré |
| Départ depuis la solution de 3 h (grille) | diverge quand une durée n'ajoute aucune mesure entre 3 h et 2 jours : 2025 SH85 et 2025 UF10, rms de 364 000″ dès la première itération sur UF10 (registry/additif_T1_2026-12-09.json) | défaut corrigé par initial.py pour la chaîne du labo ; il reste dans pipeline/26 et 32, scellés, qui comptent 36 exclusions « NoneType » dans la réplication |
| Seuil de rejet à 3 sigmas fixes | non testé | le seuil relatif à l'écart typique robuste évite de dépendre d'un sigma supposé connu |

*Référence :* A. Milani et G. F. Gronchi, Theory of Orbit Determination, Cambridge University Press, 2010 (corrections différentielles) ; E. Hairer, S. P. Nørsett, G. Wanner, Solving Ordinary Differential Equations I, Springer, 2e éd., 1993 (méthode DOP853).

**Données.** source : Observations optiques brutes du Minor Planet Center (format 80 colonnes), téléchargées le 09/12/2026 ; éphémérides JPL DE440s pour la Terre, le Soleil et les planètes ; 5 objets listés dans configs/labo.json. ; combien : 5 géocroiseurs réels de 2025 (2025 UV, UQ4, SE4, RS5, SW). Ajustement sur les 8 premiers jours de chaque objet : 24, 28, 34, aucune (échec) et 95 mesures. Les cinq font partie des 60 objets d'apprentissage de la loi de précision (configs/loi_precision.json). ; periode : Premières mesures entre le 13/09/2025 et le 20/10/2025 (2025 RS5 le 13/09, SE4 le 21/09, SW le 17/09, UV le 16/10, UQ4 le 20/10). ; nettoyage : À la lecture (src/trajectoires/orbite.py:80-95) sont écartées les lignes de type satellite, radar, mobile (« roving ») et supprimée (colonne 15 dans « sSrRvVxX ») et les stations absentes de ObsCodes. Pour 2025 SW, 48 mesures « mobile » sur 338 sont écartées (labo.json, nettoyage). Pendant l'ajustement, un rejet robuste écarte encore les mesures dont l'écart dépasse 3 écarts typiques robustes (plancher 1″) : 0 mesure pour UV, UQ4 et SW, 1 pour SE4.

**Preuve.**

- code : `src/trajectoires/yarkovsky.py:34-48 — ajuste7 : corrections différentielles (7 trajectoires intégrées, jacobienne par différences finies, moindres carrés, rejet robuste à partir de l'itération 2).`
- code : `src/trajectoires/initial.py:39-62 — orbite_initiale : méthode de Gauss sur 3 mesures espacées, chaque racine est ajustée, on garde le rms le plus bas.`
- code : `pipeline/34_labo_donnees.py:156-171 — ajustement() : fenêtre de 8 jours, appel d'orbite_initiale, recalcul des résidus avec l'orbite finale et marquage des mesures gardées.`
- code : `src/trajectoires/orbite.py:122-137 — residus : écart observé moins calculé en ascension droite × cos(déclinaison) et en déclinaison, avec correction du temps de lumière.`
- code : `src/trajectoires/yarkovsky.py:11 — pas D de la jacobienne ; :14-20 rhs7 (équations du mouvement à 7 inconnues) ; :23-31 integre7 (DOP853, rtol 1e-11, atol 1e-14, intégration avant et arrière depuis t0).`
- code : `src/trajectoires/orbite.py:42-57 — rhs : attraction du Soleil, de 8 planètes, de Pluton et de la Lune (GM de DE440s) et terme relativiste du Soleil ; :126-130 temps de lumière en 3 itérations.`
- test : `tests/test_initial.py::test_uf10_converge — l'orbite de départ par Gauss converge (rms < 1″) sur 2025 UF10 à 4 jours, cas où le départ précédent divergeait (marqué « lent », saute si les mesures de l'objet manquent).`
- test : `tests/test_gel.py::test_fichier_scelle[src/trajectoires/yarkovsky.py] — yarkovsky.py a l'empreinte scellée dans le registre.`
- test : `Aucun test unitaire de ajuste7 sur un cas à solution connue : non prouvé par test. Preuve de remplacement : rejeu de cette revue, rms retrouvés 0,4268 (UV), 0,2309 (UQ4), 0,5221 (SE4), 0,2571 (SW) contre 0,427, 0,231, 0,522, 0,257 dans labo.json.`
- sceau : yarkovsky.py et orbite.py : sha256 scellés dans registry/prereg_loi_precision_2026-12-09.json (tag prereg-loi-precision) ; initial.py : non scellé (ajouté après T1, voir registry/additif_T1_2026-12-09.json)
- rejouer : `cd /Users/hugob/Dev/trajectoires && make labo   # = .venv/bin/python -u pipeline/34_labo_donnees.py > results/labo.log ; réécrit results/labo.json. Contrôle rapide d'un objet seul, sans rien écrire dans le dépôt : script de cette revue /private/tmp/claude-501/s/239419387922/scratchpad/labo-v4/w45/uv.py "2025 UV" (lancé avec .venv/bin/python).`
- résultat : `results/labo.json › objets[].ajustement.rms_iterations`

**Hypothèses.**

- Le problème est assez proche d'un problème linéaire autour de l'orbite de Gauss pour que quelques itérations suffisent : vérifié par la convergence observée sur 4 objets (rms stable dès l'itération 3), pas démontré en général.
- Les 6 itérations (iters=6 par défaut) suffisent : le rms est stable à 3 chiffres dès l'itération 3 (UV, UQ4), 4 (SW) ou 5 (SE4) ; le critère d'arrêt sur la taille de dx de ajuste.py:36 n'existe pas dans ajuste7.
- Pas de Yarkovsky : A2 = 0 (libre_A2 = False).

**Limites.**

- Le rms par itération de la page est reconstruit après coup à partir du journal d'impression par paquets de 6 lignes (34_labo_donnees.py:163-165). Cette reconstruction est fausse pour 2025 UV (voir fiche « rms à chaque itération »).
- Pas de pondération : yarkovsky.py ne pondère pas les mesures par station, contrairement à ce que laisse penser le nom du module et au pipeline/16 qui pondère pour Apophis seulement.
- L'erreur d'intégration n'est pas mesurée pour ces 5 objets. Pour Apophis, rtol 1e-11 contre 1e-13 donne 1,2 km d'écart sur 2021 (results/convergence_integrateur.json, M16), hors de ces arcs de 8 jours.
- La rotation de la Terre est simplifiée (temps sidéral moyen, UT1 pris égal à UTC, précession sans nutation, orbite.py:106-112) et l'aberration stellaire n'est pas appliquée dans residus : effets non quantifiés pour ces objets proches.

**Questions du jury.**

- **Pourquoi 6 itérations exactement ?** Valeur par défaut choisie d'avance (initial.py:39, iters=6) ; le rms est stable à 3 chiffres dès l'itération 3 pour UQ4 (0,2309) et UV (0,427), dès la 4 pour SW (0,2571) et dès la 5 pour SE4 (0,5221). Aucun critère d'arrêt : les itérations de trop sont inoffensives mais inutiles.
- **Pourquoi des différences finies de 1e-7 UA (15 km) et 1e-9 UA/j ?** Un pas trop petit se noie dans l'erreur d'arrondi, un pas trop grand sort de la zone linéaire. Ces valeurs viennent d'ajuste.py:18 et ont servi aux ajustements scellés d'Apophis. Non prouvé : pas de balayage du pas sur ces objets ; la convergence à 4 chiffres suggère qu'elles conviennent.
- **Que se passe-t-il si Gauss donne une mauvaise racine ?** Elle diverge ou finit sur un rms élevé et est écartée par le choix du rms minimal (initial.py:56). Exemple UV : racine 1 divergente (435 852″), racine 2 à 0,427″. Si aucune racine ne passe (2025 RS5), l'objet n'a pas d'orbite et la page le dit.
- **Le rejet robuste peut-il écarter de vraies mesures et biaiser l'orbite ?** Oui en principe : le seuil de 3 écarts typiques robustes (plancher 1″) écarterait 0,3 % de mesures gaussiennes, et plus si la distribution a des queues épaisses. Sur nos 4 ajustements, une seule mesure est écartée (SE4, 7,2″ d'écart, 20 fois plus que le rms final).
- **Pourquoi ne pas ajuster aussi Yarkovsky ?** Sur 8 jours l'effet est bien inférieur au bruit et le paramètre A2 ne serait pas identifiable ; la validation croisée sur Apophis montre d'ailleurs qu'un A2 ajusté sur une apparition n'est pas stable (verdict_validation_croisee : +4,7, −16,7, −10,3 ×10⁻¹⁴, M11).

### Résidus au fil du temps (graphique principal du chapitre 4)

*graphique principal (canvas cRes, index.html:705-720 pour le dessin, 721-745 pour la vue)* · identifiant `ch4-residus-au-fil-du-temps`

**En une phrase.** Chaque point est l'écart, en secondes d'arc, entre une mesure et la position que donne l'orbite calculée, placé à la date de la mesure : plus les points restent près de zéro, mieux l'orbite colle.

**Ce qui est calculé.** Pour chaque mesure utilisée dans l'ajustement sur 8 jours, la page trace deux points : le résidu en ascension droite (rond) et le résidu en déclinaison (triangle). Les résidus ne sont pas recalculés par la page : ils viennent de labo.json, calculés par pipeline/34 avec l'orbite finale. Une mesure rejetée est dessinée en croix rouge. L'axe vertical s'arrête à 1,15 fois le 98e centile des valeurs absolues, pour que quelques points très éloignés n'écrasent pas le graphique.

**Formule.**

`rRA = (RA_mesurée − RA_calculée) · cos(Dec_mesurée) · 206 264,8 ;  rDec = (Dec_mesurée − Dec_calculée) · 206 264,8 ;  axe vertical = ± 1,15 × centile 98 des |résidus|`

| Symbole | Sens |
|---|---|
| RA, Dec | ascension droite et déclinaison en radians |
| 206 264,8 | nombre de secondes d'arc dans un radian (180/π × 3 600) ; constante ARCS d'orbite.py:14 |
| cos(Dec) | facteur qui transforme un écart en ascension droite en distance réelle sur le ciel (les méridiens se resserrent vers les pôles) |
| axe horizontal | jours écoulés depuis la première mesure de l'objet (colonne 0 de residus) |

**Pas à pas, avec nos valeurs.**

1. Objet affiché par défaut : 2025 UV (S.io = 0). Fenêtre d'ajustement : 8 jours ; 24 mesures dans cette fenêtre, arc réel 6,743 jours, 5 stations (results/loi_precision_apprentissage.json).
2. Les 48 valeurs absolues (24 × 2) triées : le centile 98 est la 47e, soit 1,192″ ; l'axe vertical va donc de −1,37″ à +1,37″ (index.html:708, A = quant(ab, .98) × 1,15). Le plus grand résidu isolé est 1,559″ (le plus grand écart total √(rRA² + rDec²) est 1,57″).
3. Premiers points : t = 0 j, RA −0,370″, Dec −0,082″ ; t = 0,0122 j, −0,324″, −0,189″ ; t = 0,0245 j, −0,380″, −0,125″ ; t = 0,0367 j, −0,095″, −0,064″. Les trois premiers résidus en ascension droite ont le même signe et la même taille : l'erreur est partagée au sein d'une même série de mesures, pas aléatoire mesure par mesure.
4. Aucune croix rouge pour UV (0 mesure rejetée sur 24). Pour 2025 SE4, une croix en t = 0 : résidu (3,58″ ; 6,244″), écart 7,20″ > seuil 3,0″.
5. Contrôle : rms des résidus gardés recalculé par la page à partir des valeurs arrondies = 0,4269″ ; rms_final de labo.json = 0,427″ ; rejeu complet de l'ajustement (cette revue) = 0,4268″.

**Algorithme : Résidus observé moins calculé après ajustement de Gauss-Newton, tracés en nuage de points (échelle linéaire).** Il intègre l'orbite finale, calcule la position de l'objet à l'instant de chaque mesure (avec le temps que la lumière met à venir), puis soustrait cette position de la mesure. Le graphique montre ces écarts dans l'ordre du temps pour repérer des tendances ou des mesures aberrantes.

*Pourquoi lui :* C'est le contrôle standard d'un ajustement : des résidus centrés sur zéro et sans tendance disent que le modèle capte le mouvement. Le tracé dans le temps montre en plus les séries d'une même nuit, qu'un simple chiffre (le rms) cacherait.

| Alternative | Résultat | Pourquoi écartée |
|---|---|---|
| Histogramme des résidus | non fait | il ne montre pas l'ordre dans le temps ni le regroupement par nuit |
| Résidus normalisés par l'incertitude de chaque mesure | impossible : aucune incertitude par mesure n'est publiée pour ces objets (docs/problematique.md, limites connues) | données absentes |

**Données.** source : Observations optiques brutes du Minor Planet Center (format 80 colonnes), téléchargées le 09/12/2026 ; éphémérides JPL DE440s pour la Terre, le Soleil et les planètes ; 5 objets listés dans configs/labo.json. ; combien : 5 géocroiseurs réels de 2025 (2025 UV, UQ4, SE4, RS5, SW). Ajustement sur les 8 premiers jours de chaque objet : 24, 28, 34, aucune (échec) et 95 mesures. Les cinq font partie des 60 objets d'apprentissage de la loi de précision (configs/loi_precision.json). ; periode : Premières mesures entre le 13/09/2025 et le 20/10/2025 (2025 RS5 le 13/09, SE4 le 21/09, SW le 17/09, UV le 16/10, UQ4 le 20/10). ; nettoyage : À la lecture (src/trajectoires/orbite.py:80-95) sont écartées les lignes de type satellite, radar, mobile (« roving ») et supprimée (colonne 15 dans « sSrRvVxX ») et les stations absentes de ObsCodes. Pour 2025 SW, 48 mesures « mobile » sur 338 sont écartées (labo.json, nettoyage). Pendant l'ajustement, un rejet robuste écarte encore les mesures dont l'écart dépasse 3 écarts typiques robustes (plancher 1″) : 0 mesure pour UV, UQ4 et SW, 1 pour SE4.

**Preuve.**

- code : `src/trajectoires/yarkovsky.py:34-48 — ajuste7 : corrections différentielles (7 trajectoires intégrées, jacobienne par différences finies, moindres carrés, rejet robuste à partir de l'itération 2).`
- code : `src/trajectoires/initial.py:39-62 — orbite_initiale : méthode de Gauss sur 3 mesures espacées, chaque racine est ajustée, on garde le rms le plus bas.`
- code : `pipeline/34_labo_donnees.py:156-171 — ajustement() : fenêtre de 8 jours, appel d'orbite_initiale, recalcul des résidus avec l'orbite finale et marquage des mesures gardées.`
- code : `src/trajectoires/orbite.py:122-137 — residus : écart observé moins calculé en ascension droite × cos(déclinaison) et en déclinaison, avec correction du temps de lumière.`
- code : `/Users/hugob/Dev/artifacts-pages/laboratoire/index.html:705-720 — drawRes : lit residus, axe vertical ± 1,15 × q98, croix rouge si r[3] est faux, rond pour r[1], triangle pour r[2].`
- code : `pipeline/34_labo_donnees.py:167-171 — réintègre l'orbite finale (Y.integre7) et écrit [jours, résidu RA, résidu Dec, gardée] arrondis à 4, 3 et 3 décimales.`
- test : `tests/test_initial.py::test_uf10_converge — l'orbite de départ par Gauss converge (rms < 1″) sur 2025 UF10 à 4 jours, cas où le départ précédent divergeait (marqué « lent », saute si les mesures de l'objet manquent).`
- test : `tests/test_gel.py::test_fichier_scelle[src/trajectoires/yarkovsky.py] — yarkovsky.py a l'empreinte scellée dans le registre.`
- test : `Aucun test unitaire de ajuste7 sur un cas à solution connue : non prouvé par test. Preuve de remplacement : rejeu de cette revue, rms retrouvés 0,4268 (UV), 0,2309 (UQ4), 0,5221 (SE4), 0,2571 (SW) contre 0,427, 0,231, 0,522, 0,257 dans labo.json.`
- sceau : non scellé (exploratoire)
- rejouer : `cd /Users/hugob/Dev/trajectoires && make labo   # = .venv/bin/python -u pipeline/34_labo_donnees.py > results/labo.log ; réécrit results/labo.json. Contrôle rapide d'un objet seul, sans rien écrire dans le dépôt : script de cette revue /private/tmp/claude-501/s/239419387922/scratchpad/labo-v4/w45/uv.py "2025 UV" (lancé avec .venv/bin/python).`
- résultat : `results/labo.json › objets[i].ajustement.residus`

**Hypothèses.**

- Le résidu est calculé avec la position à l'instant d'émission de la lumière (temps de lumière en 3 itérations, orbite.py:126-130), pas à l'instant de réception.
- Les dates de mesure sont exactes : conversion UTC vers TT avec une table de secondes intercalaires qui s'arrête en 2017 (orbite.py:60-65), valable pour 2025.
- Les mesures du MPC sont toutes dans le repère J2000 (convention du format de 80 colonnes) : hypothèse non vérifiée ligne par ligne.

**Limites.**

- Les résidus montrent l'accord avec des mesures déjà utilisées, pas la qualité de la prédiction : ils sont aussi petits que possible par construction.
- Le graphique ne distingue pas les stations ; une station biaisée de +1″ resterait cachée dans le nuage (cas réel d'Apophis : station 217 à +1,39″ sur 122 mesures, docs/rapport.md).
- La légende parle d'« ascension droite », alors que la valeur tracée est l'ascension droite multipliée par cos(déclinaison).
- Le zoom vertical (98e centile × 1,15) peut laisser un point sortir du cadre ; il est alors coupé par le dessin (clipTo).

**Questions du jury.**

- **Un résidu de 0,4″ est-il bon ?** Il dépend de la qualité des mesures : 0,23 à 0,52″ pour les 4 objets du chapitre, soit le bruit typique d'un télescope de suivi. Pour le comparer, l'ajustement d'Apophis sur 4 640 mesures donne 0,335″ (results/ajuste-2021.log). Le rapport (docs/rapport.md) cite 0,36″ pour ce même rms : divergence entre doc et journal.
- **Les résidus sont-ils indépendants ?** Non, pas strictement : les 3 premières mesures d'UV ont un résidu en RA de −0,37, −0,32, −0,38″ (même signe, même taille). Les erreurs sont groupées par station et par nuit ; l'hypothèse d'indépendance sous-jacente au rms et à l'ellipse formelle est fausse, d'où l'excès de confiance mesuré (couverture formelle 71,7 à 80,4 %, verdict T2).
- **Pourquoi n'affiche-t-on pas le temps en dates plutôt qu'en jours depuis la première mesure ?** Choix de lisibilité : 8 jours d'arc se lisent en 'jours depuis la première mesure'. Aucune information n'est perdue : la date absolue de la première mesure est dans labo.json › objets[i].t0_jd (JD TT).
- **Le graphique peut-il cacher une orbite fausse ?** Oui si les mesures sont en trop petit nombre : 24 mesures dont les 4 premières tiennent en 53 minutes (0,0367 j) ; l'orbite a 6 degrés de liberté. C'est pourquoi la validité est jugée sur la prédiction, au chapitre 5.
- **Pourquoi 2025 SE4 a-t-il un rms de 0,522″ alors que la médiane des écarts est de 0,463″ ?** Ce sont deux grandeurs différentes : la médiane porte sur la distance à deux dimensions, le rms sur chaque coordonnée. Pour des erreurs gaussiennes, la médiane de la distance 2D vaut 1,177 × σ. SE4 donnerait σ ≈ 0,39″ alors que son rms vaut 0,52″ : ses écarts ont des queues plus épaisses que gaussiennes (idem SW : 0,15″ contre 0,26″ ; UV : 0,32″ contre 0,43″ ; UQ4 est quasi gaussien : 0,24″ contre 0,23″). Calcul de cette revue sur les résidus de labo.json.

### rms à chaque itération

*pour aller plus loin (index.html:741, barres « Itération 1 », « Itération 2 », …)* · identifiant `ch4-rms-par-iteration`

**En une phrase.** Ce petit diagramme en barres montre comment l'écart typique (rms) entre l'orbite et les mesures baisse à chaque tour de calcul, jusqu'à se stabiliser.

**Ce qui est calculé.** Pour chaque tour de l'ajustement, le programme note le rms des résidus au début du tour. La page affiche ces rms dans l'ordre, une barre par tour, la dernière en couleur. Pour 2025 UQ4, SE4 et SW elle affiche bien le chemin de la convergence (13,243″ → 0,347″ → 0,231″ ; 15,683″ → 7,445″ → 0,748″ → … → 0,522″ ; 31,831″ → 1,687″ → … → 0,257″). Pour 2025 UV, elle affiche quatre barres égales à 0,427″, ce qui ne montre aucune convergence : c'est un défaut de reconstruction des chiffres (voir limites).

**Formule.**

`rms_k = √( Σ_{i gardées} (rRA_i² + rDec_i²) / (2·n_gardées) ) avec les résidus de l'orbite au début de l'itération k`

| Symbole | Sens |
|---|---|
| k | numéro de l'itération (1 à 6) |
| n_gardées | nombre de mesures gardées à l'itération k : toutes aux itérations 1 et 2, puis celles qui passent le seuil de 3 écarts typiques robustes |

**Pas à pas, avec nos valeurs.**

1. 2025 UQ4 : rms_iterations = [13,243 ; 0,347 ; 0,231 ; 0,231 ; 0,231 ; 0,231] (labo.json). Le rejeu direct d'orbite_initiale donne 13,2432 ; 0,3470 ; 0,2309 ; 0,2309 ; 0,2309 ; 0,2309. L'itération 1 correspond à l'orbite brute de Gauss.
2. Le rms est divisé par 38 à la première correction (13,243 / 0,347 = 38,2), puis par 1,5 (0,347 / 0,231 = 1,50) : au total par 57 (13,243 / 0,231 = 57,3).
3. 2025 UV, ce que montre la page : 4 barres de 0,427″. Ce qui se passe réellement (rejeu de cette revue) : racine de Gauss n°1 : rms 22,258″ ; 128 449″ ; 2 232,6″ ; 435 851,7″ puis arrêt sur erreur (4 lignes imprimées). Racine n°2 : 14,930″ ; 0,837″ ; 0,427″ ; 0,427″ ; 0,427″ ; 0,427″ (6 lignes). Total : 10 lignes imprimées.
4. pipeline/34 découpe ces 10 valeurs en paquets de 6 : [22,26 ; 128 449 ; 2 233 ; 435 852 ; 14,93 ; 0,837] et [0,427 ; 0,427 ; 0,427 ; 0,427]. Il garde le paquet dont la dernière valeur est la plus proche du rms final (34_labo_donnees.py:164-165) : c'est le second paquet, composé du bout de la racine n°2. La vraie séquence convergente [14,93 ; 0,837 ; 0,427 ; 0,427 ; 0,427 ; 0,427] n'est jamais affichée.
5. Conséquence pour UV : la phrase de la réponse du chapitre 4 (« l'écart typique est passé de 0,427″ à 0,427″ en 4 tours de calcul ») est fausse ; la vérité est « de 14,9″ à 0,427″ en 6 tours ». Les trois autres objets ne sont pas touchés (6 valeurs exactement par racine).

**Algorithme : Journal d'impression de ajuste7 relu par paquets de 6 lignes.** Le programme imprime une ligne « it k : rms = … » à chaque itération de chaque racine de Gauss. 34_labo_donnees.py capture ces lignes, extrait les nombres et suppose que chaque racine a imprimé exactement 6 lignes pour les regrouper.

*Pourquoi lui :* C'est le moyen de récupérer le rms par itération sans modifier le code scellé d'ajuste7. Il est correct pour les 3 objets à une seule racine, mais l'hypothèse « 6 lignes par racine » est fausse quand une racine plante.

| Alternative | Résultat | Pourquoi écartée |
|---|---|---|
| Faire renvoyer la liste des rms par ajuste7 | non fait : ajuste7 est dans le cœur scellé (tests/test_gel.py::test_coeur_une_seule_empreinte) | toucher au cœur casserait les sceaux |
| Découper le journal par racine en lisant le mot « it0 » comme début de paquet | donnerait la bonne séquence pour UV (14,93 ; 0,837 ; 0,427 ; …) | non appliqué : correction à faire dans pipeline/34 (non scellé) |

**Données.** source : Observations optiques brutes du Minor Planet Center (format 80 colonnes), téléchargées le 09/12/2026 ; éphémérides JPL DE440s pour la Terre, le Soleil et les planètes ; 5 objets listés dans configs/labo.json. ; combien : 5 géocroiseurs réels de 2025 (2025 UV, UQ4, SE4, RS5, SW). Ajustement sur les 8 premiers jours de chaque objet : 24, 28, 34, aucune (échec) et 95 mesures. Les cinq font partie des 60 objets d'apprentissage de la loi de précision (configs/loi_precision.json). ; periode : Premières mesures entre le 13/09/2025 et le 20/10/2025 (2025 RS5 le 13/09, SE4 le 21/09, SW le 17/09, UV le 16/10, UQ4 le 20/10). ; nettoyage : À la lecture (src/trajectoires/orbite.py:80-95) sont écartées les lignes de type satellite, radar, mobile (« roving ») et supprimée (colonne 15 dans « sSrRvVxX ») et les stations absentes de ObsCodes. Pour 2025 SW, 48 mesures « mobile » sur 338 sont écartées (labo.json, nettoyage). Pendant l'ajustement, un rejet robuste écarte encore les mesures dont l'écart dépasse 3 écarts typiques robustes (plancher 1″) : 0 mesure pour UV, UQ4 et SW, 1 pour SE4.

**Preuve.**

- code : `pipeline/34_labo_donnees.py:162-165 — t2, x, rms = orbite_initiale(...) ; tous = les rms lus dans la sortie capturée ; paquets de 6 ; rms_it = le paquet dont le dernier élément est le plus proche de rms.`
- code : `src/trajectoires/yarkovsky.py:47 — la ligne imprimée « it{it}: rms=… gardées … A2=… ».`
- code : `src/trajectoires/initial.py:51-57 — la boucle sur les racines de Gauss, avec « except Exception: continue » : c'est elle qui interrompt la racine n°1 de UV après 4 lignes.`
- code : `/Users/hugob/Dev/artifacts-pages/laboratoire/index.html:741 — barres « Itération i » à partir de rms_iterations ; :733 et :1380 — phrases « passé de … à … en N itérations ».`
- test : `Aucun test de l'extraction des rms par itération : non prouvé par test. Preuve de remplacement : rejeu de cette revue (w45/uv.py) qui imprime les 10 lignes de UV.`
- sceau : non scellé (exploratoire)
- rejouer : `cd /Users/hugob/Dev/trajectoires && make labo   # = .venv/bin/python -u pipeline/34_labo_donnees.py > results/labo.log ; réécrit results/labo.json. Contrôle rapide d'un objet seul, sans rien écrire dans le dépôt : script de cette revue /private/tmp/claude-501/s/239419387922/scratchpad/labo-v4/w45/uv.py "2025 UV" (lancé avec .venv/bin/python).`
- résultat : `results/labo.json › objets[0].ajustement.rms_iterations (4 valeurs 0,427) ; results/labo.log si conservé`

**Hypothèses.**

- Chaque racine de Gauss imprime 6 lignes : vraie quand aucun calcul n'est interrompu, fausse dès qu'une racine lève une exception (initial.py:53-54).

**Limites.**

- Défaut avéré sur l'objet affiché par défaut (2025 UV) : la barre « Itération 1 » vaut 0,427″ au lieu de 14,93″ ; le texte de la réponse et le « Constat chiffré » (index.html:742, 1380) en héritent.
- Le rms d'itération k est calculé avant la correction k : le dernier rms affiché n'est pas exactement celui de l'orbite finale (écart négligeable, nul à 4 chiffres).
- Les rms des deux premières itérations portent sur toutes les mesures, les suivants sur les mesures gardées : le passage de 7,445″ à 0,748″ de SE4 mélange amélioration réelle et rejet d'une mesure.

**Questions du jury.**

- **Pourquoi l'itération 1 vaut-elle 13 à 32″ pour trois objets et 0,427″ pour le quatrième ?** Parce que le chiffre de UV est faux. La séquence réelle de UV est 14,93 ; 0,837 ; 0,427 ; 0,427 ; 0,427 ; 0,427 (rejeu de cette revue, orbite_initiale sur les 24 mesures). Le défaut vient du découpage par paquets de 6 quand la première racine de Gauss lève une exception après 4 lignes (pipeline/34:163-165).
- **Comment savez-vous que le défaut est dans le découpage et pas dans le calcul ?** Le rms final (0,427″) et les résidus sont exacts (rejeu à 0,001″ près). Seule la liste rms_iterations est fausse : elle contient 4 fois 0,427 alors que le journal complet compte 10 lignes dont 4 appartiennent à une racine divergente.
- **Pourquoi le rms baisse-t-il de 13,2″ à 0,35″ en une seule itération pour UQ4 ?** L'orbite de Gauss, calculée sur 3 mesures seulement, est assez bonne pour que la linéarisation soit valable : une correction suffit à corriger l'essentiel ; la seconde affine, la troisième atteint la précision d'affichage (0,2309″).
- **Le rms qui plafonne montre-t-il que l'orbite est vraie ?** Non : il montre que l'orbite n'améliore plus l'accord avec ces mesures. Elle peut rester biaisée par des erreurs de station communes à plusieurs mesures.
- **Peut-on corriger cet affichage sans toucher au code scellé ?** Oui : pipeline/34 n'est pas scellé. Découper les lignes imprimées au mot « it0 » donnerait la bonne suite. La correction n'est pas faite dans le dépôt à la date de cette revue ; le fichier de la page est inchangé.

### Durée couverte

*tuile (pour aller plus loin, index.html:735-739)* · identifiant `ch4-tuile-duree-couverte`

**En une phrase.** La tuile affiche 8,0 jours : c'est la longueur de la fenêtre d'ajustement choisie d'avance, pas une mesure.

**Ce qui est calculé.** La page affiche aj.L_j. Ce champ est la valeur du réglage « L_j » de configs/labo.json (8), recopiée pour tous les objets. La durée réellement couverte par les mesures s'appelle « Arc ajusté » et vaut 6,743 jours pour 2025 UV.

**Formule.**

`Durée couverte = L_j = 8 jours (réglage), pour tous les objets`

**Pas à pas, avec nos valeurs.**

1. configs/labo.json › ajustement.L_j = 8. pipeline/34:156 `def ajustement(o, R, t, L=AJU['L_j'])` puis :170 `L_j=L`.
2. Même valeur pour 2025 UV, UQ4, SE4 et SW : tous affichent 8, alors que leurs arcs réels sont 6,743 ; 4,038 ; 7,995 et 7,865 jours.
3. Le sous-titre de la tuile dit « durée observée L de la loi de précision » : c'est inexact, la loi utilise l'arc réel (arc_j, pipeline/26:89-90 et 110), pas la fenêtre nominale.

**Algorithme : Lecture directe d'un champ de labo.json, calculé par pipeline/34 (voir les fiches sur les corrections différentielles).** La page ne calcule pas ce chiffre : elle l'affiche tel qu'il est dans le fichier de données, en le formatant.

*Pourquoi lui :* Le chiffre vient du même ajustement que le graphique des résidus, donc il est cohérent avec lui.

**Données.** source : Observations optiques brutes du Minor Planet Center (format 80 colonnes), téléchargées le 09/12/2026 ; éphémérides JPL DE440s pour la Terre, le Soleil et les planètes ; 5 objets listés dans configs/labo.json. ; combien : 5 géocroiseurs réels de 2025 (2025 UV, UQ4, SE4, RS5, SW). Ajustement sur les 8 premiers jours de chaque objet : 24, 28, 34, aucune (échec) et 95 mesures. Les cinq font partie des 60 objets d'apprentissage de la loi de précision (configs/loi_precision.json). ; periode : Premières mesures entre le 13/09/2025 et le 20/10/2025 (2025 RS5 le 13/09, SE4 le 21/09, SW le 17/09, UV le 16/10, UQ4 le 20/10). ; nettoyage : À la lecture (src/trajectoires/orbite.py:80-95) sont écartées les lignes de type satellite, radar, mobile (« roving ») et supprimée (colonne 15 dans « sSrRvVxX ») et les stations absentes de ObsCodes. Pour 2025 SW, 48 mesures « mobile » sur 338 sont écartées (labo.json, nettoyage). Pendant l'ajustement, un rejet robuste écarte encore les mesures dont l'écart dépasse 3 écarts typiques robustes (plancher 1″) : 0 mesure pour UV, UQ4 et SW, 1 pour SE4.

**Preuve.**

- code : `pipeline/34_labo_donnees.py:156-158,170 — L = L_j = 8 ; sélection des mesures t <= t[0] + L.`
- code : `configs/labo.json — ajustement.L_j = 8, mesures_min = 6, arc_min_j = 2.0.`
- code : `/Users/hugob/Dev/artifacts-pages/laboratoire/index.html:736 — tuile {lib: 'Durée couverte', val: aj.L_j, ctx: 'durée observée L de la loi de précision'}.`
- test : `tests/test_initial.py::test_uf10_converge — l'orbite de départ par Gauss converge (rms < 1″) sur 2025 UF10 à 4 jours, cas où le départ précédent divergeait (marqué « lent », saute si les mesures de l'objet manquent).`
- test : `tests/test_gel.py::test_fichier_scelle[src/trajectoires/yarkovsky.py] — yarkovsky.py a l'empreinte scellée dans le registre.`
- test : `Aucun test unitaire de ajuste7 sur un cas à solution connue : non prouvé par test. Preuve de remplacement : rejeu de cette revue, rms retrouvés 0,4268 (UV), 0,2309 (UQ4), 0,5221 (SE4), 0,2571 (SW) contre 0,427, 0,231, 0,522, 0,257 dans labo.json.`
- sceau : non scellé (exploratoire)
- rejouer : `cd /Users/hugob/Dev/trajectoires && make labo   # = .venv/bin/python -u pipeline/34_labo_donnees.py > results/labo.log ; réécrit results/labo.json. Contrôle rapide d'un objet seul, sans rien écrire dans le dépôt : script de cette revue /private/tmp/claude-501/s/239419387922/scratchpad/labo-v4/w45/uv.py "2025 UV" (lancé avec .venv/bin/python).`
- résultat : `results/labo.json › objets[i].ajustement`

**Hypothèses.**

- Les valeurs viennent de l'ajustement sur 8 jours avec A2 = 0.

**Limites.**

- La tuile montre un paramètre de réglage et non une grandeur mesurée.
- Son sous-titre est trompeur : le L de la loi est l'arc ajusté, pas cette valeur.

**Questions du jury.**

- **Pourquoi 8 jours ?** C'est un réglage de configs/labo.json hérité de la grille de durées de la loi (0,125 à 32 jours, une durée sur deux) ; aucune raison chiffrée n'est écrite pour ce choix précis. Il permet un arc de 4 à 8 jours avec assez de mesures pour 6 inconnues (minimum de 6 mesures et 2 jours d'arc exigés, configs/labo.json).
- **Cette tuile est-elle utile ?** Peu : elle ne varie pas entre objets. Elle sert à rappeler la fenêtre avant l'arc réel ; le chiffre informatif est « Arc ajusté ».
- **Quelle valeur faut-il mettre dans la loi de précision ?** L'arc ajusté (6,743 j pour UV), car c'est avec cette grandeur que la loi a été apprise. Avec 8 j au lieu de 6,743 j, la loi annoncerait (8 / 6,743)^−1,5765 = 0,76 fois l'erreur, soit 24 % de moins : une sous-estimation.
- **Que contient exactement la fenêtre de 8 jours ?** Toutes les mesures dont la date est au plus t_première + 8 j (34:157). Le dernier instant retenu est 6,743 j pour UV, car il n'y a plus de mesure entre 6,743 et 8 jours.

### Arc ajusté

*tuile (pour aller plus loin, index.html:735-739)* · identifiant `ch4-tuile-arc-ajuste`

**En une phrase.** La tuile affiche 6,74 jours pour 2025 UV : la durée réelle entre la première et la dernière mesure utilisées.

**Ce qui est calculé.** C'est la durée couverte par les mesures effectivement dans la fenêtre de 8 jours : de la première mesure de l'objet à la dernière mesure retenue. Le sous-titre indique « 24 résidus calculés » : le nombre de mesures utilisées.

**Formule.**

`arc_j = t(dernière mesure ≤ t0 + 8 j) − t(première mesure)`

**Pas à pas, avec nos valeurs.**

1. Pour 2025 UV : la dernière mesure de la fenêtre tombe à 6,7433 jour après la première (residus[23][0] = 6,7433) ; la page affiche fr(6,743, 2) = 6,74 jours.
2. Valeurs des 4 objets ajustés : UV 6,743 j (24 mesures) ; UQ4 4,038 j (28) ; SE4 7,995 j (34) ; SW 7,865 j (95).
3. C'est cet arc, et non 8 j, qui est la « durée observée » L de la loi de précision (pipeline/26:89 et :110). Exemple : pour 2025 UV, la loi v2 avec L = 6,743 et un horizon de 36,138 j prédit 32,25″ (voir fiche calculateur).

**Algorithme : Lecture directe d'un champ de labo.json, calculé par pipeline/34 (voir les fiches sur les corrections différentielles).** La page ne calcule pas ce chiffre : elle l'affiche tel qu'il est dans le fichier de données, en le formatant.

*Pourquoi lui :* Le chiffre vient du même ajustement que le graphique des résidus, donc il est cohérent avec lui.

**Données.** source : Observations optiques brutes du Minor Planet Center (format 80 colonnes), téléchargées le 09/12/2026 ; éphémérides JPL DE440s pour la Terre, le Soleil et les planètes ; 5 objets listés dans configs/labo.json. ; combien : 5 géocroiseurs réels de 2025 (2025 UV, UQ4, SE4, RS5, SW). Ajustement sur les 8 premiers jours de chaque objet : 24, 28, 34, aucune (échec) et 95 mesures. Les cinq font partie des 60 objets d'apprentissage de la loi de précision (configs/loi_precision.json). ; periode : Premières mesures entre le 13/09/2025 et le 20/10/2025 (2025 RS5 le 13/09, SE4 le 21/09, SW le 17/09, UV le 16/10, UQ4 le 20/10). ; nettoyage : À la lecture (src/trajectoires/orbite.py:80-95) sont écartées les lignes de type satellite, radar, mobile (« roving ») et supprimée (colonne 15 dans « sSrRvVxX ») et les stations absentes de ObsCodes. Pour 2025 SW, 48 mesures « mobile » sur 338 sont écartées (labo.json, nettoyage). Pendant l'ajustement, un rejet robuste écarte encore les mesures dont l'écart dépasse 3 écarts typiques robustes (plancher 1″) : 0 mesure pour UV, UQ4 et SW, 1 pour SE4.

**Preuve.**

- code : `pipeline/34_labo_donnees.py:158,170 — arc_j = t[idx[-1]] − t[0] arrondi à 3 décimales.`
- code : `pipeline/26_loi_precision.py:89-90 — l'arc de la loi est calculé de la même façon.`
- code : `/Users/hugob/Dev/artifacts-pages/laboratoire/index.html:737.`
- test : `tests/test_initial.py::test_uf10_converge — l'orbite de départ par Gauss converge (rms < 1″) sur 2025 UF10 à 4 jours, cas où le départ précédent divergeait (marqué « lent », saute si les mesures de l'objet manquent).`
- test : `tests/test_gel.py::test_fichier_scelle[src/trajectoires/yarkovsky.py] — yarkovsky.py a l'empreinte scellée dans le registre.`
- test : `Aucun test unitaire de ajuste7 sur un cas à solution connue : non prouvé par test. Preuve de remplacement : rejeu de cette revue, rms retrouvés 0,4268 (UV), 0,2309 (UQ4), 0,5221 (SE4), 0,2571 (SW) contre 0,427, 0,231, 0,522, 0,257 dans labo.json.`
- sceau : non scellé (exploratoire)
- rejouer : `cd /Users/hugob/Dev/trajectoires && make labo   # = .venv/bin/python -u pipeline/34_labo_donnees.py > results/labo.log ; réécrit results/labo.json. Contrôle rapide d'un objet seul, sans rien écrire dans le dépôt : script de cette revue /private/tmp/claude-501/s/239419387922/scratchpad/labo-v4/w45/uv.py "2025 UV" (lancé avec .venv/bin/python).`
- résultat : `results/labo.json › objets[i].ajustement`

**Hypothèses.**

- Les valeurs viennent de l'ajustement sur 8 jours avec A2 = 0.

**Limites.**

- Un arc long ne veut pas dire beaucoup d'information : les mesures sont groupées en paquets, avec parfois des trous de plusieurs jours (voir 2025 SH85 et UF10, registry/additif_T1_2026-12-09.json). La durée totale ne résume pas l'information, ce qui est la piste de la loi v3 (nombre de nuits).
- L'arc est arrondi à 3 décimales dans le fichier.

**Questions du jury.**

- **Pourquoi la loi de précision utilise-t-elle l'arc et pas le nombre de mesures ?** Choix de simplicité préenregistré (registry/prereg_loi_precision_2026-12-09.json, « arc réel »). Tournoi des lois : ajouter le nombre de nuits, de stations et de mesures gagne au mieux 0,02 dex (0,418 contre 0,439), dans le bruit (gain −0,008 à +0,054 dex, IC95).
- **Un arc de 6,7 jours avec 24 mesures vaut-il un arc de 6,7 jours avec 95 mesures ?** Non : SW (95 mesures, 19 stations) a un rms de 0,257″ contre 0,427″ pour UV. La loi v2 les traite pareil ; cette différence est dans le bruit résiduel de la loi (±×2,7).
- **D'où vient le 0,0367 j du premier paquet de mesures de UV ?** Les 4 premières mesures de UV tiennent en 0,0367 jour (53 minutes) : c'est la fenêtre de « 3 h » de la page (0,88 h d'arc réel).
- **La page arrondit-elle ?** Oui : 6,743 devient « 6,74 » (fr(x, 2)).

### rms final

*tuile (pour aller plus loin, index.html:735-739)* · identifiant `ch4-tuile-rms-final`

**En une phrase.** La tuile affiche 0,427″ pour 2025 UV : l'écart typique entre les mesures gardées et l'orbite finale.

**Ce qui est calculé.** C'est le rms de la dernière itération de l'ajustement (champ rms_final). Le sous-titre « rms des résidus gardés : 0,427″ » est recalculé par la page à partir des résidus arrondis du même fichier : les deux chiffres doivent coïncider.

**Formule.**

`rms_final = √( Σ_{mesures gardées} (rRA² + rDec²) / (2·n_gardées) )`

**Pas à pas, avec nos valeurs.**

1. UV : Σ(rRA² + rDec²) = 8,7469 sur 24 mesures gardées ; /48 = 0,1822 ; racine = 0,4269″ → affiché 0,427″.
2. Les 4 objets : UV 0,427″ ; UQ4 0,231″ ; SE4 0,522″ (33 gardées sur 34, avec la mesure rejetée il vaudrait 1,013″) ; SW 0,257″.
3. Traduction de la page : 0,427″ ≈ une pièce de 2 cm vue à 9,7 km (4 125,3 m / 0,427 ; 4 125,3 m est la distance à laquelle 2 cm sous-tendent 1″).

**Algorithme : Lecture directe d'un champ de labo.json, calculé par pipeline/34 (voir les fiches sur les corrections différentielles).** La page ne calcule pas ce chiffre : elle l'affiche tel qu'il est dans le fichier de données, en le formatant.

*Pourquoi lui :* Le chiffre vient du même ajustement que le graphique des résidus, donc il est cohérent avec lui.

**Données.** source : Observations optiques brutes du Minor Planet Center (format 80 colonnes), téléchargées le 09/12/2026 ; éphémérides JPL DE440s pour la Terre, le Soleil et les planètes ; 5 objets listés dans configs/labo.json. ; combien : 5 géocroiseurs réels de 2025 (2025 UV, UQ4, SE4, RS5, SW). Ajustement sur les 8 premiers jours de chaque objet : 24, 28, 34, aucune (échec) et 95 mesures. Les cinq font partie des 60 objets d'apprentissage de la loi de précision (configs/loi_precision.json). ; periode : Premières mesures entre le 13/09/2025 et le 20/10/2025 (2025 RS5 le 13/09, SE4 le 21/09, SW le 17/09, UV le 16/10, UQ4 le 20/10). ; nettoyage : À la lecture (src/trajectoires/orbite.py:80-95) sont écartées les lignes de type satellite, radar, mobile (« roving ») et supprimée (colonne 15 dans « sSrRvVxX ») et les stations absentes de ObsCodes. Pour 2025 SW, 48 mesures « mobile » sur 338 sont écartées (labo.json, nettoyage). Pendant l'ajustement, un rejet robuste écarte encore les mesures dont l'écart dépasse 3 écarts typiques robustes (plancher 1″) : 0 mesure pour UV, UQ4 et SW, 1 pour SE4.

**Preuve.**

- code : `src/trajectoires/yarkovsky.py:46 — rms = √(moyenne des carrés des résidus gardés) ; :48 retourne (x, garde, rms).`
- code : `src/trajectoires/initial.py:56-60 — le rms de la meilleure racine est retourné.`
- code : `/Users/hugob/Dev/artifacts-pages/laboratoire/index.html:732,738 — rm recalculé ; tuile « rms final ».`
- test : `tests/test_initial.py::test_uf10_converge — l'orbite de départ par Gauss converge (rms < 1″) sur 2025 UF10 à 4 jours, cas où le départ précédent divergeait (marqué « lent », saute si les mesures de l'objet manquent).`
- test : `tests/test_gel.py::test_fichier_scelle[src/trajectoires/yarkovsky.py] — yarkovsky.py a l'empreinte scellée dans le registre.`
- test : `Aucun test unitaire de ajuste7 sur un cas à solution connue : non prouvé par test. Preuve de remplacement : rejeu de cette revue, rms retrouvés 0,4268 (UV), 0,2309 (UQ4), 0,5221 (SE4), 0,2571 (SW) contre 0,427, 0,231, 0,522, 0,257 dans labo.json.`
- sceau : non scellé (exploratoire)
- rejouer : `cd /Users/hugob/Dev/trajectoires && make labo   # = .venv/bin/python -u pipeline/34_labo_donnees.py > results/labo.log ; réécrit results/labo.json. Contrôle rapide d'un objet seul, sans rien écrire dans le dépôt : script de cette revue /private/tmp/claude-501/s/239419387922/scratchpad/labo-v4/w45/uv.py "2025 UV" (lancé avec .venv/bin/python).`
- résultat : `results/labo.json › objets[i].ajustement`

**Hypothèses.**

- Les valeurs viennent de l'ajustement sur 8 jours avec A2 = 0.

**Limites.**

- Mélange de deux sens : rms_final est calculé avant la dernière correction (négligeable) et sans correction de degrés de liberté.
- Ne dit pas la précision de la prédiction (chapitre 5).

**Questions du jury.**

- **Pourquoi deux chiffres presque identiques (0,427 et 0,4269) ?** Le premier est celui du solveur, le second est recalculé par la page à partir de résidus arrondis à 3 décimales : une vérification de cohérence. Écart maximal observé sur les 4 objets : moins de 0,001″.
- **Un rms de 0,23″ (UQ4) contre 0,52″ (SE4) : quel objet est mieux ajusté ?** UQ4 colle mieux à ses mesures. Cela peut venir du ciel (conditions), du nombre de stations (4 contre 9) ou d'une mesure mal rejetée. Sans incertitude par mesure on ne peut pas trancher ; SE4 a aussi un rms qui double si la mesure rejetée est gardée (1,013″).
- **Le plancher de la loi (0,417″) est-il lié au rms ?** C'est l'interprétation proposée (M19 : « égal au bruit des mesures »). Mesuré : le rms médian des 202 ajustements aux moindres carrés de l'apprentissage vaut 0,291″ (0,31″ pour les durées ≥ 8 j) ; le plancher ajusté vaut 0,417″, soit 1,4 fois plus. Même ordre de grandeur, mais l'égalité n'est pas démontrée.
- **Que vaudrait le rms avec un seuil de rejet différent ?** Pour SE4, rien tant que le seuil reste sous 7,2″ ; pour UV, UQ4 et SW aucune mesure n'est écartée avec le seuil de 3″ (plus grand écart d'UV : 1,57″).

### Résidus rejetés

*tuile (pour aller plus loin, index.html:735-739)* · identifiant `ch4-tuile-residus-rejetes`

**En une phrase.** La tuile affiche 0 pour 2025 UV, « sur 24 · 0,0 % » : aucune mesure écartée par le rejet robuste.

**Ce qui est calculé.** La page compte les résidus dont l'indicateur « gardée » est faux. Le rejet est fait à l'ajustement : une mesure est écartée si son écart total dépasse 3 fois le plus grand de 1″ et de 1,4826 fois la médiane des écarts.

**Formule.**

`rejetée si √(rRA² + rDec²) ≥ 3 × max(1″, 1,4826 × médiane des √(rRA² + rDec²))`

**Pas à pas, avec nos valeurs.**

1. 2025 UV : médiane des écarts = 0,375″ ; 1,4826 × 0,375 = 0,556 < 1, donc seuil = 3 × 1 = 3,0″ ; plus grand écart 1,57″ < 3″ : 0 rejet sur 24 (0,0 %).
2. 2025 SE4 : médiane 0,463″ ; 1,4826 × 0,463 = 0,686 < 1 ; seuil 3,0″ ; la première mesure (3,58″ ; 6,244″) a un écart de 7,20″ : 1 rejet sur 34 (2,9 %).
3. 2025 UQ4 : 0 sur 28 ; 2025 SW : 0 sur 95. Au total 1 mesure rejetée sur 181. Ces rejets sont ceux de l'ajustement, à ne pas confondre avec les 48 mesures « mobile » de SW écartées plus tôt, à la lecture (nettoyage).
4. Pour les petits écarts, le seuil de 3″ est plus grand que 3 fois l'écart typique (0,4″ → 1,2″) : le plancher de 1″ rend le rejet très indulgent. C'est voulu pour ne pas écarter des mesures correctes quand le rms est petit, mais il laisserait passer des mesures à 2,9″ d'écart.

**Algorithme : Lecture directe d'un champ de labo.json, calculé par pipeline/34 (voir les fiches sur les corrections différentielles).** La page ne calcule pas ce chiffre : elle l'affiche tel qu'il est dans le fichier de données, en le formatant.

*Pourquoi lui :* Le chiffre vient du même ajustement que le graphique des résidus, donc il est cohérent avec lui.

**Données.** source : Observations optiques brutes du Minor Planet Center (format 80 colonnes), téléchargées le 09/12/2026 ; éphémérides JPL DE440s pour la Terre, le Soleil et les planètes ; 5 objets listés dans configs/labo.json. ; combien : 5 géocroiseurs réels de 2025 (2025 UV, UQ4, SE4, RS5, SW). Ajustement sur les 8 premiers jours de chaque objet : 24, 28, 34, aucune (échec) et 95 mesures. Les cinq font partie des 60 objets d'apprentissage de la loi de précision (configs/loi_precision.json). ; periode : Premières mesures entre le 13/09/2025 et le 20/10/2025 (2025 RS5 le 13/09, SE4 le 21/09, SW le 17/09, UV le 16/10, UQ4 le 20/10). ; nettoyage : À la lecture (src/trajectoires/orbite.py:80-95) sont écartées les lignes de type satellite, radar, mobile (« roving ») et supprimée (colonne 15 dans « sSrRvVxX ») et les stations absentes de ObsCodes. Pour 2025 SW, 48 mesures « mobile » sur 338 sont écartées (labo.json, nettoyage). Pendant l'ajustement, un rejet robuste écarte encore les mesures dont l'écart dépasse 3 écarts typiques robustes (plancher 1″) : 0 mesure pour UV, UQ4 et SW, 1 pour SE4.

**Preuve.**

- code : `src/trajectoires/yarkovsky.py:42-44 — chi, seuil et masque garde ; garde est recalculé à chaque itération à partir de la 3e.`
- code : `pipeline/34_labo_donnees.py:169 — garde recalculé avec l'orbite finale et le seuil seuil_chi_sigma = 3 de configs/labo.json.`
- code : `/Users/hugob/Dev/artifacts-pages/laboratoire/index.html:732,739 — rej = nombre de r[3] faux.`
- test : `tests/test_initial.py::test_uf10_converge — l'orbite de départ par Gauss converge (rms < 1″) sur 2025 UF10 à 4 jours, cas où le départ précédent divergeait (marqué « lent », saute si les mesures de l'objet manquent).`
- test : `tests/test_gel.py::test_fichier_scelle[src/trajectoires/yarkovsky.py] — yarkovsky.py a l'empreinte scellée dans le registre.`
- test : `Aucun test unitaire de ajuste7 sur un cas à solution connue : non prouvé par test. Preuve de remplacement : rejeu de cette revue, rms retrouvés 0,4268 (UV), 0,2309 (UQ4), 0,5221 (SE4), 0,2571 (SW) contre 0,427, 0,231, 0,522, 0,257 dans labo.json.`
- sceau : non scellé (exploratoire)
- rejouer : `cd /Users/hugob/Dev/trajectoires && make labo   # = .venv/bin/python -u pipeline/34_labo_donnees.py > results/labo.log ; réécrit results/labo.json. Contrôle rapide d'un objet seul, sans rien écrire dans le dépôt : script de cette revue /private/tmp/claude-501/s/239419387922/scratchpad/labo-v4/w45/uv.py "2025 UV" (lancé avec .venv/bin/python).`
- résultat : `results/labo.json › objets[i].ajustement`

**Hypothèses.**

- Les valeurs viennent de l'ajustement sur 8 jours avec A2 = 0.

**Limites.**

- Un rejet unique (SE4) a un effet démesuré sur le rms (1,013″ contre 0,522″) ; la décision dépend d'un seuil choisi d'avance, non optimisé.
- Le plancher de 1″ n'a pas de justification chiffrée dans le dépôt.

**Questions du jury.**

- **Qui décide de rejeter ?** Une règle écrite d'avance (yarkovsky.py:43), appliquée sans regarder les mesures : aucun rejet manuel. Elle est identique à candidats.py:mesures_gardees, qui l'applique à l'orbite finale.
- **Pourquoi un plancher de 1″ ?** Pas de justification chiffrée trouvée dans le dépôt : non prouvé. Sans plancher, un rms de 0,23″ donnerait un seuil de 1,0″ et pourrait écarter des mesures correctes.
- **Pourquoi la page dit-elle « 0 rejet » pour SW alors que 48 de ses mesures sont écartées ?** Ce sont deux étapes : 48 mesures « mobile » (type de ligne MPC) sont écartées à la lecture ; l'ajustement de 8 jours n'en rejette aucune de plus. La tuile compte seulement la seconde.
- **Les mesures rejetées sont-elles perdues pour la loi de précision ?** Elles ne servent plus à ajuster, mais elles peuvent servir de vérité plus tard si elles sont postérieures de plus de 0,5 j à la dernière mesure ajustée (26_loi_precision.py:83).

### Réponse du chapitre 4 : « Avec toutes les nuits, l'orbite colle aux mesures à 0,427″ près… » et traduction « comme une pièce de 2 cm vue à 9,7 km »

*zone du haut, bloc « La réponse » et sa ligne d'échelle (index.html:1380,1383 ; échelle : 293-297)* · identifiant `ch4-reponse-chiffree`

**En une phrase.** La phrase résume l'ajustement de l'objet choisi : l'écart typique avec les mesures et son évolution pendant les itérations, puis traduit cet angle en objet familier.

**Ce qui est calculé.** La phrase insère rms_final et le premier et le dernier rms des itérations. La ligne d'échelle convertit l'angle en une pièce de 2 cm : la distance à laquelle 2 cm sous-tendent le même angle. Ce n'est pas l'erreur en kilomètres au niveau de l'astéroïde : celle-ci dépend de sa distance.

**Formule.**

`distance de la pièce = 0,02 m / (angle en radians) = 0,02 / ( s × π / 648 000 ) ;  4 125,3 m pour s = 1″`

| Symbole | Sens |
|---|---|
| s | l'angle en secondes d'arc (ici rms_final = 0,427″) |
| π / 648 000 | une seconde d'arc en radians (4,8481 × 10⁻⁶) |
| 0,02 m | diamètre de la pièce supposée (2 cm) |

**Pas à pas, avec nos valeurs.**

1. 1″ = π/648 000 = 4,8481 × 10⁻⁶ radian. Une pièce de 2 cm sous-tend cet angle à 0,02 / 4,8481 × 10⁻⁶ = 4 125,3 m (constante PIECE_M, index.html:293).
2. Pour 0,427″ : 4 125,3 / 0,427 = 9 661 m, affiché « 9,7 km » (distPiece, m ≥ 1 000 : un chiffre après la virgule en dessous de 10 km).
3. Pour 2025 UQ4 (0,231″) : 4 125,3 / 0,231 = 17 858 m, affiché « 18 km ». Pour SE4 (0,522″) : 7 903 m, « 7,9 km ». Pour SW (0,257″) : 16 052 m, « 16 km ».
4. Phrase affichée pour UV (rms.length = 4 > 1) : « l'écart typique est passé de 0,427″ à 0,427″ en 4 tours de calcul » : voir la fiche sur le rms par itération, ce texte est faux pour cet objet ; la bonne phrase serait « de 14,9″ à 0,427″ en 6 tours ».
5. Distance réelle pour fixer les idées (non affichée par la page) : pour un astéroïde à 0,05 UA (7,5 millions de km), 0,427″ vaut 15,5 km (7,48 × 10⁶ km × 2,07 × 10⁻⁶ rad).

**Algorithme : Mise en phrase de rms_final et traduction d'angle en objet à une distance.** Il lit rms_final, rms_iterations et fabrique une phrase ; il divise 4 125,3 m par l'angle en secondes d'arc pour obtenir la distance d'une pièce.

*Pourquoi lui :* Demande du porteur : qu'un débutant sache ce que vaut 0,4″. Aucune alternative testée.

**Données.** source : Observations optiques brutes du Minor Planet Center (format 80 colonnes), téléchargées le 09/12/2026 ; éphémérides JPL DE440s pour la Terre, le Soleil et les planètes ; 5 objets listés dans configs/labo.json. ; combien : 5 géocroiseurs réels de 2025 (2025 UV, UQ4, SE4, RS5, SW). Ajustement sur les 8 premiers jours de chaque objet : 24, 28, 34, aucune (échec) et 95 mesures. Les cinq font partie des 60 objets d'apprentissage de la loi de précision (configs/loi_precision.json). ; periode : Premières mesures entre le 13/09/2025 et le 20/10/2025 (2025 RS5 le 13/09, SE4 le 21/09, SW le 17/09, UV le 16/10, UQ4 le 20/10). ; nettoyage : À la lecture (src/trajectoires/orbite.py:80-95) sont écartées les lignes de type satellite, radar, mobile (« roving ») et supprimée (colonne 15 dans « sSrRvVxX ») et les stations absentes de ObsCodes. Pour 2025 SW, 48 mesures « mobile » sur 338 sont écartées (labo.json, nettoyage). Pendant l'ajustement, un rejet robuste écarte encore les mesures dont l'écart dépasse 3 écarts typiques robustes (plancher 1″) : 0 mesure pour UV, UQ4 et SW, 1 pour SE4.

**Preuve.**

- code : `/Users/hugob/Dev/artifacts-pages/laboratoire/index.html:1380 — texte de la réponse ; :1383 — echelle(rF) ; :293-297 — PIECE_M, distPiece, piece(), lune(), echelle().`
- code : `pipeline/34_labo_donnees.py:170 — rms_final et rms_iterations.`
- sceau : non scellé (exploratoire)
- rejouer : `cd /Users/hugob/Dev/trajectoires && make labo   # = .venv/bin/python -u pipeline/34_labo_donnees.py > results/labo.log ; réécrit results/labo.json. Contrôle rapide d'un objet seul, sans rien écrire dans le dépôt : script de cette revue /private/tmp/claude-501/s/239419387922/scratchpad/labo-v4/w45/uv.py "2025 UV" (lancé avec .venv/bin/python).`
- résultat : `results/labo.json › objets[0].ajustement.{rms_final, rms_iterations}`

**Hypothèses.**

- Une pièce de 2 cm sert d'unité d'angle familière ; la comparaison suppose l'objet vu de face.

**Limites.**

- Le rapprochement avec une pièce donne un angle, pas une erreur physique.
- Bug de la phrase pour UV (voir fiche rms par itération).
- Le texte du chapitre dit « avec toutes les nuits » alors que l'ajustement porte sur les 8 premiers jours seulement (pas toutes les nuits de l'objet : UV a des mesures jusqu'au 24/12, soit 69 jours).

**Questions du jury.**

- **« Avec toutes les nuits » est-il exact ?** Non : l'ajustement porte sur les 8 premiers jours, soit pour UV 24 des 57 mesures du fichier du MPC. Ce libellé est trop large.
- **0,427″ est-il l'erreur de position de l'astéroïde ?** Non, c'est l'écart aux mesures ajustées. Voir le chapitre 5 pour l'erreur de prédiction, bien plus grande.
- **Pourquoi une pièce de 2 cm ?** Convention de la page. Les pièces d'euro font de 16,25 à 25,75 mm ; 2 cm est un ordre de grandeur, le résultat en km change de ±25 %.
- **La page affiche-t-elle un intervalle ?** Non : pas d'incertitude sur le rms. Le rms d'un seul ajustement n'a pas d'intervalle dans le dépôt.

### Objet observé (sélecteur) et cas où l'ajustement échoue

*sélecteur au-dessus du graphique principal (selObjet, index.html:461-465) et encadré « Aucune orbite n'est ajustée pour cet objet » (index.html:725-730)* · identifiant `ch4-choix-objet-et-echec`

**En une phrase.** Le menu permet de changer d'objet parmi cinq ; pour l'un d'eux (2025 RS5) le calcul d'orbite échoue et la page l'explique.

**Ce qui est calculé.** Le menu choisit l'élément de labo.json › objets, donc un autre ajustement, d'autres résidus et d'autres tuiles. Si l'ajustement a échoué, la page affiche le motif donné par le calcul et propose le premier objet qui a abouti.

**Formule.**

`aucune formule : lecture de labo.json › objets[S.io].ajustement ; si 'erreur' est présent, vue de secours`

| Symbole | Sens |
|---|---|
| S.io | indice de l'objet choisi, mémorisé dans le navigateur (localStorage « labo.io ») |

**Pas à pas, avec nos valeurs.**

1. Les 5 objets viennent de configs/labo.json › objets : 2025 UV, 2025 UQ4, 2025 SE4, 2025 RS5, 2025 SW. Ils font tous partie des 60 objets d'apprentissage de la loi de précision (configs/loi_precision.json).
2. 2025 RS5 : 83 mesures au total, 21 dans les 8 premiers jours (arc 3,97 j, 4 stations). La méthode de Gauss prend la première mesure, celle du milieu (indice 10, à 2,01 j) et la dernière (indice 20, à 3,97 j) : elle ne trouve aucune racine admissible (rejeu de cette revue : racines = 0). L'ajustement renvoie « aucune racine de Gauss ne converge » (initial.py:58-59).
3. Résultat pour la page : aucun résidu, aucune tuile, un encadré avec le motif brut et un bouton « Voir 2025 UV » (premier objet à l'ajustement réussi).
4. Cause plausible : trois instants espacés sur 4 jours seulement ; elle n'a pas été vérifiée plus avant (non prouvé).

**Algorithme : Sélection d'un élément de liste, mémorisation du choix.** Il lit la liste des objets, affiche celui qui est choisi et retient le choix pour la prochaine visite.

*Pourquoi lui :* Montrer plusieurs cas, dont un échec, au lieu d'un seul exemple réussi.

**Données.** source : Observations optiques brutes du Minor Planet Center (format 80 colonnes), téléchargées le 09/12/2026 ; éphémérides JPL DE440s pour la Terre, le Soleil et les planètes ; 5 objets listés dans configs/labo.json. ; combien : 5 géocroiseurs réels de 2025 (2025 UV, UQ4, SE4, RS5, SW). Ajustement sur les 8 premiers jours de chaque objet : 24, 28, 34, aucune (échec) et 95 mesures. Les cinq font partie des 60 objets d'apprentissage de la loi de précision (configs/loi_precision.json). ; periode : Premières mesures entre le 13/09/2025 et le 20/10/2025 (2025 RS5 le 13/09, SE4 le 21/09, SW le 17/09, UV le 16/10, UQ4 le 20/10). ; nettoyage : À la lecture (src/trajectoires/orbite.py:80-95) sont écartées les lignes de type satellite, radar, mobile (« roving ») et supprimée (colonne 15 dans « sSrRvVxX ») et les stations absentes de ObsCodes. Pour 2025 SW, 48 mesures « mobile » sur 338 sont écartées (labo.json, nettoyage). Pendant l'ajustement, un rejet robuste écarte encore les mesures dont l'écart dépasse 3 écarts typiques robustes (plancher 1″) : 0 mesure pour UV, UQ4 et SW, 1 pour SE4.

**Preuve.**

- code : `configs/labo.json — liste des 5 objets.`
- code : `pipeline/34_labo_donnees.py:184-188 — try/except : l'erreur est écrite dans ajustement.erreur (160 caractères).`
- code : `src/trajectoires/initial.py:58-59 — lève RuntimeError('aucune racine de Gauss ne converge').`
- code : `/Users/hugob/Dev/artifacts-pages/laboratoire/index.html:725-730 — vue de secours.`
- test : `tests/test_configs.py::test_labo_et_cibles_aveugle_ne_se_dupliquent_pas — la règle des cibles n'est pas dupliquée dans configs/labo.json.`
- sceau : non scellé (exploratoire)
- rejouer : `cd /Users/hugob/Dev/trajectoires && make labo   # = .venv/bin/python -u pipeline/34_labo_donnees.py > results/labo.log ; réécrit results/labo.json. Contrôle rapide d'un objet seul, sans rien écrire dans le dépôt : script de cette revue /private/tmp/claude-501/s/239419387922/scratchpad/labo-v4/w45/uv.py "2025 UV" (lancé avec .venv/bin/python).`
- résultat : `results/labo.json › objets[3].ajustement.erreur`

**Hypothèses.**

- Les cinq objets sont un échantillon d'illustration, pas un échantillon représentatif : la règle de choix n'est écrite nulle part (non prouvé).

**Limites.**

- 4 objets sur 5 réussissent : 80 % ne donne aucun taux de réussite généralisable.
- Les 5 objets sont dans le jeu d'apprentissage de la loi : les cellules qui les concernent ont servi à ajuster la loi v2 (voir chapitre 5).
- Le motif brut est affiché sans traduction pour un débutant sur cette vue (la traduction « première estimation n'a pas convergé » n'existe qu'au chapitre 6).

**Questions du jury.**

- **Comment ont été choisis ces 5 objets ?** Non prouvé : configs/labo.json donne la liste sans règle. Ils sont dans le jeu d'apprentissage (60 objets), on ne peut donc pas les prendre pour des cas à l'aveugle.
- **Quel est le taux d'échec de l'ajustement de Gauss ?** Sur ces 5 objets, 1 échec (20 %). Sur la loi de précision (26_loi_precision.py), la chaîne diffère (départ de la durée précédente) et exclut 6 calculs d'erreur « NoneType » sur le test (2 objets sur 20), 23 calculs sur 9 objets à l'apprentissage (docs/rapport.md). Pas de taux global publié pour initial.py : non prouvé.
- **Pourquoi échoue-t-il pour RS5 alors que 21 mesures existent ?** Trois mesures prises à 0, 2,0 et 4,0 jours sur 4 jours seulement donnent un polynôme de Lagrange sans racine admissible. Une cause plausible est l'arc court (4 jours) et la géométrie ; non vérifié plus avant.
- **Un utilisateur qui voit RS5 conclut-il à tort ?** L'encadré le dit : « Une seule nuit de mesures ne suffit pas toujours à resserrer l'orbite » ; mais RS5 a 21 mesures sur 4 jours dans la fenêtre, la phrase (« une seule nuit ») est donc discutable pour cet objet.

### Incertitude de l'orbite : covariance formelle, covariance « sandwich » et biais des petits nombres de blocs (Cameron et Miller 2015)

*absent de la page (la page n'affiche aucune incertitude sur l'orbite ajustée) ; explication demandée, liée aux limites du chapitre 4 ; résultats dans docs/decouvertes.md M21 et registry/verdict_honnetete_2026-12-09.json* · identifiant `ch4-sandwich-petits-blocs`

**En une phrase.** Une orbite ajustée vient avec un « halo » d'incertitude ; la formule classique le fait trop petit parce qu'elle croit les erreurs indépendantes, et la correction « sandwich » le fait encore plus petit quand il y a peu de blocs de mesures.

**Ce qui est calculé.** La covariance dit de combien l'orbite peut bouger sans que les mesures le remarquent. La formule formelle suppose que chaque mesure se trompe indépendamment des autres. Or les mesures d'une même station la même nuit partagent leur erreur (pointage, étoiles de référence). La covariance « sandwich » (estimateur robuste par grappes) ne fait pas cette hypothèse : elle regroupe les mesures en blocs (une station, une nuit) et regarde de combien les blocs, pris entiers, poussent l'orbite. Avec peu de blocs, cette estimation est instable et trop petite : c'est le biais des petits nombres de blocs.

**Formule.**

`V_formelle = σ² · A ;  V_sandwich = A · M · A ;  A = (JᵀJ)⁻¹ ;  M = Σ_g s_g·s_gᵀ ;  s_g = J_gᵀ·r_g ;  d² = rᵀ·S⁻¹·r avec S = J_f·V·J_fᵀ + σ²·I ;  couverte à 95 % si d² ≤ 5,991`

| Symbole | Sens |
|---|---|
| J | jacobienne : de combien chaque position calculée change quand on bouge chacune des 6 inconnues |
| A | inverse de JᵀJ : la géométrie des mesures (plus les mesures sont étalées, plus A est petit) |
| σ | écart typique d'une mesure, estimé par le rms de l'ajustement |
| g | un bloc de mesures : même station et même jour julien entier (bascule à midi UTC, candidats.py:156-162) |
| s_g | poussée que le bloc g exerce sur l'orbite : somme sur ses mesures de J × résidu |
| M | somme des poussées en carré ; de rang au plus G, le nombre de blocs |
| d² | distance de Mahalanobis au carré entre la vraie position future et la position prédite, en unités de l'ellipse annoncée |
| 5,991 | quantile à 95 % d'une loi du khi-deux à 2 degrés de liberté |

**Pas à pas, avec nos valeurs.**

1. Principe de la mesure (pipeline/28_honnetete_incertitude.py:56-76) : on ajuste l'orbite sur les L premiers jours ; on garde les mesures réelles postérieures de plus de 0,5 j ; pour chacune on calcule d² avec l'ellipse formelle et avec l'ellipse sandwich ; si l'ellipse à 95 % est honnête, 95 % des d² sont ≤ 5,991.
2. Résultat T2 (verdict_honnetete_2026-12-09.json), couverture moyenne sur les objets : formelle 71,7 % (L = 4 j), 77,4 % (8 j), 80,4 % (16 j) ; sandwich 45,6 %, 61,4 %, 65,7 %. Le sandwich est PIRE que la formelle (H2 réfutée).
3. Effet du nombre de blocs (257 ajustements de 64 objets, recalculé dans cette revue depuis results/honnetete_incertitude.json) : moins de 5 blocs (34 ajustements) : facteur sandwich/formelle médian 0,205 (arrondi à 0,20 dans M21), couverture sandwich 18,9 % ; de 5 à 9 blocs (97) : 0,65 et 45,9 % ; de 10 à 19 (97) : 0,85 et 69,0 % ; 20 blocs ou plus (29) : 1,10 et 92,9 %. Ces chiffres retrouvent exactement ceux de M21 (0,20 et 18,9 % ; 0,65 et 45,9 % ; 0,85 et 69,0 % ; 1,10 et 92,9 %).
4. Même tableau pour l'ellipse formelle : 46,2 % de couverture avec moins de 5 blocs, 94,0 % avec 20 blocs ou plus : la formelle est honnête quand l'arc est long et trop optimiste quand il est court.
5. Pourquoi le sandwich s'effondre avec peu de blocs : la matrice M est une somme de G termes de rang 1 ; avec G < 6 blocs et 6 inconnues elle est de rang G < 6, donc au moins une direction de l'orbite reçoit une variance nulle. De plus les résidus d'un ajustement sont plus petits que les vraies erreurs (l'orbite s'est ajustée sur eux), ce qui sous-estime M. Cameron et Miller (2015) décrivent ce biais et ses remèdes.
6. Remède prévu mais non appliqué : jackknife par bloc (CR3, candidats.py:179-194, testé dans tests/test_candidats.py::test_cr3_egale_le_jackknife_par_refonte) et règle « formelle gonflée tant que blocs < 20 », à préenregistrer sur un tirage neuf (verdict T2, champ « suite »).

**Algorithme : Covariance formelle V = σ²(JᵀJ)⁻¹ contre covariance robuste « sandwich » par blocs station × nuit (CR0, sans correction de petit échantillon).** La formelle suppose des erreurs indépendantes et de même taille. Le sandwich sépare l'estimation en deux « tranches de pain » identiques A = (JᵀJ)⁻¹ de part et d'autre d'une « garniture » M qui mesure la dispersion réelle des erreurs par bloc, sans supposer l'indépendance entre mesures d'un même bloc.

*Pourquoi lui :* Le sandwich est le remède usuel quand les erreurs sont corrélées au sein de groupes. Il a été préenregistré (H2) comme candidat à l'honnêteté ; l'expérience l'a réfuté sur les arcs courts : couverture 45,6 % à 4 jours contre 71,7 % pour la formelle (T2).

| Alternative | Résultat | Pourquoi écartée |
|---|---|---|
| Covariance formelle | couverture à 95 % : 71,7 % (4 j), 77,4 % (8 j), 80,4 % (16 j) ; 87 % à 32 j | trop petite : l'hypothèse « erreurs indépendantes » est fausse ; mais meilleure que le sandwich aux arcs courts |
| Jackknife par bloc (CR3) | construit et testé (tests/test_candidats.py) ; candidat de la tâche B du tournoi des orbites (docs/tournoi.md) | non appliqué à ce test T2, qui était préenregistré avec CR0 ; suite proposée |
| Formelle gonflée d'un facteur appris sur les autres objets | facteur médian 1,94 (L = 2 j), 2,66 (4 j), 0,53 (8 j) : pas constant (docs/tournoi.md) | le facteur passe de gonfler (×2,66 à 4 j) à dégonfler (×0,53 à 8 j) |
| Bootstrap par bloc | désigné par la règle écrite d'avance pour la tâche B du tournoi des orbites (M26, 15 objets), sans écart significatif | coût de calcul sans gain mesuré |

*Référence :* A. C. Cameron et D. L. Miller, « A Practitioner's Guide to Cluster-Robust Inference », Journal of Human Resources, 50(2), 2015, p. 317-372 ; H. White, Econometrica, 48(4), 1980 (estimateur sandwich) ; K.-Y. Liang et S. L. Zeger, Biometrika, 73(1), 1986 (grappes).

**Données.** source : results/honnetete_incertitude.json (pipeline/28), objets de l'univers de la loi de précision (60 apprentissage + 20 test), observations du MPC ; combien : 80 objets annoncés ; 64 ont au moins une ligne exploitable, 257 ajustements (objet × durée de 2 à 32 j) ; couverture évaluée sur les observations postérieures de plus de 0,5 j à l'arc ajusté ; periode : objets découverts de septembre à novembre 2025, vérité jusqu'à fin 2026 ; nettoyage : mêmes règles que le chapitre 4 ; blocs formés des mesures gardées (station, jour julien entier) ; au plus 5 horizons (classes de la loi)

**Preuve.**

- code : `pipeline/28_honnetete_incertitude.py:56-76 — Jf, A, V_form = A·rms², blocs (station, floor(JD UTC)), M = Σ s sᵀ, V_rob = A·M·A, d² = rᵀS⁻¹r.`
- code : `src/trajectoires/candidats.py:156-196 — blocs_station_nuit, covariance_cr0, covariance_cr3 (jackknife), covariance_bootstrap_blocs.`
- code : `registry/verdict_honnetete_2026-12-09.json — H1 tenue, H2 réfutée, « observation_non_prevue » sur le nombre de blocs.`
- test : `tests/test_candidats.py::test_estimateurs_de_blocs_retrouvent_la_formelle_sans_correlation — sans corrélation CR0 et CR3 retrouvent la formelle (rapport de traces entre 0,7 et 1,4).`
- test : `tests/test_candidats.py::test_cr0_et_cr3_voient_la_correlation_dans_un_bloc — avec une erreur commune par bloc, CR0 est plus de 8 fois la formelle ; CR3 ≥ CR0.`
- test : `tests/test_candidats.py::test_cr3_egale_le_jackknife_par_refonte — CR3 égale le jackknife exact par refonte.`
- test : `tests/test_candidats.py::test_ellipse_calibree_couvre_a_95 — une ellipse calibrée couvre 95 % ± 1,5 point.`
- sceau : registry/prereg_honnetete_2026-12-09.json (tag prereg-honnetete) puis verdict_honnetete_2026-12-09.json (tag verdict-T2-honnetete) ; l'effet du nombre de blocs est exploratoire, non préenregistré
- rejouer : `cd /Users/hugob/Dev/trajectoires && make honnetete   # long ; réécrit results/honnetete_incertitude.json (sha256 attendu 375ea6b4…)`
- résultat : `results/honnetete_incertitude.json ; registry/verdict_honnetete_2026-12-09.json`

**Hypothèses.**

- Une mesure future est la vérité à son propre bruit près : modélisé par σ²·I avec σ = rms de l'ajustement (28:74).
- La nuit est le jour julien entier : le jour julien bascule à midi UTC, donc une nuit d'observatoire d'Asie ou du Pacifique peut être coupée en deux blocs (candidats.py:156-162). Effet non mesuré.

**Limites.**

- Le chiffre « le facteur sandwich/formelle est inférieur à 1 pour 70 % des ajustements » du registre se retrouve à 73,5 % (257 ajustements) ou 67,8 % (durées 4, 8, 16 j) : écart d'arrondi non expliqué.
- L'effet du nombre de blocs est une observation après coup, non testée par la règle écrite d'avance.
- Seule la variante CR0 a été jugée en T2 ; CR3 (jackknife) n'a pas été jugée sur ce test.
- La page ne montre aucune incertitude sur l'orbite : cette fiche répond à la demande de documentation, pas à un élément affiché.

**Questions du jury.**

- **Qu'est-ce qui prouve que le sandwich souffre du petit nombre de blocs et pas d'autre chose ?** Le gradient est monotone avec G : couverture sandwich 18,9 % (moins de 5 blocs), 45,9 %, 69,0 %, 92,9 % (20 blocs ou plus), rejouée dans cette revue. Les blocs sont aussi liés à la durée L, donc l'effet est confondu avec l'arc (médiane de 5 blocs à L = 2 j et de 14 à L = 32 j). Non prouvé : pas de test à L fixe.
- **Pourquoi 20 blocs ?** Seuil lu sur les données (29 ajustements à 20 blocs ou plus, couverture 92,9 %), donc empirique et exploratoire. Cameron et Miller (2015) décrivent le biais à la baisse de l'estimateur par grappes quand les grappes sont peu nombreuses ; nous n'avons pas comparé notre seuil à ce qu'ils recommandent (non prouvé).
- **La formelle trop petite n'est-elle pas due à la covariance seule ?** Non : l'ellipse annoncée est J·V·Jᵀ + σ²·I ; la couverture dépend aussi de la linéarisation de la prédiction (valable à courte échéance, pas au-delà) et de la vérité bruitée. Ces trois causes ne sont pas séparées (T2 teste l'ensemble).
- **Quelle est la puissance du test T2 ?** Elle n'est pas calculée dans le registre. Les couvertures sont des moyennes sur 41 à 53 objets par durée ; les intervalles bootstrap (4 000 tirages) sont larges : formelle à 16 j 70,7 à 89,1 %, robuste à 8 j 48,7 à 74,6 %.
- **Pourquoi la couverture formelle monte-t-elle à 94 % avec 20 blocs ou plus ?** Ces 29 ajustements ont au moins 20 blocs (donc des arcs longs, la médiane de blocs étant de 14 à L = 32 j) ; l'orbite est mieux contrainte et le bruit blanc plus plausible. Mesuré : 94,0 % de couverture formelle. Explication non testée. Cela relativise le titre M21 : l'excès de confiance de la formelle est surtout un problème d'arcs courts.
