# Chapitre 7 : Des pixels à l’orbite

24 fiches. Écrites et vérifiées contre le code par un agent en lecture seule, fusionnées par l’orchestratrice. Les corrections faites après coup sont dans [ecarts.md](ecarts.md), qui fait foi.

### Si on nourrit notre calcul d'orbite avec nos propres mesures sur les pixels, prédit-on mieux qu'avec les positions du MPC ? (question, réponse et « À retenir »)

*graphique principal* · identifiant `orbite-principe-et-reponse`

**En une phrase.** On fait tourner deux fois la même machine à calculer une orbite sur la même fenêtre de 7 jours, une fois avec les positions que nous avons mesurées nous-mêmes sur les images du télescope, une fois avec celles des autres observatoires (le MPC), puis on regarde laquelle devine le mieux où sera l'astéroïde plus tard.

**Ce qui est calculé.** Pour un astéroïde connu, on retient ses positions des 7 premiers jours d'une fenêtre de poses ZTF. On ajuste une orbite sur ces positions, puis on prédit sa position aux dates des poses suivantes (jusqu'à environ 70 jours plus tard) et on la compare à celle de JPL Horizons, notre vérité. Pour chaque objet, on garde la médiane de ces écarts, en secondes d'arc, pour nos pixels et pour le MPC. Réponse du chapitre : sur 10 objets tirés au sort, 2 seulement vont jusqu'au bout, un pour nos pixels, un pour le MPC : ce n'est pas concluant. Mots de base : une pose est une photo du ciel prise par le télescope ZTF (Californie) ; le MPC (Minor Planet Center) est l'organisme qui rassemble les positions d'astéroïdes mesurées par les observatoires du monde ; JPL Horizons est le service de la NASA qui calcule la position vraie d'un astéroïde ; une seconde d'arc (″) est 1/3 600 de degré, à peu près une pièce de 2 cm vue à 4 km ; la médiane est la valeur du milieu quand on range les nombres.

**Formule.**

`E(objet, source) = médiane sur les poses k après la fenêtre de  d( position prédite avec les positions de la source à t_k , position Horizons à t_k )  ;  r(objet) = E(objet, nos pixels) / E(objet, MPC)  ;  r < 1 : nos pixels gagnent`

| Symbole | Sens |
|---|---|
| E | erreur de prédiction d'un objet, en secondes d'arc (″), médiane sur toutes ses poses après la fenêtre d'ajustement |
| source | d'où viennent les positions qui nourrissent l'orbite : « nos pixels » (nous les mesurons) ou « MPC » (positions publiées par les observatoires) |
| t_k | instant de la k-ième pose ZTF postérieure à la fenêtre ; les deux sources sont jugées exactement aux mêmes instants |
| d | distance angulaire sur le ciel entre deux positions, en ″ |
| r | rapport des erreurs ; au-dessus de 1, le MPC fait mieux |

**Pas à pas, avec nos valeurs.**

1. 1. Le tirage au sort désigne 10 objets parmi 22 candidats (graine 20261210). Je l'ai refait : 1999 NN11, 1995 UX5, 1989 KF, 2001 OV60, Quintenmatsijs, Davidvito, Sveta, Boyan, Vaasa, Starr (pipeline/43:37-38).
2. 2. Pour chaque objet, on mesure nos positions sur les poses ZTF de la fenêtre de 7 jours et on prend celles du MPC sur la même fenêtre. Il faut au moins 6 positions de chaque côté et au moins une pose à prédire (pipeline/43:26).
3. 3. Quintenmatsijs : 6 positions à nous, 26 au MPC (6 stations), 31 poses à prédire jusqu'à J+70,88. Erreur médiane : 117,14″ pour nous, 230,32″ pour le MPC. Rapport r = 117,1379 / 230,3186 = 0,509 : nos pixels gagnent (environ 2 fois mieux).
4. 4. Vaasa : 6 positions à nous, 25 au MPC (5 stations), 27 poses à prédire jusqu'à J+69,8. Erreur médiane : 33,50″ pour nous, 13,60″ pour le MPC. Rapport r = 33,498 / 13,5991 = 2,463 : le MPC gagne (2,5 fois mieux).
5. 5. Les 8 autres objets sont écartés (voir la fiche des raisons) : 1 pour nous, 1 pour le MPC, donc « non concluante ».
6. 6. Hors tirage, Cindygraber (essai exploratoire) donne 26,6″ contre 123,0″ (r = 0,217). Avec lui, nos pixels font mieux sur 2 objets sur 3 : un indice, pas une preuve.

**Algorithme : Orbite par méthode de Gauss, puis moindres carrés (corrections différentielles) avec propagation N-corps.** La méthode de Gauss déduit une première orbite de trois positions seulement (la première, la médiane, la dernière). Elle peut donner plusieurs solutions possibles, appelées racines. Chaque racine sert de départ à un ajustement par moindres carrés, qui corrige les 6 nombres de l'état (position et vitesse dans l'espace) jusqu'à coller à toutes les positions mesurées. On garde la racine dont l'écart résiduel (rms) est le plus petit. L'orbite est ensuite propagée dans le temps par intégration numérique, en comptant l'attraction des planètes et un terme relativiste.

*Pourquoi lui :* Le tournoi des orbites (15 objets, arcs d'une nuit) a montré qu'à 24 h Gauss + corrections différentielles est indiscernable des méthodes lourdes : erreur médiane tous horizons 94″ contre 68″ (grille), 110″ (MCMC), 73″ (LOV), aucune paire d'orbites significative, pour 1 s de calcul contre 124 s pour la grille (docs/tournoi.md §2 et §6). Limite mesurée : à 3 h Gauss ne trouve aucune racine pour 5 objets sur 15. Sur nos arcs ZTF de 7 jours, 4 objets sur 10 échouent (3 « infs or NaNs », 1 sans racine) : la cause exacte n'est pas prouvée, aucune trace n'a été gardée (pipeline/43:24 coupe le message à 150 caractères).

| Alternative | Résultat | Pourquoi écartée |
|---|---|---|
| Grille adaptative sur la région admissible (candidat 7) | erreur médiane 68″ [27 ; 237] à 24 h, 124 s de calcul, 0 % d'échec à 3 h (docs/tournoi.md §2) | même précision que Gauss à 24 h, 100 fois plus lente ; pensée pour des arcs très courts, pas pour 6 positions sur 7 jours. Elle est citée comme piste de départ plus robuste (docs/chaine-images.md, « Suite »), non testée sur les pixels. |
| MCMC (candidat 8) | 110″ [39 ; 376] à 24 h, 43 s, 0 % d'échec à 3 h | plus lent, centre indiscernable de Gauss à 24 h ; désigné « gagnant » par la règle écrite mais de façon fragile (docs/tournoi.md §4) |
| Grand cercle / extrapolation linéaire (candidats 2 et 1) | 1 075″ et 1 123″ à 24 h tous horizons, soit 11 à 16 fois plus d'erreur que Gauss + DC | pas d'orbite physique : ils ne peuvent pas prédire à 70 jours (ils ne battent les orbites qu'à 3 h) |

*Référence :* Gauss, C. F. (1809), Theoria motus corporum coelestium in sectionibus conicis solem ambientium ; Milani, A. et Gronchi, G. F. (2010), Theory of Orbit Determination, Cambridge University Press.

**Données.** source : images ZTF (découpes de 15′ servies par IRSA), positions MPC (observations OBS80 de l'API du MPC), vérité JPL Horizons vue de la station I41, magnitudes SkyBoT ; combien : 22 candidats, 10 tirés, 2 suivis jusqu'à la prédiction ; plus Cindygraber hors tirage : 30 poses ZTF dont 28 assez profondes, 26 mesurées ; periode : poses du 26/11/2025 au 08/02/2026 (jd 2461005,5 à 2461080,5, configs/orbite_pixels.json) ; ajustement sur les 7 premiers jours ; nettoyage : poses gardées : pose de 30 s, seeing < 3″, profondeur limite supérieure à V + 1 magnitude (pipeline/42:95-100) ; mesure écartée si une autre source est à moins de 3″ du candidat (« ambigu ») ; positions MPC prises dans la même fenêtre (pipeline/42:125)

**Preuve.**

- code : `pipeline/42_orbite_depuis_pixels.py:87-137 — suivre() : poses ZTF de la fenêtre, mesure sur chaque pose, ajustement sur les 7 premiers jours, prédiction des poses suivantes, base MPC`
- code : `pipeline/42_orbite_depuis_pixels.py:109-113 — fenêtre d'ajustement t0 + duree_ajustement_j (7 j) ; les poses après la fenêtre servent à la prédiction ; vérité = Horizons à l'instant de chaque pose`
- code : `pipeline/42_orbite_depuis_pixels.py:119-128 — base MPC : mêmes dates, même chaîne ajuste_et_predit, mêmes poses cibles (en_obs(verite_apres))`
- code : `pipeline/42_orbite_depuis_pixels.py:74-84 — ajuste_et_predit : orbite_initiale puis intégration integre7 aux instants cibles, résidus en secondes d'arc`
- code : `src/trajectoires/initial.py:39-59 — Gauss sur trois mesures espacées, ajustement de chaque racine, garde le rms le plus bas ; lève « aucune racine de Gauss ne converge »`
- code : `src/trajectoires/yarkovsky.py:34-48 — ajuste7 : Gauss-Newton sur 6 paramètres (A2 fixé à 0), rejet à 3 σ à partir de l'itération 2`
- code : `src/trajectoires/orbite.py:122-137 et :140-147 — résidus (RA·cosδ, δ) en secondes d'arc ; intégrateur DOP853, rtol 1e-11`
- code : `pipeline/43_replication_orbite_pixels.py:11-13 — charge le préenregistrement et refuse de tourner si un des 5 fichiers scellés a changé (sha256)`
- code : `pipeline/43_replication_orbite_pixels.py:17-32 — un_objet : suit l'objet, applique la règle d'exclusion, rend les médianes d'erreur`
- test : `tests/test_gel.py::test_fichier_scelle[pipeline/42_orbite_depuis_pixels.py] (idem [pipeline/43_replication_orbite_pixels.py], [pipeline/46_reprise_orbite_pixels.py], [src/trajectoires/images.py], [src/trajectoires/initial.py]) — chaque script scellé garde l'empreinte écrite dans le registre`
- test : `tests/test_registre.py::test_empreinte[prereg_orbite_pixels_2026-12-09.json-…] (idem verdict, additif, résultat de reprise) — un fichier du registre ne se réécrit pas sans que le test casse`
- test : `tests/test_configs.py::test_config_valide_et_sourcee[orbite_pixels] et ::test_scripts_migres_lisent_leur_config[42_orbite_depuis_pixels] — la config est valide et le script la lit`
- test : `AUCUN test ne vérifie le calcul numérique des objets (orbite, Wilcoxon, bootstrap) : il est prouvé par le gel du code et par le rejeu des résultats, pas par un test unitaire`
- sceau : registry/prereg_orbite_pixels_2026-12-09.json (tag git prereg-orbite-pixels, commit 667fbbd, 09/12/2026 17:42:30 +01:00, poussé avant le téléchargement des objets tirés) ; verdict registry/verdict_orbite_pixels_2026-12-09.json (tag verdict-orbite-pixels, 49e111b) ; additif registry/additif_orbite_pixels_reprise_2026-12-09.json (tag additif-orbite-pixels-reprise, 32a0ed0) ; résultat de la reprise registry/resultat_reprise_orbite_pixels_2026-12-09.json (commit 28fa7d7, sans tag). L'horodatage est celui de l'horloge locale de git, pas celui d'un tiers (docs/decouvertes.md, priorité 2 des questions ouvertes).
- rejouer : `.venv/bin/python pipeline/43_replication_orbite_pixels.py puis .venv/bin/python pipeline/46_reprise_orbite_pixels.py (depuis /Users/hugob/Dev/trajectoires ; réseau IRSA, JPL et MPC requis ; ATTENTION : ces commandes ÉCRASENT results/orbite_pixels_replication.json et results/orbite_pixels_reprise.json, qui portent les empreintes scellées. Pas de cible make pour les pixels vers l'orbite.)`
- résultat : `results/orbite_pixels_replication.json (1re passe), results/orbite_pixels_reprise.json (après reprise = orbite_replication.json de la page, avec NaN remplacé par null), results/orbite_pixels/<numéro>.json (détail pose par pose), registry/verdict_orbite_pixels_2026-12-09.json`

**Hypothèses.**

- Les deux sources sont jugées sur les mêmes poses, avec la même chaîne : seule la provenance des positions change (pipeline/42:113 et :126 passent la même liste verite_apres).
- Horizons sert de vérité parce qu'il est calculé par un autre centre (le JPL) que notre chaîne ; l'unité statistique est l'objet, car les poses d'un même objet se ressemblent.
- La médiane (et non la moyenne) résume les poses d'un objet : l'erreur grandit vite avec le temps, une moyenne serait dominée par les dernières poses.

**Limites.**

- 2 objets sur 10 : aucun test statistique n'est possible (6 exigés par le préenregistrement).
- Même fenêtre ne veut pas dire même nombre de positions : le MPC apporte 13 à 35 positions de 2 à 6 stations, nous 3 à 6 sur la seule station ZTF (I41). On n'a pas testé un MPC réduit à 6 positions : non prouvé ce que cela donnerait.
- Notre détection est guidée : on cherche l'astre à moins de 4″ de la position Horizons (pipeline/42:62). Notre justesse de mesure est donc celle d'un objet connu qu'on retrouve, pas celle d'une découverte à l'aveugle.
- Objets numérotés de la ceinture principale, V ≤ 18 : plus faciles qu'un géocroiseur. Une seule fenêtre de 7 jours par objet.
- Le résultat d'un objet retenu dépend de pannes réseau aléatoires : voir la fiche sur la cadence de ZTF (Quintenmatsijs a perdu 4 poses de sa fenêtre sur 10 à cause d'erreurs HTTP 503).

**Questions du jury.**

- **Vous comparez 6 positions à 25 : la comparaison est-elle équitable ?** Elle est équitable sur la fenêtre (mêmes jours), pas sur le nombre de points. C'est volontaire : le cas d'usage est une station seule contre le monde. Mais le point n'a pas été isolé : le rms d'ajustement est de 0,013 à 0,040″ pour nous contre 0,08 à 0,32″ pour le MPC (results/orbite_pixels/*.json), et aucun essai « MPC limité à 6 positions » n'a été fait. Non prouvé que le gain vient de la qualité plutôt que de la géométrie des dates.
- **Un objet de chaque côté : qu'est-ce que cela prouve ?** Rien sur la question posée, et le registre le dit : H1 « non concluante : 2 objets retenus sur 10, 6 exigés ». Le rapport médian (1,12) et sa fourchette (0,51 à 2,46) ne servent qu'à décrire.
- **La vérité Horizons est-elle indépendante des positions du MPC ?** Pas strictement : le JPL ajuste ses orbites sur des observations qui passent par le MPC, donc Horizons est plus proche d'une orbite nourrie du MPC que d'une orbite nourrie de nos seules poses. Si l'effet existe, il joue contre nos pixels : notre avantage sur Cindygraber et Quintenmatsijs serait sous-estimé. Non quantifié ; le test T3 (vérité indépendante) portait sur une autre chaîne.
- **Pourquoi la médiane de l'erreur et pas la pire erreur ?** Choix écrit dans le préenregistrement (« unité : l'objet, erreur de prédiction médiane »). La pire erreur raconte autre chose : pour Vaasa, nos pixels font 59,7″ au pire contre 34,4″ pour le MPC (results/orbite_pixels_reprise.log) ; pour Cindygraber 82″ contre 385″.

### Un seul objet favorable. (7605) Cindygraber est le seul objet suivi hors réplication… (encart au-dessus du graphique)

*graphique principal* · identifiant `orbite-encart-un-seul-objet-favorable`

**En une phrase.** Avant la grande expérience sur 10 objets, on avait essayé sur un seul astéroïde, Cindygraber, et nos pixels y gagnaient largement : l'encart rappelle que ce premier succès ne compte pas comme preuve.

**Ce qui est calculé.** Rien de nouveau : l'encart reprend le résultat de results/orbite_pixels.json. Sur 20 poses après la fenêtre, l'erreur médiane est de 26,6″ pour nos pixels et de 123,0″ pour le MPC, donc le texte conclut « raison à nos pixels ».

**Formule.**

`gagne = médiane(erreurs nos pixels) < médiane(erreurs MPC)  →  26,6375″ < 123,007″`

| Symbole | Sens |
|---|---|
| médiane | valeur du milieu des 20 erreurs de prédiction (moyenne des 10e et 11e quand on les range) |

**Pas à pas, avec nos valeurs.**

1. 1. 20 prédictions de nos pixels, rangées : la 10e vaut 25,1277″ et la 11e 28,1473″ ; médiane = (25,1277 + 28,1473) / 2 = 26,6375″.
2. 2. 20 prédictions du MPC : la 10e vaut 115,9328″ et la 11e 130,0813″ ; médiane = 123,007″.
3. 3. Nos pixels < MPC, donc l'encart écrit « raison à nos pixels ». Le rapport vaut 26,6375 / 123,007 = 0,217, soit 4,6 fois moins d'erreur.
4. 4. Pourquoi « favorable » : 6 poses mesurées en 6 jours, un cas où la chaîne marche. Sur 3 objets suivis (Cindygraber, Quintenmatsijs, Vaasa), 2 donnent raison à nos pixels.

**Algorithme : Orbite par méthode de Gauss, puis moindres carrés (corrections différentielles) avec propagation N-corps.** La méthode de Gauss déduit une première orbite de trois positions seulement (la première, la médiane, la dernière). Elle peut donner plusieurs solutions possibles, appelées racines. Chaque racine sert de départ à un ajustement par moindres carrés, qui corrige les 6 nombres de l'état (position et vitesse dans l'espace) jusqu'à coller à toutes les positions mesurées. On garde la racine dont l'écart résiduel (rms) est le plus petit. L'orbite est ensuite propagée dans le temps par intégration numérique, en comptant l'attraction des planètes et un terme relativiste.

*Pourquoi lui :* Le tournoi des orbites (15 objets, arcs d'une nuit) a montré qu'à 24 h Gauss + corrections différentielles est indiscernable des méthodes lourdes : erreur médiane tous horizons 94″ contre 68″ (grille), 110″ (MCMC), 73″ (LOV), aucune paire d'orbites significative, pour 1 s de calcul contre 124 s pour la grille (docs/tournoi.md §2 et §6). Limite mesurée : à 3 h Gauss ne trouve aucune racine pour 5 objets sur 15. Sur nos arcs ZTF de 7 jours, 4 objets sur 10 échouent (3 « infs or NaNs », 1 sans racine) : la cause exacte n'est pas prouvée, aucune trace n'a été gardée (pipeline/43:24 coupe le message à 150 caractères).

| Alternative | Résultat | Pourquoi écartée |
|---|---|---|
| Grille adaptative sur la région admissible (candidat 7) | erreur médiane 68″ [27 ; 237] à 24 h, 124 s de calcul, 0 % d'échec à 3 h (docs/tournoi.md §2) | même précision que Gauss à 24 h, 100 fois plus lente ; pensée pour des arcs très courts, pas pour 6 positions sur 7 jours. Elle est citée comme piste de départ plus robuste (docs/chaine-images.md, « Suite »), non testée sur les pixels. |
| MCMC (candidat 8) | 110″ [39 ; 376] à 24 h, 43 s, 0 % d'échec à 3 h | plus lent, centre indiscernable de Gauss à 24 h ; désigné « gagnant » par la règle écrite mais de façon fragile (docs/tournoi.md §4) |
| Grand cercle / extrapolation linéaire (candidats 2 et 1) | 1 075″ et 1 123″ à 24 h tous horizons, soit 11 à 16 fois plus d'erreur que Gauss + DC | pas d'orbite physique : ils ne peuvent pas prédire à 70 jours (ils ne battent les orbites qu'à 3 h) |

*Référence :* Gauss, C. F. (1809), Theoria motus corporum coelestium in sectionibus conicis solem ambientium ; Milani, A. et Gronchi, G. F. (2010), Theory of Orbit Determination, Cambridge University Press.

**Données.** source : results/orbite_pixels.json (copie identique dans la page) ; combien : 1 objet, 28 poses assez profondes, 26 mesurées, 6 dans la fenêtre d'ajustement, 20 prédictions, 23 positions MPC (5 stations : D29, F51, R17, T08, W68) ; periode : poses du 26/11/2025 au 08/02/2026, ajustement sur 5,958 jours ; nettoyage : 2 poses sur 28 sans détection appariée (20251221505232 et 20260206317500) ; aucune mesure ambiguë

**Preuve.**

- code : `configs/orbite_pixels.json:1-21 — objet 7605, fenêtre, 7 jours d'ajustement, seuils`
- code : `pipeline/42_orbite_depuis_pixels.py:140-141 — suivre() lancé sans argument = Cindygraber`
- code : `pipeline/42_orbite_depuis_pixels.py:87-137 — suivre() : poses ZTF de la fenêtre, mesure sur chaque pose, ajustement sur les 7 premiers jours, prédiction des poses suivantes, base MPC`
- code : `pipeline/42_orbite_depuis_pixels.py:109-113 — fenêtre d'ajustement t0 + duree_ajustement_j (7 j) ; les poses après la fenêtre servent à la prédiction ; vérité = Horizons à l'instant de chaque pose`
- code : `pipeline/42_orbite_depuis_pixels.py:119-128 — base MPC : mêmes dates, même chaîne ajuste_et_predit, mêmes poses cibles (en_obs(verite_apres))`
- test : `tests/test_gel.py::test_fichier_scelle[pipeline/42_orbite_depuis_pixels.py] (idem [pipeline/43_replication_orbite_pixels.py], [pipeline/46_reprise_orbite_pixels.py], [src/trajectoires/images.py], [src/trajectoires/initial.py]) — chaque script scellé garde l'empreinte écrite dans le registre`
- test : `tests/test_configs.py::test_config_valide_et_sourcee[orbite_pixels] et ::test_scripts_migres_lisent_leur_config[42_orbite_depuis_pixels] — la config est valide et le script la lit`
- test : `AUCUN test ne vérifie le calcul numérique des objets (orbite, Wilcoxon, bootstrap) : il est prouvé par le gel du code et par le rejeu des résultats, pas par un test unitaire`
- sceau : non scellé (exploratoire) : pipeline/42 et results/orbite_pixels.json datent du commit 86f4874 (17:40:11), avant le préenregistrement de la réplication (commit 667fbbd, 17:42:30)
- rejouer : `.venv/bin/python pipeline/42_orbite_depuis_pixels.py (depuis /Users/hugob/Dev/trajectoires ; réseau requis sauf cache data/external/ztf ; écrit results/orbite_pixels.json ; pas de cible make)`
- résultat : `results/orbite_pixels.json › prediction, base_mpc.err_horizons`

**Hypothèses.**

- Cindygraber est exclu du tirage de la réplication (prereg « origine »), pour ne pas compter deux fois le même objet.

**Limites.**

- Un seul objet : le préenregistrement parle de « un seul objet, aucun degré de liberté ».
- L'objet a été suivi avant la règle du jeu : aucun critère n'avait été écrit pour lui, la fenêtre de 7 jours a été fixée sur lui puis reprise telle quelle pour les 10 autres.
- Pas de nouveau calcul sur le MPC avec le même nombre de points : 23 positions MPC contre 6 des nôtres.

**Questions du jury.**

- **N'avez-vous pas choisi Cindygraber parce qu'il marchait ?** Les documents ne le montrent pas : l'essai exploratoire a été fait sur un objet seul (commit 86f4874) puis la réplication a été préenregistrée sans lui (commit 667fbbd). Mais le choix de cet objet n'est pas décrit dans le registre : non prouvé qu'il n'y a pas eu de tâtonnement.
- **Le document dit « 6 mesures pour 6 paramètres, donc aucun degré de liberté ». Est-ce exact ?** Non. Chaque position donne deux nombres (ascension droite et déclinaison, src/trajectoires/orbite.py:134-135), donc 6 positions font 12 nombres pour 6 inconnues : 6 degrés de liberté. Zéro degré de liberté correspond à 3 positions : l'objet 1989 KF (3 positions) a un rms de 0,0 exactement (results/orbite_pixels/17430.json). Cindygraber est faible (rms 0,0127″) mais pas vide.
- **Pourquoi 82″ au pire pour nos pixels alors que la médiane est de 27″ ?** L'erreur croît comme une puissance de l'horizon : 0,2″ à J+9, 3,7″ à J+25, 25″ à J+49, 82″ à J+74. La médiane de 20 poses est tirée vers le bas par les huit premières. La comparaison au MPC (123″ médian, 385″ au pire) garde le même rapport d'environ 4,7.

### Les objets suivis jusqu'à la prédiction

*graphique principal* · identifiant `orbite-graphique-objets-suivis`

**En une phrase.** Pour chaque astéroïde suivi jusqu'au bout, deux barres : l'erreur de la prédiction faite avec nos pixels (bleu) et celle faite avec les positions du MPC (orange) ; la plus courte gagne.

**Ce qui est calculé.** Trois lignes : Cindygraber (exploratoire, hors tirage), Quintenmatsijs et Vaasa (réplication). La longueur de chaque barre est l'erreur médiane de prédiction de l'objet, en secondes d'arc, mesurée contre JPL Horizons. La valeur la plus juste de chaque paire est en gras. L'axe horizontal part de 0 et monte jusqu'à 1,04 fois la plus grande valeur.

**Formule.**

`longueur de barre = E(objet, source) en ″ ; échelle linéaire de 0 à 1,04 × max(E) ; en gras : min(E_nous, E_MPC)`

| Symbole | Sens |
|---|---|
| E | erreur de prédiction médiane de l'objet (voir la fiche principe) |
| 1,04 | marge de 4 % pour que la plus longue barre et son étiquette tiennent dans le cadre (index.html, drawRep) |

**Pas à pas, avec nos valeurs.**

1. 1. Cindygraber : nous 26,6375″ (affiché 26,6″), MPC 123,007″ (affiché 123″) : bleu gagne. Médianes de 20 poses.
2. 2. Quintenmatsijs : nous 117,1379″ (117″), MPC 230,3186″ (230″) : bleu gagne, rapport 0,509.
3. 3. Vaasa : nous 33,498″ (33,5″), MPC 13,5991″ (13,6″) : orange gagne, rapport 2,463.
4. 4. Échelle : max = 230,3186″, donc axe jusqu'à 230,3186 × 1,04 = 239,5″.
5. 5. Compte : bleu gagne 2 fois sur 3. Le texte « À retenir » ajoute : « sur si peu d'objets, aucune conclusion ne tient ».

**Algorithme : Orbite par méthode de Gauss, puis moindres carrés (corrections différentielles) avec propagation N-corps.** La méthode de Gauss déduit une première orbite de trois positions seulement (la première, la médiane, la dernière). Elle peut donner plusieurs solutions possibles, appelées racines. Chaque racine sert de départ à un ajustement par moindres carrés, qui corrige les 6 nombres de l'état (position et vitesse dans l'espace) jusqu'à coller à toutes les positions mesurées. On garde la racine dont l'écart résiduel (rms) est le plus petit. L'orbite est ensuite propagée dans le temps par intégration numérique, en comptant l'attraction des planètes et un terme relativiste.

*Pourquoi lui :* Le tournoi des orbites (15 objets, arcs d'une nuit) a montré qu'à 24 h Gauss + corrections différentielles est indiscernable des méthodes lourdes : erreur médiane tous horizons 94″ contre 68″ (grille), 110″ (MCMC), 73″ (LOV), aucune paire d'orbites significative, pour 1 s de calcul contre 124 s pour la grille (docs/tournoi.md §2 et §6). Limite mesurée : à 3 h Gauss ne trouve aucune racine pour 5 objets sur 15. Sur nos arcs ZTF de 7 jours, 4 objets sur 10 échouent (3 « infs or NaNs », 1 sans racine) : la cause exacte n'est pas prouvée, aucune trace n'a été gardée (pipeline/43:24 coupe le message à 150 caractères).

| Alternative | Résultat | Pourquoi écartée |
|---|---|---|
| Grille adaptative sur la région admissible (candidat 7) | erreur médiane 68″ [27 ; 237] à 24 h, 124 s de calcul, 0 % d'échec à 3 h (docs/tournoi.md §2) | même précision que Gauss à 24 h, 100 fois plus lente ; pensée pour des arcs très courts, pas pour 6 positions sur 7 jours. Elle est citée comme piste de départ plus robuste (docs/chaine-images.md, « Suite »), non testée sur les pixels. |
| MCMC (candidat 8) | 110″ [39 ; 376] à 24 h, 43 s, 0 % d'échec à 3 h | plus lent, centre indiscernable de Gauss à 24 h ; désigné « gagnant » par la règle écrite mais de façon fragile (docs/tournoi.md §4) |
| Grand cercle / extrapolation linéaire (candidats 2 et 1) | 1 075″ et 1 123″ à 24 h tous horizons, soit 11 à 16 fois plus d'erreur que Gauss + DC | pas d'orbite physique : ils ne peuvent pas prédire à 70 jours (ils ne battent les orbites qu'à 3 h) |

*Référence :* Gauss, C. F. (1809), Theoria motus corporum coelestium in sectionibus conicis solem ambientium ; Milani, A. et Gronchi, G. F. (2010), Theory of Orbit Determination, Cambridge University Press.

**Données.** source : results/orbite_pixels.json (Cindygraber, médiane de prediction[].err_horizons et de base_mpc.err_horizons) et orbite_replication.json (objets[].err_pred_nous, err_pred_mpc) ; combien : 3 objets sur les 11 suivis ou tirés (10 tirés + Cindygraber) ; periode : poses du 26/11/2025 au 08/02/2026 ; nettoyage : n'affiche que les objets dont les deux erreurs sont des nombres (index.html:1433, replData) ; les écartés sont dans la liste du dessous

**Preuve.**

- code : `index.html:1444-1449 — repGroupes : Cindygraber (médiane des lignes de orbiteStats) + chaque objet retenu de la réplication`
- code : `index.html:1450-1467 — drawRep : barres, gras du gagnant, axe linéaire`
- code : `pipeline/43_replication_orbite_pixels.py:28-32 — err_pred_nous = médiane des erreurs des poses prédites ; err_pred_mpc = médiane des erreurs de la base MPC`
- code : `pipeline/42_orbite_depuis_pixels.py:112-128 — erreurs nous et MPC contre Horizons`
- test : `tests/test_gel.py::test_fichier_scelle[pipeline/42_orbite_depuis_pixels.py] (idem [pipeline/43_replication_orbite_pixels.py], [pipeline/46_reprise_orbite_pixels.py], [src/trajectoires/images.py], [src/trajectoires/initial.py]) — chaque script scellé garde l'empreinte écrite dans le registre`
- test : `tests/test_registre.py::test_empreinte[prereg_orbite_pixels_2026-12-09.json-…] (idem verdict, additif, résultat de reprise) — un fichier du registre ne se réécrit pas sans que le test casse`
- test : `tests/test_configs.py::test_config_valide_et_sourcee[orbite_pixels] et ::test_scripts_migres_lisent_leur_config[42_orbite_depuis_pixels] — la config est valide et le script la lit`
- test : `AUCUN test ne vérifie le calcul numérique des objets (orbite, Wilcoxon, bootstrap) : il est prouvé par le gel du code et par le rejeu des résultats, pas par un test unitaire`
- sceau : registry/prereg_orbite_pixels_2026-12-09.json (tag git prereg-orbite-pixels, commit 667fbbd, 09/12/2026 17:42:30 +01:00, poussé avant le téléchargement des objets tirés) ; verdict registry/verdict_orbite_pixels_2026-12-09.json (tag verdict-orbite-pixels, 49e111b) ; additif registry/additif_orbite_pixels_reprise_2026-12-09.json (tag additif-orbite-pixels-reprise, 32a0ed0) ; résultat de la reprise registry/resultat_reprise_orbite_pixels_2026-12-09.json (commit 28fa7d7, sans tag). L'horodatage est celui de l'horloge locale de git, pas celui d'un tiers (docs/decouvertes.md, priorité 2 des questions ouvertes). Cindygraber : non scellé (exploratoire) : pipeline/42 et results/orbite_pixels.json datent du commit 86f4874 (17:40:11), avant le préenregistrement de la réplication (commit 667fbbd, 17:42:30).
- rejouer : `.venv/bin/python pipeline/43_replication_orbite_pixels.py puis .venv/bin/python pipeline/46_reprise_orbite_pixels.py (depuis /Users/hugob/Dev/trajectoires ; réseau IRSA, JPL et MPC requis ; ATTENTION : ces commandes ÉCRASENT results/orbite_pixels_replication.json et results/orbite_pixels_reprise.json, qui portent les empreintes scellées. Pas de cible make pour les pixels vers l'orbite.)`
- résultat : `results/orbite_pixels_reprise.json › objets ; results/orbite_pixels.json`

**Hypothèses.**

- On additionne ici un essai exploratoire (Cindygraber) et deux objets préenregistrés ; la page les étiquette « exploratoire » et « réplication » dans le titre de chaque ligne.

**Limites.**

- Trois objets : le graphique n'est pas un échantillon, c'est l'ensemble de ceux qui sont allés au bout.
- Les objets écartés (8 sur 10) n'apparaissent pas : le graphique ne dit rien de leur cas (survie sélective).
- L'échelle linéaire écrase Vaasa (13,6″) contre Quintenmatsijs (230″) : la comparaison à l'intérieur de chaque paire reste lisible, entre objets non.

**Questions du jury.**

- **Les objets suivis jusqu'au bout sont-ils un échantillon représentatif ?** Non. Ce sont ceux pour lesquels la chaîne a produit assez de positions et un ajustement qui converge : 2 sur 10. Les objets les plus brillants du tirage (Sveta V 16,5, Starr 16,7, 1989 KF 16,8, Boyan 16,9) sont tous écartés, les deux retenus sont plus faibles (V 17,5 et 17,8). La sélection ne suit donc pas la magnitude ; sa cause exacte n'est pas établie.
- **Pourquoi mélanger un objet exploratoire et deux préenregistrés sur le même graphique ?** Pour montrer toutes les données disponibles. Le risque est de compter Cindygraber comme preuve ; la page le dit (encart « Un seul objet favorable »), et la statistique officielle (H1) ne l'utilise pas.
- **Une erreur de 117″ ou de 230″ est-elle bonne ou mauvaise ?** Les deux sont mauvaises à l'échelle d'un champ de télescope : 117″ font environ 2 minutes d'arc, soit un quinzième de la largeur de la Lune (30′ = 1 800″). La loi v2 annonce environ 120″ pour un arc de 6 jours à J+74 (docs/chaine-images.md) ; Quintenmatsijs est dans cet ordre de grandeur. Le résultat dit « de combien on se trompe », pas « on a trouvé ».

### Les 10 objets tirés au sort

*tableau* · identifiant `orbite-liste-dix-objets`

**En une phrase.** La liste des 10 astéroïdes tirés au hasard, chacun marqué « suivi jusqu'au bout » (avec ses deux erreurs) ou « écarté » (avec la raison en mots simples).

**Ce qui est calculé.** Pour chaque objet tiré, la ligne reprend le résultat de la réplication : si l'objet a une erreur nous et une erreur MPC, il est « suivi jusqu'au bout » et on affiche « nous X″, MPC Y″, jusqu'à J+Z ». Sinon il est « écarté » et la page traduit le message d'erreur du code.

**Formule.**

`suivi ⇔ (n_nous ≥ 6) ET (n_MPC ≥ 6) ET (au moins 1 pose à prédire) ET (le suivi ne plante pas)`

| Symbole | Sens |
|---|---|
| n_nous | nombre de nos positions mesurées dans la fenêtre de 7 jours |
| n_MPC | nombre de positions MPC dans la même fenêtre |

**Pas à pas, avec nos valeurs.**

1. 1. Retenus (2) : Quintenmatsijs (nous 117″, MPC 230″, jusqu'à J+71) et Vaasa (nous 33,5″, MPC 13,6″, jusqu'à J+70).
2. 2. Écartés par peu de positions (4) : 1995 UX5 (4 positions à nous, 35 au MPC), 1989 KF (3 ; 23), 2001 OV60 (4 ; 13), Boyan (4 ; 23).
3. 3. Écartés par échec du calcul d'orbite (4) : 1999 NN11, Sveta, Starr (valeurs infinies ou NaN) ; Davidvito (aucune racine de Gauss).
4. 4. Total 2 + 4 + 4 = 10. Chaque raison est détaillée dans la fiche suivante.

**Algorithme : Orbite par méthode de Gauss, puis moindres carrés (corrections différentielles) avec propagation N-corps.** La méthode de Gauss déduit une première orbite de trois positions seulement (la première, la médiane, la dernière). Elle peut donner plusieurs solutions possibles, appelées racines. Chaque racine sert de départ à un ajustement par moindres carrés, qui corrige les 6 nombres de l'état (position et vitesse dans l'espace) jusqu'à coller à toutes les positions mesurées. On garde la racine dont l'écart résiduel (rms) est le plus petit. L'orbite est ensuite propagée dans le temps par intégration numérique, en comptant l'attraction des planètes et un terme relativiste.

*Pourquoi lui :* Le tournoi des orbites (15 objets, arcs d'une nuit) a montré qu'à 24 h Gauss + corrections différentielles est indiscernable des méthodes lourdes : erreur médiane tous horizons 94″ contre 68″ (grille), 110″ (MCMC), 73″ (LOV), aucune paire d'orbites significative, pour 1 s de calcul contre 124 s pour la grille (docs/tournoi.md §2 et §6). Limite mesurée : à 3 h Gauss ne trouve aucune racine pour 5 objets sur 15. Sur nos arcs ZTF de 7 jours, 4 objets sur 10 échouent (3 « infs or NaNs », 1 sans racine) : la cause exacte n'est pas prouvée, aucune trace n'a été gardée (pipeline/43:24 coupe le message à 150 caractères).

| Alternative | Résultat | Pourquoi écartée |
|---|---|---|
| Grille adaptative sur la région admissible (candidat 7) | erreur médiane 68″ [27 ; 237] à 24 h, 124 s de calcul, 0 % d'échec à 3 h (docs/tournoi.md §2) | même précision que Gauss à 24 h, 100 fois plus lente ; pensée pour des arcs très courts, pas pour 6 positions sur 7 jours. Elle est citée comme piste de départ plus robuste (docs/chaine-images.md, « Suite »), non testée sur les pixels. |
| MCMC (candidat 8) | 110″ [39 ; 376] à 24 h, 43 s, 0 % d'échec à 3 h | plus lent, centre indiscernable de Gauss à 24 h ; désigné « gagnant » par la règle écrite mais de façon fragile (docs/tournoi.md §4) |
| Grand cercle / extrapolation linéaire (candidats 2 et 1) | 1 075″ et 1 123″ à 24 h tous horizons, soit 11 à 16 fois plus d'erreur que Gauss + DC | pas d'orbite physique : ils ne peuvent pas prédire à 70 jours (ils ne battent les orbites qu'à 3 h) |

*Référence :* Gauss, C. F. (1809), Theoria motus corporum coelestium in sectionibus conicis solem ambientium ; Milani, A. et Gronchi, G. F. (2010), Theory of Orbit Determination, Cambridge University Press.

**Données.** source : orbite_replication.json › objets (= results/orbite_pixels_reprise.json) ; combien : 10 objets tirés parmi 22 candidats ; periode : poses du 26/11/2025 au 08/02/2026 ; nettoyage : page : raison() traduit les messages (index.html:1436-1442) ; 1re passe (results/orbite_pixels_replication.json) : 1 retenu, 5 pannes réseau ; reprise : 2 retenus

**Preuve.**

- code : `index.html:1486-1493 — liste des 10 objets, étiquette « suivi jusqu'au bout » ou « écarté »`
- code : `index.html:1436-1442 — raison() : « infs or NaNs » → « l'ajustement a produit des valeurs impossibles » ; « racine de Gauss » → « première estimation non convergée » ; « N positions à nous… » → « trop peu de mesures de notre côté »`
- code : `pipeline/43_replication_orbite_pixels.py:22-27 — chaque exclusion est publiée avec son message (str(ex)[:150])`
- test : `tests/test_gel.py::test_fichier_scelle[pipeline/42_orbite_depuis_pixels.py] (idem [pipeline/43_replication_orbite_pixels.py], [pipeline/46_reprise_orbite_pixels.py], [src/trajectoires/images.py], [src/trajectoires/initial.py]) — chaque script scellé garde l'empreinte écrite dans le registre`
- test : `tests/test_registre.py::test_empreinte[prereg_orbite_pixels_2026-12-09.json-…] (idem verdict, additif, résultat de reprise) — un fichier du registre ne se réécrit pas sans que le test casse`
- test : `tests/test_configs.py::test_config_valide_et_sourcee[orbite_pixels] et ::test_scripts_migres_lisent_leur_config[42_orbite_depuis_pixels] — la config est valide et le script la lit`
- test : `AUCUN test ne vérifie le calcul numérique des objets (orbite, Wilcoxon, bootstrap) : il est prouvé par le gel du code et par le rejeu des résultats, pas par un test unitaire`
- sceau : registry/prereg_orbite_pixels_2026-12-09.json (tag git prereg-orbite-pixels, commit 667fbbd, 09/12/2026 17:42:30 +01:00, poussé avant le téléchargement des objets tirés) ; verdict registry/verdict_orbite_pixels_2026-12-09.json (tag verdict-orbite-pixels, 49e111b) ; additif registry/additif_orbite_pixels_reprise_2026-12-09.json (tag additif-orbite-pixels-reprise, 32a0ed0) ; résultat de la reprise registry/resultat_reprise_orbite_pixels_2026-12-09.json (commit 28fa7d7, sans tag). L'horodatage est celui de l'horloge locale de git, pas celui d'un tiers (docs/decouvertes.md, priorité 2 des questions ouvertes).
- rejouer : `.venv/bin/python pipeline/43_replication_orbite_pixels.py puis .venv/bin/python pipeline/46_reprise_orbite_pixels.py (depuis /Users/hugob/Dev/trajectoires ; réseau IRSA, JPL et MPC requis ; ATTENTION : ces commandes ÉCRASENT results/orbite_pixels_replication.json et results/orbite_pixels_reprise.json, qui portent les empreintes scellées. Pas de cible make pour les pixels vers l'orbite.)`
- résultat : `results/orbite_pixels_reprise.json › objets ; registry/resultat_reprise_orbite_pixels_2026-12-09.json › bilan_des_10 (2 suivis, 4 trop peu de positions, 4 échecs de méthode)`

**Hypothèses.**

- Toute exclusion est publiée (prereg « exclusions ») : on ne peut pas faire disparaître un objet qui a mal tourné.

**Limites.**

- Les 4 échecs de calcul n'ont gardé ni le nombre de positions de la fenêtre ni le détail de l'erreur (message coupé à 150 caractères) : on ne peut pas dire s'ils manquaient de positions.
- Le texte de la page dit « soit parce que l'ajustement échoue, soit parce que les images ne donnent pas assez de positions » : il omet une troisième cause constatée, les téléchargements de poses en échec (voir la fiche sur la cadence).

**Questions du jury.**

- **Un tirage de 10 objets parmi 22 : pourquoi si peu de candidats ?** Les candidats (prereg « candidats_source ») sont des astéroïdes numérotés de la ceinture principale, V ≤ 18 selon SkyBoT, présents dans des champs ZTF déjà interrogés (métadonnées seules). La liste est petite parce que les champs interrogés sont peu nombreux. Les 12 objets non tirés restent disponibles pour un nouvel essai.
- **Le tirage ne regardait pas le nombre de poses attendues : n'est-ce pas un défaut de conception ?** Oui, c'est le « défaut de protocole » que le verdict reconnaît en partie (il cite la panne réseau). La règle d'exclusion à 6 positions était écrite d'avance mais le tirage n'exigeait pas qu'un objet ait 6 poses dans 7 jours. Résultat : 4 objets sur 10 écartés pour ce motif.
- **Les messages sont-ils fiables ?** Les 3 messages « Array must not contain infs or NaNs » sont les messages d'une bibliothèque numérique ; la fonction exacte qui les lève n'est pas retrouvée. Ils sont cités fidèlement mais leur cause racine est non prouvée.

### Les 10 objets tirés au sort : chaque raison « écarté » (échec du suivi, racine de Gauss, trop peu de positions, panne réseau)

*tableau* · identifiant `orbite-raisons-d-exclusion`

**En une phrase.** Quatre raisons font disparaître un objet du verdict : le calcul d'orbite produit des nombres impossibles, la méthode de Gauss ne converge pas, il y a trop peu de positions à nous, ou le réseau a lâché.

**Ce qui est calculé.** Rien n'est calculé ici : c'est une classification. La règle (prereg « exclusions ») dit qu'un objet est exclu si le suivi échoue, s'il a moins de 6 positions à nous ou au MPC, ou s'il n'a aucune pose à prédire ; chaque exclusion est publiée.

**Formule.**

`exclu ⇔ erreur du suivi  OU  n_nous < 6  OU  n_MPC < 6  OU  aucune pose à prédire`

| Symbole | Sens |
|---|---|
| 6 | nombre minimal de positions : un état d'orbite a 6 nombres, 6 positions donnent 12 mesures, donc 6 degrés de liberté |

**Pas à pas, avec nos valeurs.**

1. RAISON 1, « échec du suivi : Array must not contain infs or NaNs » : 1999 NN11, Sveta, Starr (3 objets). Une matrice du calcul contient une valeur infinie ou indéfinie, la bibliothèque refuse de continuer. Registre : « valeurs infinies ou NaN dans l'ajustement ». Pas de nouvelle tentative (échec de méthode).
2. RAISON 2, « échec du suivi : aucune racine de Gauss ne converge » : Davidvito (1 objet). src/trajectoires/initial.py:52-59 : la méthode de Gauss propose des solutions de départ ; chacune est ajustée par moindres carrés ; si toutes plantent ou donnent un rms non fini, l'exception est levée. Échec de méthode.
3. RAISON 3, « N positions à nous, M au MPC, K poses à prédire » : 1995 UX5 (4 ; 35 ; 9), 1989 KF (3 ; 23 ; 22), 2001 OV60 (4 ; 13 ; 9), Boyan (4 ; 23 ; 29) : 4 objets. Moins de 6 positions à nous dans la fenêtre de 7 jours (pipeline/43:26). Le côté MPC avait toujours au moins 13 positions.
4. RAISON 4, panne réseau (1re passe seulement) : 1989 KF (HTTP 503), 2001 OV60 et Boyan (SSL, fin de flux inattendue), Vaasa (délai de lecture dépassé), Starr (hôte injoignable) : 5 objets. Reprise : Vaasa va jusqu'au bout ; 1989 KF, 2001 OV60 et Boyan retombent sur la raison 3 ; Starr tombe sur la raison 1.
5. BILAN après reprise : 2 suivis, 4 trop peu de positions, 4 échecs de méthode = 10.

**Algorithme : Règle d'exclusion préenregistrée, avec classement des pannes par motif d'expression régulière.** Le script lit le message d'erreur du suivi. Pour la reprise, une expression régulière reconnaît les pannes de réseau (HTTP 5xx, 408, 429, urlopen error, timed out, No route, SSL, Connection reset ou refused ou aborted, Remote end closed) et ne retente que celles-là, jusqu'à 4 essais avec des attentes de 0, 60, 180 et 600 secondes.

*Pourquoi lui :* La règle d'origine ne distinguait pas une panne de réseau (qui ne dit rien de la méthode) d'un échec de méthode, et ne prévoyait aucune nouvelle tentative : 5 exclusions sur 10 étaient des pannes (verdict, « defaut_de_protocole »). Le classement par motif est mécanique, donc écrit sans regarder le résultat.

| Alternative | Résultat | Pourquoi écartée |
|---|---|---|
| Garder la règle d'origine sans reprise | 1 objet retenu sur 10 (Quintenmatsijs) | elle confondait panne et méthode ; la reprise a été déclarée avant d'être lancée (additif) |
| Remplacer les objets exclus par d'autres tirés | non essayé | ce serait changer le tirage scellé |

**Données.** source : registry/verdict_orbite_pixels_2026-12-09.json (exclusions), registry/resultat_reprise_orbite_pixels_2026-12-09.json (bilan_des_10), results/orbite_pixels_reprise.json ; combien : 8 objets écartés sur 10 ; periode : 09/12/2026 (1re passe 17:27 UTC, reprise terminée 18:02 UTC) ; nettoyage : aucun : les exclusions sont des résultats

**Preuve.**

- code : `pipeline/43_replication_orbite_pixels.py:22-27 — except Exception → exclu = « échec du suivi : <message[:150]> » ; ligne 26 : n < 6 ou nm < 6 ou aucune prédiction`
- code : `pipeline/46_reprise_orbite_pixels.py:17 et :20-28 — motif de panne réseau, tenter() : jusqu'à 4 essais, on s'arrête si l'échec n'est plus une panne réseau`
- code : `src/trajectoires/initial.py:52-59 — « aucune racine de Gauss ne converge »`
- code : `registry/additif_orbite_pixels_reprise_2026-12-09.json › regle.motif_panne_reseau et attentes_s`
- test : `tests/test_gel.py::test_fichier_scelle[pipeline/42_orbite_depuis_pixels.py] (idem [pipeline/43_replication_orbite_pixels.py], [pipeline/46_reprise_orbite_pixels.py], [src/trajectoires/images.py], [src/trajectoires/initial.py]) — chaque script scellé garde l'empreinte écrite dans le registre`
- test : `tests/test_registre.py::test_empreinte[prereg_orbite_pixels_2026-12-09.json-…] (idem verdict, additif, résultat de reprise) — un fichier du registre ne se réécrit pas sans que le test casse`
- test : `tests/test_configs.py::test_config_valide_et_sourcee[orbite_pixels] et ::test_scripts_migres_lisent_leur_config[42_orbite_depuis_pixels] — la config est valide et le script la lit`
- test : `AUCUN test ne vérifie le calcul numérique des objets (orbite, Wilcoxon, bootstrap) : il est prouvé par le gel du code et par le rejeu des résultats, pas par un test unitaire`
- sceau : registry/prereg_orbite_pixels_2026-12-09.json (tag git prereg-orbite-pixels, commit 667fbbd, 09/12/2026 17:42:30 +01:00, poussé avant le téléchargement des objets tirés) ; verdict registry/verdict_orbite_pixels_2026-12-09.json (tag verdict-orbite-pixels, 49e111b) ; additif registry/additif_orbite_pixels_reprise_2026-12-09.json (tag additif-orbite-pixels-reprise, 32a0ed0) ; résultat de la reprise registry/resultat_reprise_orbite_pixels_2026-12-09.json (commit 28fa7d7, sans tag). L'horodatage est celui de l'horloge locale de git, pas celui d'un tiers (docs/decouvertes.md, priorité 2 des questions ouvertes).
- rejouer : `.venv/bin/python pipeline/43_replication_orbite_pixels.py puis .venv/bin/python pipeline/46_reprise_orbite_pixels.py (depuis /Users/hugob/Dev/trajectoires ; réseau IRSA, JPL et MPC requis ; ATTENTION : ces commandes ÉCRASENT results/orbite_pixels_replication.json et results/orbite_pixels_reprise.json, qui portent les empreintes scellées. Pas de cible make pour les pixels vers l'orbite.)`
- résultat : `results/orbite_pixels_replication.json (1re passe) et orbite_pixels_reprise.json (champ objets[].exclu et essais)`

**Hypothèses.**

- Une panne de réseau ne dit rien sur la méthode : raisonnable, et vérifié sur Vaasa (suivi complet du premier coup à la reprise).
- Un échec de méthode est un résultat : le registre le garde exclu (« ce sont des résultats »).

**Limites.**

- La règle ne regarde que le message d'exclusion final de l'objet. Les téléchargements de poses qui échouent un à un (HTTP 503 sur 9 à 24 poses pour 9213, 17430, 88333) sont avalés par pipeline/42:104-108 comme « non trouvée » et ne déclenchent aucune reprise : ces objets restent « trop peu de positions » alors qu'une partie du manque vient du réseau. Voir la fiche sur la cadence de ZTF.
- Le verdict parle de « 3 échecs de méthode sur 9 objets tentés jusqu'au calcul » : au moment du verdict seuls 5 objets avaient atteint le calcul ; le chiffre 9 n'est pas reproduit.
- Les 4 échecs de méthode n'ont pas gardé le nombre de positions : non prouvé qu'ils venaient d'un manque de positions.

**Questions du jury.**

- **Pourquoi ne pas avoir retenté les trois échecs « infs or NaNs » ?** Parce que ce sont des échecs déterministes de la chaîne : relancer donne le même résultat (Starr a échoué de la même façon à la reprise). Les retenter reviendrait à pêcher un résultat. La règle de reprise ne vise que les pannes réseau.
- **Écarter 8 objets sur 10, n'est-ce pas un biais de sélection énorme ?** Oui, et le verdict dit que l'expérience « ne tranche pas ». L'inférence porte sur les objets pour lesquels la chaîne va au bout, pas sur les astéroïdes en général. Le résultat en soi : « sur une fenêtre de 7 jours et 6 à 8 positions, la chaîne n'est pas robuste ».
- **Le seuil de 6 positions est-il arbitraire ?** Il est motivé par les degrés de liberté (6 inconnues, 12 mesures), mais le préenregistrement n'écrit pas la justification. Autre argument de ma part : 6 est aussi le nombre minimal d'objets du test de Wilcoxon (fiche suivante). Non prouvé que 4 ou 5 positions donneraient de mauvais résultats : 3681 avec 4 positions a un rms de 0,0065″, cohérent avec 2 degrés de liberté seulement.

### Les 10 objets tirés au sort : le tirage scellé et son préenregistrement

*tableau* · identifiant `orbite-tirage-scelle-et-prereg`

**En une phrase.** Les 10 objets n'ont pas été choisis à la main : un tirage au sort avec un nombre de départ (la graine) écrit d'avance dans un fichier daté, dont le contenu est protégé par des empreintes numériques, a désigné 10 objets parmi 22.

**Ce qui est calculé.** On trie les 22 candidats par numéro d'astéroïde, puis un générateur pseudo-aléatoire initialisé avec la graine 20261210 mélange les positions 0 à 21 ; les 10 premières désignent les objets. Le fichier de préenregistrement (qui contient la liste, la graine, les règles d'exclusion, les hypothèses H1 et H2 et les empreintes des scripts) a été poussé dans git avant le téléchargement de la moindre image des objets tirés. Au lancement, le script recalcule l'empreinte sha256 de 5 fichiers (2 scripts, la config, 2 modules) et s'arrête si l'un a changé.

**Formule.**

`tirés = [ candidats_triés[i] pour i dans permutation(22, graine = 20261210)[:10] ]  ;  sha256(fichier) = empreinte écrite dans le préenregistrement`

| Symbole | Sens |
|---|---|
| graine | nombre qui fixe la suite des tirages du générateur : même graine, même tirage (numpy.random.default_rng, PCG64) |
| sha256 | empreinte de 64 caractères d'un fichier : changer un seul octet la change entièrement |

**Pas à pas, avec nos valeurs.**

1. 1. Le préenregistrement contient 22 candidats (de 1337 Gerarda à 88333 2001 OV60, V de 15,5 à 18,0), triés par numéro.
2. 2. numpy.random.default_rng(20261210).permutation(22)[:10] donne, dans l'ordre : 1999 NN11, 1995 UX5, 1989 KF, 2001 OV60, Quintenmatsijs, Davidvito, Sveta, Boyan, Vaasa, Starr. Je l'ai rejoué : identique à la liste « tires » de results/orbite_pixels_replication.json.
3. 3. Empreintes : sha256(pipeline/42) = 1233ea81…, sha256(pipeline/43) = cf0d9c36…, sha256(configs/orbite_pixels.json) = 155f63fe…, images.py = 4080d1ed…, initial.py = b7b8fbfb… : je les ai recalculées, elles sont égales à celles du préenregistrement.
4. 4. Chronologie git : essai exploratoire 17:40:11, préenregistrement (tag prereg-orbite-pixels) 17:42:30, verdict (tag verdict-orbite-pixels) 18:27:18, additif (tag additif-orbite-pixels-reprise) 18:28:03, résultat de la reprise 19:03:52 (heure locale +01:00).
5. 5. Les fichiers du registre sont eux-mêmes figés : tests/test_registre.py compare leur sha256 (prereg = 1a5c4afc…).

**Algorithme : Préenregistrement avec graine et empreintes sha256 (scellé en dépôt git).** On écrit la règle du jeu (objets, graine, seuils, hypothèses) et les empreintes du code AVANT de voir un résultat, on pousse, puis on lance. Le script vérifie les empreintes au démarrage. Le tirage est reproductible par n'importe qui avec la même graine.

*Pourquoi lui :* Il empêche de choisir les objets ou les seuils après coup. Le projet l'applique à ses tests T1 à T14 ; la réplication de M25 en avait besoin car l'essai sur un objet seul ne montrait rien. Bilan écrit : plusieurs critères préenregistrés ont été réfutés (ici H1 non concluante), preuve que la règle ne sert pas à confirmer à tout prix.

| Alternative | Résultat | Pourquoi écartée |
|---|---|---|
| Choisir à la main les 10 objets | non fait | risque de prendre des objets qui marchent (Cindygraber était justement un cas favorable) |
| Horodatage externe (dépôt distant, OpenTimestamps) | non fait : priorité 2 des questions ouvertes (docs/decouvertes.md) | pas encore mis en place ; l'antériorité repose sur l'horloge locale de git |

*Référence :* Nosek, B. A., Ebersole, C. R., DeHaven, A. C. et Mellor, D. T. (2018), « The preregistration revolution », PNAS 115(11), 2600-2606.

**Données.** source : registry/prereg_orbite_pixels_2026-12-09.json (candidats, regle, hypotheses, exclusions, empreintes) ; combien : 22 candidats, 10 tirés ; periode : préenregistrement du 09/12/2026 16:42 UTC ; nettoyage : candidats : astéroïdes numérotés de la ceinture principale, V ≤ 18 selon SkyBoT, présents dans des champs ZTF déjà interrogés, métadonnées seules

**Preuve.**

- code : `pipeline/43_replication_orbite_pixels.py:11-13 — assert sha256(fichier) == empreinte du préenregistrement pour les 5 fichiers`
- code : `pipeline/43_replication_orbite_pixels.py:37-38 — candidats triés par numéro, permutation(len(cands)) avec la graine du registre, 10 premiers`
- code : `registry/prereg_orbite_pixels_2026-12-09.json:120-132 — graine (120), positions_min (122), objets_min_verdict (123), hypothèses H1 (129) et H2 (130), exclusions (132)`
- test : `tests/test_gel.py::test_fichier_scelle[pipeline/42_orbite_depuis_pixels.py] (idem [pipeline/43_replication_orbite_pixels.py], [pipeline/46_reprise_orbite_pixels.py], [src/trajectoires/images.py], [src/trajectoires/initial.py]) — chaque script scellé garde l'empreinte écrite dans le registre`
- test : `tests/test_registre.py::test_empreinte[prereg_orbite_pixels_2026-12-09.json-…] (idem verdict, additif, résultat de reprise) — un fichier du registre ne se réécrit pas sans que le test casse`
- test : `tests/test_configs.py::test_config_valide_et_sourcee[orbite_pixels] et ::test_scripts_migres_lisent_leur_config[42_orbite_depuis_pixels] — la config est valide et le script la lit`
- test : `AUCUN test ne vérifie le calcul numérique des objets (orbite, Wilcoxon, bootstrap) : il est prouvé par le gel du code et par le rejeu des résultats, pas par un test unitaire`
- sceau : registry/prereg_orbite_pixels_2026-12-09.json (tag git prereg-orbite-pixels, commit 667fbbd, 09/12/2026 17:42:30 +01:00, poussé avant le téléchargement des objets tirés) ; verdict registry/verdict_orbite_pixels_2026-12-09.json (tag verdict-orbite-pixels, 49e111b) ; additif registry/additif_orbite_pixels_reprise_2026-12-09.json (tag additif-orbite-pixels-reprise, 32a0ed0) ; résultat de la reprise registry/resultat_reprise_orbite_pixels_2026-12-09.json (commit 28fa7d7, sans tag). L'horodatage est celui de l'horloge locale de git, pas celui d'un tiers (docs/decouvertes.md, priorité 2 des questions ouvertes).
- rejouer : `python: numpy.random.default_rng(20261210).permutation(22)[:10] sur les candidats triés (script : /private/tmp/claude-501/s/239419387922/scratchpad/labo-v4/verif_ch7.py, hors dépôt) ; sha256sum pipeline/42_orbite_depuis_pixels.py pipeline/43_replication_orbite_pixels.py configs/orbite_pixels.json src/trajectoires/images.py src/trajectoires/initial.py`
- résultat : `results/orbite_pixels_replication.json › tires`

**Hypothèses.**

- Un tirage à graine fixe est équivalent à un tirage aléatoire, tant que la graine n'a pas été choisie après avoir vu ses effets : le registre ne contient qu'un seul tirage.

**Limites.**

- L'horodatage est celui de l'horloge de la machine, pas d'un tiers : rien ne prouve par lui-même que le préenregistrement précède les calculs.
- La graine 20261210 ressemble à la date du lendemain ; elle a aussi servi au tirage de la réplication de la loi (T11, prereg_replication_loi). Réutiliser une graine n'est pas fautif mais n'est pas justifié dans le registre.
- La liste des 22 candidats est fixée par ce que les champs ZTF déjà téléchargés contenaient : l'univers n'est pas « tous les astéroïdes de la ceinture ».
- Le préenregistrement ne dit pas pourquoi 6 objets minimum ni pourquoi 6 positions.

**Questions du jury.**

- **Comment savoir que la graine n'a pas été choisie après avoir essayé plusieurs tirages ?** Aucun document ne le prouve, aucun n'en trouve trace : un seul tirage figure dans le registre et il est reproductible. Le seul garde-fou est l'ordre des commits, qui repose sur l'horloge locale. Une preuve externe (horodatage tiers) est listée comme manquante dans docs/decouvertes.md.
- **Le préenregistrement a-t-il été utile, puisque le résultat est « non concluante » ?** Oui : il a empêché de présenter 1 objet sur 1 (ou 2 sur 3) comme une victoire, et il a rendu visibles deux défauts de protocole (règle d'exclusion qui confond panne et méthode, tirage sans condition de nombre de poses). Mais il n'a pas protégé de ces défauts-là : un préenregistrement fixe la règle, pas sa pertinence.
- **Les 5 fichiers scellés suffisent-ils à garantir le calcul ?** Non : le calcul dépend aussi de données externes qui bougent (IRSA, JPL Horizons, MPC, SkyBoT), de scipy et numpy, et de pannes. Les entrées téléchargées sont mises en cache dans data/ mais ne sont pas scellées. Les sorties de la réplication sont scellées par empreinte (022a7c28… pour la 1re passe, 3595dccf… pour la reprise), pas les entrées.

### Objets suivis jusqu'au bout (tuile : 2 sur 10, 8 écartés)

*tuile* · identifiant `orbite-tuile-objets-suivis`

**En une phrase.** Le nombre d'astéroïdes, sur les 10 tirés, pour lesquels on a pu aller jusqu'à une prédiction comparée au MPC : 2 sur 10.

**Ce qui est calculé.** Un simple décompte : les objets dont les deux erreurs (nos pixels et MPC) sont des nombres.

**Formule.**

`objets_retenus = nombre d'objets sans « exclu » ; 10 − objets_retenus = écartés`

| Symbole | Sens |
|---|---|
| objets_retenus | champ du fichier de résultats, calculé par len(ok) dans pipeline/46:48 |

**Pas à pas, avec nos valeurs.**

1. 1. 10 objets tirés.
2. 2. 8 portent un message « exclu » (4 trop peu de positions, 4 échecs de méthode).
3. 3. 10 − 8 = 2 : Quintenmatsijs et Vaasa. 1re passe : 1 (Vaasa avait échoué sur un délai réseau).

**Algorithme : Décompte (aucun algorithme statistique).** Compte les objets sans exclusion.

*Pourquoi lui :* C'est le chiffre qui limite toute la conclusion : 6 sont exigés pour calculer le test.

**Données.** source : orbite_replication.json › objets_retenus ; combien : 10 tirés ; periode : 26/11/2025 – 08/02/2026 ; nettoyage : voir fiche des raisons d'exclusion

**Preuve.**

- code : `pipeline/46_reprise_orbite_pixels.py:40,48 — ok = objets sans « exclu » ; objets_retenus = len(ok)`
- code : `index.html:1502 — tuile « Objets suivis jusqu'au bout »`
- test : `tests/test_gel.py::test_fichier_scelle[pipeline/42_orbite_depuis_pixels.py] (idem [pipeline/43_replication_orbite_pixels.py], [pipeline/46_reprise_orbite_pixels.py], [src/trajectoires/images.py], [src/trajectoires/initial.py]) — chaque script scellé garde l'empreinte écrite dans le registre`
- test : `tests/test_registre.py::test_empreinte[prereg_orbite_pixels_2026-12-09.json-…] (idem verdict, additif, résultat de reprise) — un fichier du registre ne se réécrit pas sans que le test casse`
- sceau : registry/prereg_orbite_pixels_2026-12-09.json (tag git prereg-orbite-pixels, commit 667fbbd, 09/12/2026 17:42:30 +01:00, poussé avant le téléchargement des objets tirés) ; verdict registry/verdict_orbite_pixels_2026-12-09.json (tag verdict-orbite-pixels, 49e111b) ; additif registry/additif_orbite_pixels_reprise_2026-12-09.json (tag additif-orbite-pixels-reprise, 32a0ed0) ; résultat de la reprise registry/resultat_reprise_orbite_pixels_2026-12-09.json (commit 28fa7d7, sans tag). L'horodatage est celui de l'horloge locale de git, pas celui d'un tiers (docs/decouvertes.md, priorité 2 des questions ouvertes).
- rejouer : `.venv/bin/python pipeline/43_replication_orbite_pixels.py puis .venv/bin/python pipeline/46_reprise_orbite_pixels.py (depuis /Users/hugob/Dev/trajectoires ; réseau IRSA, JPL et MPC requis ; ATTENTION : ces commandes ÉCRASENT results/orbite_pixels_replication.json et results/orbite_pixels_reprise.json, qui portent les empreintes scellées. Pas de cible make pour les pixels vers l'orbite.)`
- résultat : `results/orbite_pixels_reprise.json › objets_retenus (= 2)`

**Hypothèses.**

- Un objet est « suivi » s'il va de la mesure à la prédiction : les deux sont nécessaires à la comparaison.

**Limites.**

- Le chiffre dépend des pannes de réseau : 1 à la première passe, 2 après reprise ; il aurait pu valoir jusqu'à 6 si les 5 pannes avaient abouti.

**Questions du jury.**

- **Avec 2 sur 10, que peut-on affirmer ?** Seulement que la chaîne actuelle atteint la prédiction pour environ 1 objet sur 5 dans ces conditions (fenêtre de 7 jours, ≥ 6 positions ZTF). Avec 2 réussites sur 10, l'intervalle exact à 95 % (Clopper-Pearson) va d'environ 2,5 % à 55,6 % ; je l'ai calculé, il n'est pas dans le dépôt.
- **Le chiffre aurait-il pu être meilleur sans les pannes réseau ?** Oui, probablement : 9213 (8 poses retenues dans la fenêtre, 4 mesurées) et 17430 (7 retenues, 3 mesurées) ont perdu des poses à cause d'erreurs HTTP 503 (results/orbite_pixels/*.json). Non prouvé qu'ils auraient atteint 6 positions ni que l'ajustement aurait convergé.
- **Pourquoi 10 objets et pas plus ?** Le préenregistrement a fixé 10 (coût de calcul et de téléchargement) ; la suite proposée est une fenêtre définie en nombre de poses (docs/chaine-images.md « Suite »).

### Rapport médian, nous sur MPC (tuile : 1,12)

*tuile* · identifiant `orbite-tuile-rapport-median`

**En une phrase.** Le rapport « erreur de nos pixels divisée par erreur du MPC », résumé sur les objets suivis : 1,12 veut dire que, au milieu, le MPC fait un peu mieux (12 %) ; mais avec 2 objets ce chiffre est presque sans valeur.

**Ce qui est calculé.** Pour chaque objet retenu on calcule le logarithme décimal du rapport des erreurs. On prend la médiane de ces logarithmes, puis on remet en puissance de 10. Avec 2 objets, la médiane est la moyenne des deux, donc ce rapport est la moyenne géométrique des deux rapports.

**Formule.**

`rapport_médian = 10 ^ médiane_objets( log10( E_nous / E_MPC ) )`

| Symbole | Sens |
|---|---|
| E_nous, E_MPC | erreurs médianes de l'objet, en ″ |
| log10 | logarithme décimal : transforme un rapport multiplicatif en une différence, de sorte que ×2 et ÷2 sont symétriques |

**Pas à pas, avec nos valeurs.**

1. 1. Quintenmatsijs : 117,1379 / 230,3186 = 0,50859 ; log10 = −0,29363.
2. 2. Vaasa : 33,498 / 13,5991 = 2,46325 ; log10 = +0,39151.
3. 3. Médiane de deux valeurs = leur moyenne = (−0,29363 + 0,39151) / 2 = 0,04894.
4. 4. 10^0,04894 = 1,1193, affiché 1,12 (results : 1,1192795…).
5. 5. Lecture : au-dessus de 1, le MPC fait mieux. Ici 1,12 résulte d'un objet à ×0,51 et d'un à ×2,46 qui se compensent presque.

**Algorithme : Médiane de log-rapports.** Résume plusieurs rapports sans qu'un gros écart domine : on passe en logarithme, on prend la médiane.

*Pourquoi lui :* Les erreurs varient sur plus d'un ordre de grandeur (13,6″ à 230″) ; une moyenne arithmétique des rapports donnerait trop de poids aux rapports supérieurs à 1.

| Alternative | Résultat | Pourquoi écartée |
|---|---|---|
| Moyenne arithmétique des rapports | (0,509 + 2,463) / 2 = 1,486 | asymétrique : un rapport 2 pèse plus que son inverse 0,5 |

**Données.** source : orbite_replication.json › rapport_median_nous_sur_mpc ; combien : 2 objets ; periode : 26/11/2025 – 08/02/2026 ; nettoyage : aucun

**Preuve.**

- code : `pipeline/46_reprise_orbite_pixels.py:43,49 — lr = log10(a / b) ; rapport = 10 ** median(lr)`
- code : `pipeline/43_replication_orbite_pixels.py:45,51 — même calcul`
- test : `tests/test_gel.py::test_fichier_scelle[pipeline/42_orbite_depuis_pixels.py] (idem [pipeline/43_replication_orbite_pixels.py], [pipeline/46_reprise_orbite_pixels.py], [src/trajectoires/images.py], [src/trajectoires/initial.py]) — chaque script scellé garde l'empreinte écrite dans le registre`
- test : `tests/test_registre.py::test_empreinte[prereg_orbite_pixels_2026-12-09.json-…] (idem verdict, additif, résultat de reprise) — un fichier du registre ne se réécrit pas sans que le test casse`
- sceau : registry/prereg_orbite_pixels_2026-12-09.json (tag git prereg-orbite-pixels, commit 667fbbd, 09/12/2026 17:42:30 +01:00, poussé avant le téléchargement des objets tirés) ; verdict registry/verdict_orbite_pixels_2026-12-09.json (tag verdict-orbite-pixels, 49e111b) ; additif registry/additif_orbite_pixels_reprise_2026-12-09.json (tag additif-orbite-pixels-reprise, 32a0ed0) ; résultat de la reprise registry/resultat_reprise_orbite_pixels_2026-12-09.json (commit 28fa7d7, sans tag). L'horodatage est celui de l'horloge locale de git, pas celui d'un tiers (docs/decouvertes.md, priorité 2 des questions ouvertes).
- rejouer : `.venv/bin/python pipeline/43_replication_orbite_pixels.py puis .venv/bin/python pipeline/46_reprise_orbite_pixels.py (depuis /Users/hugob/Dev/trajectoires ; réseau IRSA, JPL et MPC requis ; ATTENTION : ces commandes ÉCRASENT results/orbite_pixels_replication.json et results/orbite_pixels_reprise.json, qui portent les empreintes scellées. Pas de cible make pour les pixels vers l'orbite.)`
- résultat : `results/orbite_pixels_reprise.json › rapport_median_nous_sur_mpc = 1,1192795433547207`

**Hypothèses.**

- Les rapports d'objets différents sont comparables : chaque objet est un point de poids égal.

**Limites.**

- Avec 2 objets, la médiane n'est pas un milieu de distribution mais la moyenne de deux points.
- Il n'inclut pas Cindygraber (rapport 0,217) : avec lui, la médiane des 3 rapports vaudrait 0,509.

**Questions du jury.**

- **Pourquoi 1,12 et pas 1,49 ?** 1,49 serait la moyenne arithmétique des deux rapports. Le code travaille en logarithmes, donc la valeur est la moyenne géométrique, 1,12. Si on lisait le rapport sur une médiane des erreurs au lieu d'un rapport de médianes, on aurait encore un autre chiffre : la métrique est une convention.
- **Ce chiffre est-il un résultat ?** Non. Avec 2 points, il n'a aucune précision statistique (voir la tuile de la fourchette). Il est publié parce que le script le calcule toujours, pas parce qu'il conclut.
- **Que vaudrait le rapport avec Cindygraber ?** La médiane des 3 log-rapports (−0,665 ; −0,294 ; +0,392) est −0,294, soit 0,509. Le résultat bascule en faveur de nos pixels, ce qui montre la fragilité : un objet change le signe.

### Fourchette à 95 % du rapport (tuile : 0,51 à 2,46)

*tuile* · identifiant `orbite-tuile-fourchette-95`

**En une phrase.** Une plage où le vrai rapport nous/MPC devrait se trouver 95 fois sur 100 : ici de 0,51 à 2,46, qui contient 1, donc aucune différence nette ; mais avec 2 objets elle n'a pas de sens statistique.

**Ce qui est calculé.** On tire au hasard avec remise 4 000 échantillons de la taille de la liste des log-rapports, on prend la médiane de chacun, puis on garde le 2,5e et le 97,5e centile de ces 4 000 médianes. On remet en puissance de 10.

**Formule.**

`[ 10^P2,5 , 10^P97,5 ] où P = centiles de { médiane(échantillon_b de log10(E_nous/E_MPC)), b = 1…4000 } ; générateur numpy.random.default_rng(0)`

| Symbole | Sens |
|---|---|
| P2,5 ; P97,5 | valeurs sous lesquelles tombent 2,5 % et 97,5 % des médianes rééchantillonnées |

**Pas à pas, avec nos valeurs.**

1. 1. Log-rapports de la liste : −0,29363 et +0,39151.
2. 2. Chaque rééchantillon de taille 2 vaut {a, a}, {a, b} ou {b, a}, {b, b}. La médiane vaut a, la moyenne (a+b)/2, ou b.
3. 3. Le 2,5e centile est donc a = −0,29363 et le 97,5e est b = +0,39151 : la fourchette n'est que l'intervalle entre les deux valeurs.
4. 4. 10^−0,29363 = 0,5086 (affiché 0,51) ; 10^0,39151 = 2,4633 (affiché 2,46).
5. 5. La page écrit « contient 1 : aucune différence nette », car 0,51 < 1 < 2,46.

**Algorithme : Bootstrap percentile (rééchantillonnage avec remise sur les objets).** On rejoue l'expérience en piochant des objets avec remise, pour voir comment varie la médiane selon les objets présents. Les centiles 2,5 et 97,5 donnent la fourchette.

*Pourquoi lui :* Aucune hypothèse de loi des erreurs. Choix décrit dans le préenregistrement (« bootstrap sur les objets »). Même méthode que dans le tournoi des orbites (5 000 tirages, docs/tournoi.md).

| Alternative | Résultat | Pourquoi écartée |
|---|---|---|
| Fourchette par la loi de Student sur les log-rapports | non calculée | exige une loi normale ; n = 2 donnerait une fourchette quasi infinie (t à 1 degré de liberté, 12,7) |

*Référence :* Efron, B. et Tibshirani, R. J. (1993), An Introduction to the Bootstrap, Chapman & Hall.

**Données.** source : orbite_replication.json › ic95_log10_rapport = [−0,29363157809399293 ; 0,3915087108908642] ; combien : 2 objets ; periode : 26/11/2025 – 08/02/2026 ; nettoyage : aucun

**Preuve.**

- code : `pipeline/46_reprise_orbite_pixels.py:43-44 — rng(0), 4 000 rééchantillons, np.percentile([2.5, 97.5])`
- code : `index.html:1498 et 1504 — remise à la puissance de 10 et lecture « contient 1 »`
- test : `tests/test_gel.py::test_fichier_scelle[pipeline/42_orbite_depuis_pixels.py] (idem [pipeline/43_replication_orbite_pixels.py], [pipeline/46_reprise_orbite_pixels.py], [src/trajectoires/images.py], [src/trajectoires/initial.py]) — chaque script scellé garde l'empreinte écrite dans le registre`
- test : `tests/test_registre.py::test_empreinte[prereg_orbite_pixels_2026-12-09.json-…] (idem verdict, additif, résultat de reprise) — un fichier du registre ne se réécrit pas sans que le test casse`
- sceau : registry/prereg_orbite_pixels_2026-12-09.json (tag git prereg-orbite-pixels, commit 667fbbd, 09/12/2026 17:42:30 +01:00, poussé avant le téléchargement des objets tirés) ; verdict registry/verdict_orbite_pixels_2026-12-09.json (tag verdict-orbite-pixels, 49e111b) ; additif registry/additif_orbite_pixels_reprise_2026-12-09.json (tag additif-orbite-pixels-reprise, 32a0ed0) ; résultat de la reprise registry/resultat_reprise_orbite_pixels_2026-12-09.json (commit 28fa7d7, sans tag). L'horodatage est celui de l'horloge locale de git, pas celui d'un tiers (docs/decouvertes.md, priorité 2 des questions ouvertes).
- rejouer : `.venv/bin/python pipeline/43_replication_orbite_pixels.py puis .venv/bin/python pipeline/46_reprise_orbite_pixels.py (depuis /Users/hugob/Dev/trajectoires ; réseau IRSA, JPL et MPC requis ; ATTENTION : ces commandes ÉCRASENT results/orbite_pixels_replication.json et results/orbite_pixels_reprise.json, qui portent les empreintes scellées. Pas de cible make pour les pixels vers l'orbite.)`
- résultat : `results/orbite_pixels_reprise.json › ic95_log10_rapport`

**Hypothèses.**

- Les objets sont indépendants (tirés au sort sans remise parmi des astéroïdes différents) : raisonnable.

**Limites.**

- À n = 2 le bootstrap ne mesure aucune incertitude : il redonne les deux valeurs extrêmes. Je l'ai vérifié : 10^−0,29363 et 10^+0,39151 sont exactement les deux rapports.
- Un bootstrap sur 6 objets serait encore trop optimiste (petits échantillons).

**Questions du jury.**

- **Cette fourchette est-elle un intervalle de confiance valide ?** Non. Avec 2 objets, tout bootstrap renvoie [min ; max]. Le fichier la publie parce que le script s'exécute sans condition de taille (pas de garde comme pour Wilcoxon). La page lit « contient 1 » ce qui est vrai mais sans portée.
- **Pourquoi une échelle en logarithme ?** Pour que ×2 et ÷2 soient symétriques autour de 1 : en échelle brute, la fourchette (0,51 ; 2,46) paraîtrait fortement asymétrique alors qu'elle l'est à peine (−0,29 et +0,39 en log10).
- **Combien d'objets faudrait-il pour une fourchette utile ?** Je n'ai pas fait de calcul de puissance dans le dépôt. Ma simulation (100 000 tirages, signe de la différence indépendant de son rang, chaque objet gagné avec probabilité 0,8 ; hors dépôt, non scellée) donne une puissance de 39 % avec 6 objets retenus, 53 % avec 10, 70 % avec 15 et 81 % avec 20 : il faudrait environ 20 objets retenus pour avoir 80 % de chances de conclure si nos pixels gagnent vraiment 4 fois sur 5.

### Part des objets où nous gagnons (tuile : 50 %, 5 sur 10, sur 2 objets)

*tuile* · identifiant `orbite-tuile-part-objets-gagnes`

**En une phrase.** La proportion d'objets où l'orbite faite avec nos pixels se trompe moins que celle faite avec le MPC : 1 sur 2, soit 50 %.

**Ce qui est calculé.** Pour chaque objet retenu, on compare les deux erreurs médianes ; on compte ceux où celle de nos pixels est strictement plus petite, et on divise par le nombre d'objets retenus. La page l'affiche aussi sous la forme « 5 sur 10 » (c'est la même fraction réécrite sur 10).

**Formule.**

`part = moyenne_objets( E_nous < E_MPC ) = 1 / 2`

| Symbole | Sens |
|---|---|
| E_nous < E_MPC | vaut 1 si nos pixels font mieux, 0 sinon |

**Pas à pas, avec nos valeurs.**

1. 1. Quintenmatsijs : 117,1379 < 230,3186 → 1.
2. 2. Vaasa : 33,498 < 13,5991 → faux → 0.
3. 3. Moyenne = (1 + 0) / 2 = 0,5, soit 50 %. Résultat dans le fichier : 0,5.
4. 4. Avec Cindygraber (hors tirage) : 2 sur 3, la page l'écrit dans l'encart « À retenir ».

**Algorithme : Proportion de victoires (test des signes sans test).** Compte les objets gagnés ; c'est le seul résumé qui ne dépend pas de la taille des écarts.

*Pourquoi lui :* Il complète le rapport médian par un chiffre que tout le monde comprend ; il est publié avec son nombre d'objets pour qu'on voie la fragilité.

| Alternative | Résultat | Pourquoi écartée |
|---|---|---|
| Test des signes exact | avec n = 2, p = 0,75 (1 victoire sur 2, unilatéral) | non utilisé ; Wilcoxon (rangs) est le test préenregistré |

**Données.** source : orbite_replication.json › part_objets_nous_meilleurs ; combien : 2 objets ; periode : 26/11/2025 – 08/02/2026 ; nettoyage : aucun

**Preuve.**

- code : `pipeline/46_reprise_orbite_pixels.py:50 — part_objets_nous_meilleurs = float(np.mean(a < b))`
- code : `index.html:1505 — tuile, avec sur10() qui réécrit la fraction sur 10`
- test : `tests/test_gel.py::test_fichier_scelle[pipeline/42_orbite_depuis_pixels.py] (idem [pipeline/43_replication_orbite_pixels.py], [pipeline/46_reprise_orbite_pixels.py], [src/trajectoires/images.py], [src/trajectoires/initial.py]) — chaque script scellé garde l'empreinte écrite dans le registre`
- test : `tests/test_registre.py::test_empreinte[prereg_orbite_pixels_2026-12-09.json-…] (idem verdict, additif, résultat de reprise) — un fichier du registre ne se réécrit pas sans que le test casse`
- sceau : registry/prereg_orbite_pixels_2026-12-09.json (tag git prereg-orbite-pixels, commit 667fbbd, 09/12/2026 17:42:30 +01:00, poussé avant le téléchargement des objets tirés) ; verdict registry/verdict_orbite_pixels_2026-12-09.json (tag verdict-orbite-pixels, 49e111b) ; additif registry/additif_orbite_pixels_reprise_2026-12-09.json (tag additif-orbite-pixels-reprise, 32a0ed0) ; résultat de la reprise registry/resultat_reprise_orbite_pixels_2026-12-09.json (commit 28fa7d7, sans tag). L'horodatage est celui de l'horloge locale de git, pas celui d'un tiers (docs/decouvertes.md, priorité 2 des questions ouvertes).
- rejouer : `.venv/bin/python pipeline/43_replication_orbite_pixels.py puis .venv/bin/python pipeline/46_reprise_orbite_pixels.py (depuis /Users/hugob/Dev/trajectoires ; réseau IRSA, JPL et MPC requis ; ATTENTION : ces commandes ÉCRASENT results/orbite_pixels_replication.json et results/orbite_pixels_reprise.json, qui portent les empreintes scellées. Pas de cible make pour les pixels vers l'orbite.)`
- résultat : `results/orbite_pixels_reprise.json › part_objets_nous_meilleurs = 0,5 (1re passe : 1,0 sur 1 objet)`

**Hypothèses.**

- Une victoire est une victoire quelle que soit l'ampleur : choix de lecture simple.

**Limites.**

- Sur 2 objets, 50 % ne distingue pas un hasard d'une supériorité. À la 1re passe le chiffre valait 100 % (1 objet sur 1) : il a changé de moitié en retentant des pannes.
- La réécriture « 5 sur 10 » donne l'illusion d'un effectif de 10 : l'effectif est 2.

**Questions du jury.**

- **Pourquoi afficher « 5 sur 10 » alors que 2 objets sont comparés ?** C'est une mise en forme de la page (index.html:299, fonction sur10) pour parler à un débutant ; elle peut tromper. Le vrai effectif est 2, noté dans le contexte « sur 2 objets ».
- **Que valait ce chiffre à la 1re passe ?** 100 % sur 1 objet (Quintenmatsijs seul), puis 50 % sur 2 après reprise. Il suffit d'un objet de plus pour passer de « toujours » à « une fois sur deux » : c'est la preuve concrète que l'effectif est trop petit.
- **Cette part est-elle comparable à celle de T12 (81,7 %) ?** Non. T12 compare nos positions au catalogue ZTF sur 93 paires de mesures, ici on compare des prédictions d'orbite sur 2 objets.

### Test de Wilcoxon (tuile : non calculable avec si peu d'objets)

*tuile* · identifiant `orbite-tuile-wilcoxon-six-objets`

**En une phrase.** Le test statistique qui devait dire si nos pixels sont réellement meilleurs n'est pas calculé : il exige au moins 6 objets suivis jusqu'au bout et on en a 2.

**Ce qui est calculé.** Si au moins 6 objets sont retenus, le script calcule la valeur p du test de Wilcoxon apparié unilatéral entre les erreurs de nos pixels et celles du MPC (hypothèse : nos erreurs sont plus petites). Sinon il écrit « nan », que la page traduit par « non calculable avec si peu d'objets ». On accepte l'hypothèse H1 si p < 0,05.

**Formule.**

`p = P( W+ ≤ w_obs )  sous H0 (signes à pile ou face)  ;  W+ = somme des rangs de |E_nous − E_MPC| sur les objets où E_nous > E_MPC  ;  calcul exact si n ≤ 50`

| Symbole | Sens |
|---|---|
| W+ | somme des rangs des objets où nous faisons pire (plus elle est petite, mieux c'est pour nous) |
| w_obs | valeur observée de W+ |
| n | nombre d'objets retenus (2 ici, 6 exigés) |

**Pas à pas, avec nos valeurs.**

1. 1. Différences d'erreur (nous − MPC) : Quintenmatsijs 117,1379 − 230,3186 = −113,1807″ (nous mieux) ; Vaasa 33,498 − 13,5991 = +19,8989″ (nous moins bien).
2. 2. Rangs des valeurs absolues : Vaasa 19,9 → rang 1 ; Quintenmatsijs 113,2 → rang 2. W+ (objets où nous faisons pire) = 1.
3. 3. Les 4 combinaisons de signes donnent W+ = 0, 1, 2, 3. P(W+ ≤ 1) = 2/4 = 0,5. SciPy confirme : wilcoxon(a, b, alternative='less') = 0,5 pour n = 2. Le code ne l'affiche pas : n = 2 < 6 (pipeline/46:42).
4. 4. Pourquoi 6 : valeur p la plus petite possible (tous les objets en notre faveur) = 1/2^n : n = 4 → 0,0625 (jamais < 0,05) ; n = 5 → 0,03125 (possible, mais seulement si les 5 gagnent) ; n = 6 → 0,015625 et un seul objet perdu reste toléré s'il a l'un des deux plus petits rangs (p = 0,031 ou 0,047). 6 est le plus petit n qui laisse une exception. Calcul de ma part, par énumération exacte ; le préenregistrement n'écrit pas cette justification.
5. 5. Puissance (ma simulation, hors dépôt) : si nos pixels gagnaient réellement 4 fois sur 5, le test atteindrait p < 0,05 dans 39 % des cas avec 6 objets, 53 % avec 10 et 81 % avec 20.

**Algorithme : Test des rangs signés de Wilcoxon, apparié, unilatéral (loi exacte).** Pour chaque objet, on calcule la différence d'erreur (nos pixels moins MPC). On classe les objets selon la taille de cette différence, sans tenir compte du signe, puis on additionne les rangs des objets où nous faisons PIRE. Si nos pixels n'étaient pas meilleurs, chaque signe serait à pile ou face : on compte la part des tirages de signes qui donneraient une somme aussi petite ou plus petite. Cette part est la valeur p. « Unilatéral » veut dire qu'on ne teste que « nos pixels meilleurs » ; « apparié » veut dire qu'on compare les deux méthodes sur le même objet.

*Pourquoi lui :* Pas de loi normale à supposer : avec peu d'objets et des erreurs qui varient sur plusieurs ordres de grandeur (13,6″ à 230″), un test de rang est plus sûr qu'un test t apparié. C'est le même test que pour T12 (chaîne image) : p < 10⁻⁶ sur 93 paires (registry/verdict_test_images_2026-12-09.json). Choix écrit dans le préenregistrement (H1) avant le calcul.

| Alternative | Résultat | Pourquoi écartée |
|---|---|---|
| Test des signes | non calculé | il ignore la taille des écarts ; même nombre minimal d'objets (n = 5 pour p = 0,031) |
| Test t apparié sur le logarithme du rapport | non calculé | demande une loi à peu près normale des log-rapports, invérifiable avec 6 à 10 objets |
| Bootstrap de la médiane des log-rapports (déjà dans le fichier) | fourchette 0,51 à 2,46 pour 2 objets | gardé comme description, pas comme test : à n = 2 le bootstrap ne fait que retrouver les deux valeurs extrêmes |

*Référence :* Wilcoxon, F. (1945), « Individual comparisons by ranking methods », Biometrics Bulletin 1(6), 80-83. Implémentation : scipy.stats.wilcoxon (SciPy 1.17.1 dans .venv).

**Données.** source : orbite_replication.json › wilcoxon_p_unilateral = null (NaN dans results/orbite_pixels_reprise.json) ; combien : 2 objets retenus (6 exigés) ; periode : 26/11/2025 – 08/02/2026 ; nettoyage : p non calculé tant que n < objets_min_verdict (registre : 6)

**Preuve.**

- code : `pipeline/43_replication_orbite_pixels.py:44 — p_w = wilcoxon(a, b, alternative='less').pvalue si len(ok) ≥ objets_min_verdict (6) sinon nan`
- code : `pipeline/43_replication_orbite_pixels.py:48-49 et pipeline/46_reprise_orbite_pixels.py:46-47 — H1 « tenue » si p < 0,05, « réfutée » sinon, « non concluante (trop peu d'objets) » si n < 6`
- code : `registry/prereg_orbite_pixels_2026-12-09.json:123 et :129 — objets_min_verdict = 6 ; H1 = Wilcoxon unilatéral p < 0,05 en faveur de nos positions`
- code : `index.html:1506 — tuile : « non calculable avec si peu d'objets »`
- test : `tests/test_gel.py::test_fichier_scelle[pipeline/42_orbite_depuis_pixels.py] (idem [pipeline/43_replication_orbite_pixels.py], [pipeline/46_reprise_orbite_pixels.py], [src/trajectoires/images.py], [src/trajectoires/initial.py]) — chaque script scellé garde l'empreinte écrite dans le registre`
- test : `tests/test_registre.py::test_empreinte[prereg_orbite_pixels_2026-12-09.json-…] (idem verdict, additif, résultat de reprise) — un fichier du registre ne se réécrit pas sans que le test casse`
- test : `tests/test_configs.py::test_config_valide_et_sourcee[orbite_pixels] et ::test_scripts_migres_lisent_leur_config[42_orbite_depuis_pixels] — la config est valide et le script la lit`
- test : `AUCUN test ne vérifie le calcul numérique des objets (orbite, Wilcoxon, bootstrap) : il est prouvé par le gel du code et par le rejeu des résultats, pas par un test unitaire`
- sceau : registry/prereg_orbite_pixels_2026-12-09.json (tag git prereg-orbite-pixels, commit 667fbbd, 09/12/2026 17:42:30 +01:00, poussé avant le téléchargement des objets tirés) ; verdict registry/verdict_orbite_pixels_2026-12-09.json (tag verdict-orbite-pixels, 49e111b) ; additif registry/additif_orbite_pixels_reprise_2026-12-09.json (tag additif-orbite-pixels-reprise, 32a0ed0) ; résultat de la reprise registry/resultat_reprise_orbite_pixels_2026-12-09.json (commit 28fa7d7, sans tag). L'horodatage est celui de l'horloge locale de git, pas celui d'un tiers (docs/decouvertes.md, priorité 2 des questions ouvertes).
- rejouer : `.venv/bin/python pipeline/43_replication_orbite_pixels.py puis .venv/bin/python pipeline/46_reprise_orbite_pixels.py (depuis /Users/hugob/Dev/trajectoires ; réseau IRSA, JPL et MPC requis ; ATTENTION : ces commandes ÉCRASENT results/orbite_pixels_replication.json et results/orbite_pixels_reprise.json, qui portent les empreintes scellées. Pas de cible make pour les pixels vers l'orbite.) ; énumération des valeurs p minimales : boucle sur les sous-ensembles de rangs {1..n} (script : /private/tmp/claude-501/s/239419387922/scratchpad/labo-v4/verif_ch7.py, hors dépôt)`
- résultat : `results/orbite_pixels_reprise.json › wilcoxon_p_unilateral (NaN) et hypotheses.H1`

**Hypothèses.**

- Les différences d'erreur sont symétriques autour de 0 sous H0 : raisonnable, mais les erreurs varient sur 1,5 ordre de grandeur, donc le classement est dominé par les objets à grande erreur.
- Les objets sont indépendants : oui, car tirés parmi des astéroïdes distincts.
- On teste la différence en secondes d'arc, alors que la fourchette est calculée sur des log-rapports : deux échelles différentes pour le même objet.

**Limites.**

- Le test unilatéral ne peut pas détecter que le MPC est meilleur : par construction il ne teste que « nos pixels meilleurs ».
- Aucun test n'a été calculé du tout : la tuile ne porte pas de preuve, seulement une règle.
- La phrase de la page « probabilité que le hasard suffise » est une paraphrase approximative de la valeur p : c'est la probabilité d'obtenir un résultat au moins aussi favorable si nos pixels n'étaient pas meilleurs, pas la probabilité que le hasard « suffise ».
- Le seuil p < 0,05 n'est pas corrigé de plusieurs tests : il y a une seule hypothèse principale (H1), donc aucune correction n'est nécessaire ici.

**Questions du jury.**

- **Pourquoi exactement 6 objets ?** Le registre ne l'écrit pas. Mon calcul exact : pour n = 4 la plus petite valeur p possible est 0,0625 (test impossible) ; pour n = 5, 0,03125 (possible seulement si les 5 objets vont dans notre sens) ; pour n = 6, 0,0156 avec tolérance d'un objet perdant (p = 0,047 au pire). 6 est donc le plus petit effectif où le test peut survivre à une exception. C'est aussi le nombre de positions minimal et le nombre d'inconnues d'une orbite : coïncidence ou règle mnémotechnique, non établi.
- **Le test est unilatéral : n'est-ce pas favorable à votre hypothèse ?** C'est une hypothèse dirigée écrite avant (« en faveur de nos positions »). Un test bilatéral exigerait des p plus petits : il faudrait n = 6 avec tous du même côté (p = 2 × 0,0156 = 0,031) ; la tolérance d'un objet perdu disparaît. Le choix unilatéral rend le seuil plus facile à atteindre, il ne change pas qu'on n'a que 2 objets.
- **Avec un test de Wilcoxon sur des différences brutes, les objets les plus mal prédits ne dominent-ils pas ?** Oui : les rangs sont ceux de |E_nous − E_MPC| en secondes d'arc. Un objet à 230″ pèse plus qu'un objet à 13,6″ même si le rapport est de 2 dans les deux cas. Un classement des log-rapports serait plus homogène. Le script de T12 et celui-ci n'ont pas été comparés sur ce point.
- **Peut-on dire que nos pixels sont « meilleurs » avec les 2 objets ?** Non : H1 est « non concluante », valeur p non calculée. Si on la calculait quand même, p = 0,5 (n = 2).

### Erreur de mesure médiane, nous (tuile : 0,048″)

*tuile* · identifiant `orbite-tuile-erreur-mesure-mediane`

**En une phrase.** À quel point nos propres positions mesurées sur les pixels s'écartent de la position vraie : environ 0,048 seconde d'arc, soit une pièce de 2 cm vue d'environ 86 km (1″ correspond à 4 km). Elle réplique le critère H2 (≤ 0,08″).

**Ce qui est calculé.** Pour chaque pose où l'astre est retrouvé, on mesure la distance entre notre position et la position Horizons au même instant. On prend la médiane par objet, puis la médiane entre objets.

**Formule.**

`err_mesure(objet) = médiane_poses ( d(position mesurée, position Horizons) ) ; tuile = médiane_objets(err_mesure) ; H2 tenue ⇔ tuile ≤ 0,08″`

| Symbole | Sens |
|---|---|
| d | distance angulaire sur le ciel en ″ |

**Pas à pas, avec nos valeurs.**

1. 1. Quintenmatsijs : médiane de 37 mesures = 0,0483″. Vaasa : médiane de 33 mesures = 0,0475″.
2. 2. Médiane de 2 valeurs = (0,0483 + 0,0475) / 2 = 0,0479″.
3. 3. 0,0479 ≤ 0,08 → H2 « tenue ». Pour Cindygraber (hors tirage) : 0,032″ sur 26 poses, maximum 0,096″.
4. 4. Ordre de grandeur : 0,0479″ est environ 1/21 de la taille du pixel ZTF (1,012″) : on localise l'astre à une petite fraction de pixel.

**Algorithme : Centrage par filtre adapté sur découpe de 15′, calibration Gaia de degré choisi par validation croisée.** Sur une petite image autour de l'astéroïde, on lisse avec la forme d'une étoile (le filtre adapté) pour trouver les pics ; on convertit les pixels en ciel grâce aux étoiles Gaia de la même image (polynôme de degré 1 ou 2 choisi par validation croisée sur 5 plis) ; on retient la détection à moins de 4″ de la position Horizons.

*Pourquoi lui :* Même chaîne que T12 (0,087″ contre 0,176″ pour ZTF sur 93 paires, deux fois plus juste). Ici 0,048″ est une mesure sur des objets connus, brillants (V 17,5 à 17,8), avec recherche guidée.

| Alternative | Résultat | Pourquoi écartée |
|---|---|---|
| Position du catalogue ZTF | 0,176″ médian en T12 (registry/verdict_test_images_2026-12-09.json) | 2 fois moins juste que notre chaîne |
| WCS livré par ZTF seul | voir chapitre 6 | voir chapitre 6 |

*Référence :* Bertin, E. et Arnouts, S. (1996), « SExtractor : Software for source extraction », Astronomy & Astrophysics Supplement 117, 393 (la bibliothèque SEP du dépôt en dérive).

**Données.** source : orbite_replication.json › err_mesure_mediane_nous ; results/orbite_pixels/*.json › mesures[].err_horizons ; combien : 70 mesures retrouvées (37 + 33) sur 2 objets ; periode : 26/11/2025 – 08/02/2026 ; nettoyage : découpes de 15′ ; au moins 15 étoiles Gaia isolées pour calibrer ; rejet à 3 σ

**Preuve.**

- code : `pipeline/42_orbite_depuis_pixels.py:36-52 — calibre : Gaia propagé à la date, appariement 2″, étoiles isolées (> 6″), 5 plis, degré = minimum de la médiane des résidus`
- code : `pipeline/42_orbite_depuis_pixels.py:55-67 — mesure : détection filtre adapté, apparie à rayon_appariement_arcsec = 4″ de la position Horizons`
- code : `pipeline/43_replication_orbite_pixels.py:29,47,49 — médiane par objet puis entre objets ; H2 = mes_med ≤ 0,08`
- test : `tests/test_gel.py::test_fichier_scelle[pipeline/42_orbite_depuis_pixels.py] (idem [pipeline/43_replication_orbite_pixels.py], [pipeline/46_reprise_orbite_pixels.py], [src/trajectoires/images.py], [src/trajectoires/initial.py]) — chaque script scellé garde l'empreinte écrite dans le registre`
- test : `tests/test_registre.py::test_empreinte[prereg_orbite_pixels_2026-12-09.json-…] (idem verdict, additif, résultat de reprise) — un fichier du registre ne se réécrit pas sans que le test casse`
- test : `tests/test_configs.py::test_config_valide_et_sourcee[orbite_pixels] et ::test_scripts_migres_lisent_leur_config[42_orbite_depuis_pixels] — la config est valide et le script la lit`
- test : `AUCUN test ne vérifie le calcul numérique des objets (orbite, Wilcoxon, bootstrap) : il est prouvé par le gel du code et par le rejeu des résultats, pas par un test unitaire`
- sceau : registry/prereg_orbite_pixels_2026-12-09.json (tag git prereg-orbite-pixels, commit 667fbbd, 09/12/2026 17:42:30 +01:00, poussé avant le téléchargement des objets tirés) ; verdict registry/verdict_orbite_pixels_2026-12-09.json (tag verdict-orbite-pixels, 49e111b) ; additif registry/additif_orbite_pixels_reprise_2026-12-09.json (tag additif-orbite-pixels-reprise, 32a0ed0) ; résultat de la reprise registry/resultat_reprise_orbite_pixels_2026-12-09.json (commit 28fa7d7, sans tag). L'horodatage est celui de l'horloge locale de git, pas celui d'un tiers (docs/decouvertes.md, priorité 2 des questions ouvertes).
- rejouer : `.venv/bin/python pipeline/43_replication_orbite_pixels.py puis .venv/bin/python pipeline/46_reprise_orbite_pixels.py (depuis /Users/hugob/Dev/trajectoires ; réseau IRSA, JPL et MPC requis ; ATTENTION : ces commandes ÉCRASENT results/orbite_pixels_replication.json et results/orbite_pixels_reprise.json, qui portent les empreintes scellées. Pas de cible make pour les pixels vers l'orbite.)`
- résultat : `results/orbite_pixels_reprise.json › err_mesure_mediane_nous = 0,0479`

**Hypothèses.**

- Horizons est une vérité suffisante à 0,05″ pour ces objets de la ceinture principale à orbite bien connue : raisonnable.

**Limites.**

- La recherche est guidée par Horizons : on n'accepte que ce qui tombe à moins de 4″ de la bonne position. C'est un test de précision, pas de découverte.
- T12, sur des quadrants jamais vus et sans objet pré-sélectionné, donne 0,087″ et réfute H2 (≤ 0,08″) : les deux chiffres ne sont pas comparables, la cause de l'écart (0,087 contre 0,048) n'est pas établie. Hypothèses compatibles : objets plus brillants ici, découpes plus petites, recherche guidée.
- 2 objets seulement ; les médianes des objets écartés n'existent pas.

**Questions du jury.**

- **H2 était réfutée à 0,087″ en T12 et tenue à 0,048″ ici. Laquelle croire ?** Elles répondent à des questions différentes : T12 mesure tous les objets connus d'un quadrant entier (118 éligibles, 97 trouvés, objets jusqu'à V 19,5) ; ici, 2 objets d'environ V 17,5 sur découpes de 15′. Les deux sont préenregistrées ; la plus générale est 0,087″.
- **Quelle part d'erreur vient de la vérité elle-même ?** Non mesurée dans le dépôt pour cette chaîne. Les éphémérides JPL d'objets de la ceinture principale numérotés sont connues à bien mieux que 0,05″ en général (affirmation extérieure, non vérifiée ici).
- **Pourquoi la médiane et pas l'écart type ?** Les erreurs ont des queues épaisses (T12 : 2 % de valeurs extrêmes, écart type 2,87 contre 0,67 en robuste). La médiane ne s'en soucie pas, mais elle ne dit rien des erreurs extrêmes : ici le maximum de Cindygraber est 0,096″.

### H1 · Nos pixels prédisent mieux que le MPC / H2 · La justesse de nos mesures (liste des deux hypothèses)

*pour aller plus loin* · identifiant `orbite-h1-h2`

**En une phrase.** Les deux promesses écrites avant l'expérience et leur issue : H1 (nos pixels prédisent mieux) reste non concluante ; H2 (nos mesures sont justes à 0,08″ près) est tenue.

**Ce qui est calculé.** Deux règles de lecture écrites dans le préenregistrement : H1 vaut « tenue » si le Wilcoxon unilatéral donne p < 0,05 avec au moins 6 objets, « réfutée » sinon, « non concluante » avec moins de 6 objets. H2 vaut « tenue » si la médiane des erreurs de mesure est ≤ 0,08″.

**Formule.**

`H1 = non concluante si n < 6 ; sinon tenue si p < 0,05, réfutée sinon.  H2 = tenue si médiane_objets(err_mesure) ≤ 0,08″`

| Symbole | Sens |
|---|---|
| n | nombre d'objets retenus |
| p | valeur p du Wilcoxon unilatéral |

**Pas à pas, avec nos valeurs.**

1. 1. n = 2 < 6 → H1 « non concluante (trop peu d'objets) ».
2. 2. médiane des erreurs de mesure = 0,0479 ≤ 0,08 → H2 « tenue ».
3. 3. À la 1re passe : n = 1 → H1 non concluante ; H2 tenue sur 1 objet (0,048″).
4. 4. Le verdict officiel écrit : « la réplication ne tranche pas ».

**Algorithme : Règle de décision préenregistrée (hypothèses H1 et H2).** Une règle if/else sans jugement humain : le programme écrit lui-même « tenue », « réfutée » ou « non concluante ».

*Pourquoi lui :* Elle empêche de réinterpréter après avoir vu les nombres ; c'est la raison d'être du préenregistrement. Plusieurs critères du projet ont été réfutés par cette règle (M6, M11, M14, M22).

| Alternative | Résultat | Pourquoi écartée |
|---|---|---|
| Lecture libre du résultat | non utilisée | permettrait une lecture favorable (cas du critère à 50 % d'O1, noté en M7 comme choisi sans le dire) |

**Données.** source : orbite_replication.json › hypotheses ; combien : 2 hypothèses ; periode : 09/12/2026 ; nettoyage : aucun

**Preuve.**

- code : `pipeline/43_replication_orbite_pixels.py:48-49 et pipeline/46_reprise_orbite_pixels.py:46-47 — règle de lecture`
- code : `registry/prereg_orbite_pixels_2026-12-09.json:129-130 — texte de H1 et H2`
- code : `index.html:1509-1511 — liste H1 / H2`
- test : `tests/test_gel.py::test_fichier_scelle[pipeline/42_orbite_depuis_pixels.py] (idem [pipeline/43_replication_orbite_pixels.py], [pipeline/46_reprise_orbite_pixels.py], [src/trajectoires/images.py], [src/trajectoires/initial.py]) — chaque script scellé garde l'empreinte écrite dans le registre`
- test : `tests/test_registre.py::test_empreinte[prereg_orbite_pixels_2026-12-09.json-…] (idem verdict, additif, résultat de reprise) — un fichier du registre ne se réécrit pas sans que le test casse`
- test : `tests/test_configs.py::test_config_valide_et_sourcee[orbite_pixels] et ::test_scripts_migres_lisent_leur_config[42_orbite_depuis_pixels] — la config est valide et le script la lit`
- test : `AUCUN test ne vérifie le calcul numérique des objets (orbite, Wilcoxon, bootstrap) : il est prouvé par le gel du code et par le rejeu des résultats, pas par un test unitaire`
- sceau : registry/prereg_orbite_pixels_2026-12-09.json (tag git prereg-orbite-pixels, commit 667fbbd, 09/12/2026 17:42:30 +01:00, poussé avant le téléchargement des objets tirés) ; verdict registry/verdict_orbite_pixels_2026-12-09.json (tag verdict-orbite-pixels, 49e111b) ; additif registry/additif_orbite_pixels_reprise_2026-12-09.json (tag additif-orbite-pixels-reprise, 32a0ed0) ; résultat de la reprise registry/resultat_reprise_orbite_pixels_2026-12-09.json (commit 28fa7d7, sans tag). L'horodatage est celui de l'horloge locale de git, pas celui d'un tiers (docs/decouvertes.md, priorité 2 des questions ouvertes).
- rejouer : `.venv/bin/python pipeline/43_replication_orbite_pixels.py puis .venv/bin/python pipeline/46_reprise_orbite_pixels.py (depuis /Users/hugob/Dev/trajectoires ; réseau IRSA, JPL et MPC requis ; ATTENTION : ces commandes ÉCRASENT results/orbite_pixels_replication.json et results/orbite_pixels_reprise.json, qui portent les empreintes scellées. Pas de cible make pour les pixels vers l'orbite.)`
- résultat : `results/orbite_pixels_reprise.json › hypotheses = {H1: non concluante, H2: tenue} ; registry/resultat_reprise_orbite_pixels_2026-12-09.json`

**Hypothèses.**

- Le seuil 0,08″ pour H2 a été fixé avant le calcul et reprend le seuil de T12.

**Limites.**

- « non concluante » n'est pas « réfutée » : H1 peut être vraie.

**Questions du jury.**

- **H1 non concluante : pourquoi ne pas conclure « non » ?** Parce que 2 objets ne suffisent ni pour confirmer ni pour réfuter. Le registre écrit « la réplication ne tranche pas ».
- **H2 tenue sur 2 objets : peut-on la généraliser ?** Non, et le registre dit « TENUE, sur un seul objet » à la 1re passe. T12 est la mesure générale, et elle donne 0,087″ > 0,08″.
- **Le seuil de 0,08″ a-t-il été choisi pour être atteint ?** Il est repris de T12 (0,08″). Dans T12 il a été manqué (0,087″), ce qui montre qu'il n'était pas taillé pour réussir.

### Tableau : Objet · Magnitude V · Positions à nous · Positions MPC · Poses à prédire · Horizon max · Erreur, nous · Erreur, MPC · Erreur de mesure

*tableau* · identifiant `orbite-tableau-objets`

**En une phrase.** Le tableau complet des 10 objets : pour les 2 retenus, tous les nombres de l'expérience ; pour les 8 autres, la seule raison de leur exclusion.

**Ce qui est calculé.** Chaque colonne est lue dans le fichier de résultats : V (magnitude), nombre de positions mesurées par nous dans la fenêtre, nombre de positions MPC dans la même fenêtre, nombre de poses à prédire, plus longue durée de prédiction (jours après la première pose), erreur médiane de prédiction pour nous et pour le MPC, erreur médiane de mesure de nos positions.

**Formule.**

`ligne de l'objet = (V, n_nous, n_MPC, K, H_max, médiane_k E_nous(t_k), médiane_k E_MPC(t_k), médiane_poses err_mesure)`

| Symbole | Sens |
|---|---|
| K | nombre de poses ZTF après la fenêtre, auxquelles on compare la prédiction |
| H_max | plus grand horizon prédit, en jours après la première pose retenue |

**Pas à pas, avec nos valeurs.**

1. Quintenmatsijs : V 17,8 ; 6 positions à nous ; 26 au MPC ; 31 poses à prédire ; horizon max J+70,9 ; erreur nous 117″ ; erreur MPC 230″ ; erreur de mesure 0,048″ (37 mesures).
2. Vaasa : V 17,5 ; 6 ; 25 ; 27 poses ; J+69,8 ; 33,5″ ; 13,6″ ; 0,048″ (33 mesures).
3. Lecture en rapport : 117,1379 / 230,3186 = 0,51 (nous mieux) et 33,498 / 13,5991 = 2,46 (MPC mieux).
4. Les 8 autres lignes se terminent par « écarté : … » : voir la fiche des raisons.
5. Pour comparaison, Cindygraber (essai hors tirage) a V ≈ 17,5, 6 positions à nous, 23 au MPC, 20 poses prédites, jusqu'à J+73,8.

**Algorithme : Orbite par méthode de Gauss, puis moindres carrés (corrections différentielles) avec propagation N-corps.** La méthode de Gauss déduit une première orbite de trois positions seulement (la première, la médiane, la dernière). Elle peut donner plusieurs solutions possibles, appelées racines. Chaque racine sert de départ à un ajustement par moindres carrés, qui corrige les 6 nombres de l'état (position et vitesse dans l'espace) jusqu'à coller à toutes les positions mesurées. On garde la racine dont l'écart résiduel (rms) est le plus petit. L'orbite est ensuite propagée dans le temps par intégration numérique, en comptant l'attraction des planètes et un terme relativiste.

*Pourquoi lui :* Le tournoi des orbites (15 objets, arcs d'une nuit) a montré qu'à 24 h Gauss + corrections différentielles est indiscernable des méthodes lourdes : erreur médiane tous horizons 94″ contre 68″ (grille), 110″ (MCMC), 73″ (LOV), aucune paire d'orbites significative, pour 1 s de calcul contre 124 s pour la grille (docs/tournoi.md §2 et §6). Limite mesurée : à 3 h Gauss ne trouve aucune racine pour 5 objets sur 15. Sur nos arcs ZTF de 7 jours, 4 objets sur 10 échouent (3 « infs or NaNs », 1 sans racine) : la cause exacte n'est pas prouvée, aucune trace n'a été gardée (pipeline/43:24 coupe le message à 150 caractères).

| Alternative | Résultat | Pourquoi écartée |
|---|---|---|
| Grille adaptative sur la région admissible (candidat 7) | erreur médiane 68″ [27 ; 237] à 24 h, 124 s de calcul, 0 % d'échec à 3 h (docs/tournoi.md §2) | même précision que Gauss à 24 h, 100 fois plus lente ; pensée pour des arcs très courts, pas pour 6 positions sur 7 jours. Elle est citée comme piste de départ plus robuste (docs/chaine-images.md, « Suite »), non testée sur les pixels. |
| MCMC (candidat 8) | 110″ [39 ; 376] à 24 h, 43 s, 0 % d'échec à 3 h | plus lent, centre indiscernable de Gauss à 24 h ; désigné « gagnant » par la règle écrite mais de façon fragile (docs/tournoi.md §4) |
| Grand cercle / extrapolation linéaire (candidats 2 et 1) | 1 075″ et 1 123″ à 24 h tous horizons, soit 11 à 16 fois plus d'erreur que Gauss + DC | pas d'orbite physique : ils ne peuvent pas prédire à 70 jours (ils ne battent les orbites qu'à 3 h) |

*Référence :* Gauss, C. F. (1809), Theoria motus corporum coelestium in sectionibus conicis solem ambientium ; Milani, A. et Gronchi, G. F. (2010), Theory of Orbit Determination, Cambridge University Press.

**Données.** source : orbite_replication.json › objets[] (V, n_nous, n_mpc, stations_mpc, poses_predites, horizon_max_j, err_pred_nous, err_pred_mpc, err_mesure_nous, mesures) ; combien : 10 lignes, 2 complètes ; periode : 26/11/2025 – 08/02/2026 ; nettoyage : affichage : « absent » si la valeur n'est pas un nombre (index.html:1513-1515)

**Preuve.**

- code : `pipeline/43_replication_orbite_pixels.py:30-32 — les champs de la ligne d'un objet retenu`
- code : `index.html:1512-1516 — construction du tableau`
- code : `results/orbite_pixels/9569.json et 1507.json — détail pose par pose de Quintenmatsijs et de Vaasa`
- test : `tests/test_gel.py::test_fichier_scelle[pipeline/42_orbite_depuis_pixels.py] (idem [pipeline/43_replication_orbite_pixels.py], [pipeline/46_reprise_orbite_pixels.py], [src/trajectoires/images.py], [src/trajectoires/initial.py]) — chaque script scellé garde l'empreinte écrite dans le registre`
- test : `tests/test_registre.py::test_empreinte[prereg_orbite_pixels_2026-12-09.json-…] (idem verdict, additif, résultat de reprise) — un fichier du registre ne se réécrit pas sans que le test casse`
- test : `tests/test_configs.py::test_config_valide_et_sourcee[orbite_pixels] et ::test_scripts_migres_lisent_leur_config[42_orbite_depuis_pixels] — la config est valide et le script la lit`
- test : `AUCUN test ne vérifie le calcul numérique des objets (orbite, Wilcoxon, bootstrap) : il est prouvé par le gel du code et par le rejeu des résultats, pas par un test unitaire`
- sceau : registry/prereg_orbite_pixels_2026-12-09.json (tag git prereg-orbite-pixels, commit 667fbbd, 09/12/2026 17:42:30 +01:00, poussé avant le téléchargement des objets tirés) ; verdict registry/verdict_orbite_pixels_2026-12-09.json (tag verdict-orbite-pixels, 49e111b) ; additif registry/additif_orbite_pixels_reprise_2026-12-09.json (tag additif-orbite-pixels-reprise, 32a0ed0) ; résultat de la reprise registry/resultat_reprise_orbite_pixels_2026-12-09.json (commit 28fa7d7, sans tag). L'horodatage est celui de l'horloge locale de git, pas celui d'un tiers (docs/decouvertes.md, priorité 2 des questions ouvertes).
- rejouer : `.venv/bin/python pipeline/43_replication_orbite_pixels.py puis .venv/bin/python pipeline/46_reprise_orbite_pixels.py (depuis /Users/hugob/Dev/trajectoires ; réseau IRSA, JPL et MPC requis ; ATTENTION : ces commandes ÉCRASENT results/orbite_pixels_replication.json et results/orbite_pixels_reprise.json, qui portent les empreintes scellées. Pas de cible make pour les pixels vers l'orbite.)`
- résultat : `results/orbite_pixels_reprise.json › objets ; registry/verdict_orbite_pixels_2026-12-09.json › retenu (sha256_objets pour 9213 et 9569)`

**Hypothèses.**

- V (magnitude) vient de SkyBoT : c'est une magnitude prédite, pas mesurée par nous.

**Limites.**

- La colonne « Poses à prédire » compte les poses où NOTRE chaîne a retrouvé l'astre : le MPC est jugé aux mêmes poses, donc aucun avantage ni désavantage de sélection pour l'un des deux, mais la liste dépend des détections.
- « Erreur de mesure » est contre Horizons, avec recherche guidée.
- Les positions à nous (6) et MPC (25) sont des effectifs d'objets observés, pas de nuits.

**Questions du jury.**

- **Pourquoi 31 poses à prédire pour Quintenmatsijs mais 27 pour Vaasa ?** Parce que ce sont les poses ZTF retrouvées après la fenêtre : 52 poses profondes pour Quintenmatsijs, 34 pour Vaasa, dont 6 sont dans la fenêtre. Quintenmatsijs a 31 poses prédites sur 37 retrouvées moins 6 de la fenêtre.
- **L'horizon maximal est-il comparable entre objets ?** Il est à peu près le même (70,9 et 69,8 jours) car la fenêtre de recherche de poses est la même (jusqu'au 08/02/2026) ; ce n'est pas un horizon choisi, c'est celui de la dernière pose retrouvée.
- **Peut-on lire un lien entre magnitude et erreur dans ce tableau ?** Non : 2 lignes. V 17,8 donne l'erreur la plus grande (117″ et 230″) et V 17,5 la plus petite (33,5″ et 13,6″), mais l'écart tient aussi à la géométrie des poses et à la position de l'objet.

### Le verdict de la réplication, chiffre par chiffre : l'additif de reprise (champ « additif » du fichier de résultats de la page)

*pour aller plus loin* · identifiant `orbite-additif-de-reprise`

**En une phrase.** Après avoir vu que 5 objets sur 10 étaient tombés sur une panne de réseau, on a déclaré par écrit, avant de relancer, qu'on les retenterait seuls avec le même code ; le verdict d'origine reste intact et le résultat de la reprise est enregistré à part.

**Ce qui est calculé.** L'additif fixe une règle mécanique : seuls les objets dont l'exclusion correspond à une panne de réseau (motif d'expression régulière) sont retentés, avec 2 processus et jusqu'à 4 essais espacés de 0, 60, 180 puis 600 secondes. Les objets déjà calculés gardent leur résultat. La lecture de H1 et H2 est celle du script d'origine, recopiée sans changement. La reprise écrit un fichier distinct, results/orbite_pixels_reprise.json, que la page lit.

**Formule.**

`reprise = { objets dont le message d'exclusion correspond au motif réseau } ; pour chaque objet, ≤ 4 essais ; résultat final = résultats gardés ∪ résultats repris ; H1, H2 : mêmes règles`

| Symbole | Sens |
|---|---|
| motif réseau | HTTP Error (5xx\|408\|429) \| urlopen error \| timed out \| No route \| SSL \| Connection (reset\|refused\|aborted) \| Remote end closed |

**Pas à pas, avec nos valeurs.**

1. 1. 17:27:08 UTC : verdict de la 1re passe, tag verdict-orbite-pixels : 1 objet retenu sur 10, H1 non concluante.
2. 2. 17:27:52 UTC : additif poussé (tag additif-orbite-pixels-reprise, environ 45 secondes plus tard) : liste des 5 objets repris (1989 KF, 2001 OV60, Boyan, Vaasa, Starr) et des non repris (1999 NN11, Sveta, Davidvito, 1995 UX5).
3. 3. L'additif écrit « ce_qui_est_connu_avant : aucun résultat de calcul des 5 objets repris : leur suivi s'est arrêté au téléchargement » et recopie les empreintes sha256 de tout le code et du verdict.
4. 4. 18:02:58 UTC : résultat de la reprise. Vaasa : suivi complet du premier coup (nous 33,5″, MPC 13,6″). 1989 KF : 3 positions. 2001 OV60 : 4. Boyan : 4. Starr : NaN. Total retenu : 2.
5. 5. Pourquoi le verdict ne change pas, au sens strict : (a) le fichier du verdict est figé (empreinte d1e33e2f… dans tests/test_registre.py) ; (b) la règle de reprise est mécanique et indépendante du sens du résultat ; (c) elle ne vise que des objets sans aucun calcul ; (d) H1 reste « non concluante » car 2 < 6.
6. 6. Mais attention : la reprise AURAIT PU changer la conclusion. Si les 5 pannes avaient abouti, on aurait eu 6 objets retenus, le minimum pour calculer le Wilcoxon. Elle n'est pas neutre par construction ; elle l'est de fait parce que 2 < 6.

**Algorithme : Additif préenregistré : nouvelle tentative ciblée et bornée sur un motif d'erreur.** On définit à l'avance ce qu'est une « panne » (motif textuel), le nombre maximal d'essais et les attentes, et on ne rejoue que ces objets avec exactement le même code. Le résultat est ajouté au registre sans toucher au verdict d'origine.

*Pourquoi lui :* La règle d'origine ne distinguait pas une panne de réseau d'un échec de méthode et ne prévoyait pas de nouvelle tentative : 5 exclusions sur 10 étaient des pannes (HTTP 503, SSL, délai, hôte injoignable). Une reprise de tous les exclus aurait été de la pêche ; une reprise des seules pannes ne dépend pas du résultat.

| Alternative | Résultat | Pourquoi écartée |
|---|---|---|
| Accepter 1 objet sur 10 sans reprise | H1 non concluante dans les deux cas | jetterait 5 objets sur une cause sans lien avec la question |
| Retenter aussi les échecs « NaN » et « trop peu de positions » | non fait | ce sont des résultats déterministes ; rejouer serait chercher à les changer |

**Données.** source : registry/additif_orbite_pixels_reprise_2026-12-09.json ; registry/resultat_reprise_orbite_pixels_2026-12-09.json ; results/orbite_pixels_reprise.json ; combien : 5 objets repris sur 10 ; 1 seul a abouti (Vaasa) ; periode : 09/12/2026 17:27 à 18:03 UTC ; nettoyage : aucun

**Preuve.**

- code : `pipeline/46_reprise_orbite_pixels.py:12-14 — vérifie les empreintes de l'additif avant de tourner`
- code : `pipeline/46_reprise_orbite_pixels.py:17 — RESEAU = re.compile(motif de l'additif)`
- code : `pipeline/46_reprise_orbite_pixels.py:20-28 — tenter() : essais aux attentes [0, 60, 180, 600] s ; on s'arrête dès que l'objet n'est plus en panne réseau`
- code : `pipeline/46_reprise_orbite_pixels.py:32-36 — garde les 5 autres objets tels quels, ne reprend que les 5 désignés`
- code : `pipeline/46_reprise_orbite_pixels.py:39-52 — recalcule H1, H2 avec les règles de pipeline/43`
- test : `tests/test_gel.py::test_fichier_scelle[pipeline/42_orbite_depuis_pixels.py] (idem [pipeline/43_replication_orbite_pixels.py], [pipeline/46_reprise_orbite_pixels.py], [src/trajectoires/images.py], [src/trajectoires/initial.py]) — chaque script scellé garde l'empreinte écrite dans le registre`
- test : `tests/test_registre.py::test_empreinte[prereg_orbite_pixels_2026-12-09.json-…] (idem verdict, additif, résultat de reprise) — un fichier du registre ne se réécrit pas sans que le test casse`
- test : `tests/test_configs.py::test_config_valide_et_sourcee[orbite_pixels] et ::test_scripts_migres_lisent_leur_config[42_orbite_depuis_pixels] — la config est valide et le script la lit`
- test : `AUCUN test ne vérifie le calcul numérique des objets (orbite, Wilcoxon, bootstrap) : il est prouvé par le gel du code et par le rejeu des résultats, pas par un test unitaire`
- sceau : registry/prereg_orbite_pixels_2026-12-09.json (tag git prereg-orbite-pixels, commit 667fbbd, 09/12/2026 17:42:30 +01:00, poussé avant le téléchargement des objets tirés) ; verdict registry/verdict_orbite_pixels_2026-12-09.json (tag verdict-orbite-pixels, 49e111b) ; additif registry/additif_orbite_pixels_reprise_2026-12-09.json (tag additif-orbite-pixels-reprise, 32a0ed0) ; résultat de la reprise registry/resultat_reprise_orbite_pixels_2026-12-09.json (commit 28fa7d7, sans tag). L'horodatage est celui de l'horloge locale de git, pas celui d'un tiers (docs/decouvertes.md, priorité 2 des questions ouvertes).
- rejouer : `.venv/bin/python pipeline/43_replication_orbite_pixels.py puis .venv/bin/python pipeline/46_reprise_orbite_pixels.py (depuis /Users/hugob/Dev/trajectoires ; réseau IRSA, JPL et MPC requis ; ATTENTION : ces commandes ÉCRASENT results/orbite_pixels_replication.json et results/orbite_pixels_reprise.json, qui portent les empreintes scellées. Pas de cible make pour les pixels vers l'orbite.)`
- résultat : `results/orbite_pixels_reprise.json (empreinte 3595dccf…) ; registry/resultat_reprise_orbite_pixels_2026-12-09.json`

**Hypothèses.**

- Une panne de réseau est indépendante du résultat scientifique : sauf si elle touche plus souvent les poses lointaines ou faibles, c'est raisonnable ; non vérifié.

**Limites.**

- La règle ne regarde que le message d'exclusion final. Les téléchargements de poses qui échouent un à un (HTTP 503) sont avalés sans trace dans l'exclusion (pipeline/42:104-108) : 9213 et 17430 ont perdu 4 poses sur 8 et 4 sur 7 dans leur fenêtre, et n'ont pas été retentés.
- La reprise a été décidée après avoir vu le verdict : elle est déclarée, mais postérieure à la 1re passe. Le seul protège-fou est le caractère mécanique de la règle.
- Le résultat de la reprise n'a pas de tag git propre (seulement le commit 28fa7d7).

**Questions du jury.**

- **Un additif écrit après le verdict n'est-il pas une façon de retoucher le protocole ?** Oui, c'est une retouche, et elle est déclarée comme telle (« reprise déclarée comme telle »). Les garde-fous : verdict figé par empreinte, additif poussé avant le calcul (45 secondes après le verdict), règle mécanique, mêmes scripts scellés (empreintes recalculées par le script). Ce qui reste discutable : la décision de reprendre a été prise en voyant 5 pannes sur 10, ce qui ne peut pas être prouvé indépendant d'un résultat attendu.
- **Pourquoi dire que le verdict ne change pas alors que 1 est devenu 2 objets ?** Le verdict de la 1re passe est un texte figé : « non concluante : 1 objet sur 10 ». La reprise produit un second texte : « non concluante : 2 objets sur 10 ». La conclusion (H1 non concluante, H2 tenue) est la même ; les chiffres ont changé et sont publiés des deux côtés.
- **Combien aurait-il fallu d'objets repris et réussis pour conclure ?** Les 5 pannes ajoutées au 1 déjà retenu auraient donné 6, le minimum pour calculer p. Il en est sorti 1 seul de plus : la reprise ne pouvait pas, avec 5 candidats, apporter beaucoup plus que 6.
- **Cette reprise a-t-elle supprimé la cause réseau ?** Pas entièrement : à la reprise, 1989 KF a encore perdu des poses (9 sur 34 en HTTP 503 dans results/orbite_pixels/17430.json) sans que cela déclenche un nouvel essai. La conclusion « la panne réseau n'était pas le vrai goulot » est vraie pour les 5 objets repris au niveau objet, pas au niveau pose : voir la fiche sur la cadence.

### Les 10 objets tirés au sort : « un objet est écarté quand… les images ne donnent pas assez de positions » (la cadence de ZTF, goulot de la chaîne)

*tableau* · identifiant `orbite-cadence-ztf-goulot`

**En une phrase.** ZTF ne regarde pas notre astéroïde sur commande : il repasse sur son champ seulement quelques nuits par semaine, donc dans 7 jours il y a souvent trop peu de poses pour ajuster une orbite avec au moins 6 positions.

**Ce qui est calculé.** On compte, pour chaque objet dont le détail est gardé, le nombre de poses ZTF retenues dans les 7 jours de la fenêtre, le nombre de nuits distinctes, le nombre de positions réellement mesurées, et le nombre de poses perdues par une erreur de téléchargement. Le constat du registre est : « 3 ou 4 poses pour la plupart des objets, sous le minimum de 6 » ; ce décompte est fait ici par moi à partir des fichiers results/orbite_pixels/*.json, il n'est pas écrit dans le registre.

**Formule.**

`n_positions(fenêtre) = n_poses_retenues(fenêtre) − n_poses_perdues(réseau) − n_poses_non_trouvées ; objet utilisable ⇔ n_positions ≥ 6`

| Symbole | Sens |
|---|---|
| poses retenues | poses de 30 s, seeing < 3″, profondeur > V + 1 mag, dans [t0 ; t0 + 7 j] |
| perdues | poses dont le téléchargement a renvoyé HTTP 503 : pipeline/42:104-108 les range en « trouve = False » |

**Pas à pas, avec nos valeurs.**

1. Objet : poses retenues dans les 7 jours → nuits (≈) → positions mesurées → perdues par HTTP 503
2. Vaasa (1507) : 6 → 3 nuits → 6 → 0 : retenu
3. Quintenmatsijs (9569) : 10 → 7 nuits → 6 → 4 : retenu, mais avec 6 des 10 poses
4. Cindygraber (7605) : 6 → 4 nuits → 6 → 0 : retenu (hors tirage)
5. Boyan (3681) : 4 → 3 nuits → 4 → 0 : écarté, vrai manque de poses (cadence)
6. 2001 OV60 (88333) : 4 → 2 nuits → 4 → 0 : écarté, vrai manque de poses (cadence)
7. 1995 UX5 (9213) : 8 → 4 nuits → 4 → 4 : écarté ; sans les pannes il aurait eu jusqu'à 8 positions
8. 1989 KF (17430) : 7 → 4 nuits → 3 → 4 : écarté ; sans les pannes jusqu'à 7 positions
9. Lecture : la cadence explique 2 des 4 exclusions pour « trop peu de positions » (Boyan, 2001 OV60) ; pour 1995 UX5 et 1989 KF, la moitié des poses de la fenêtre a été perdue par erreur HTTP 503. Pour les 4 échecs numériques (1999 NN11, Sveta, Davidvito, Starr), le nombre de positions n'est pas gardé : non prouvé.

**Algorithme : Fenêtre d'ajustement de durée fixe : 7 jours à partir de la première pose retrouvée.** On fixe une durée (7 jours), pas un nombre de poses. Tout ce qui tombe dans ces 7 jours sert à ajuster l'orbite, tout ce qui suit sert à tester. Le nombre de positions dépend donc de la cadence du télescope.

*Pourquoi lui :* Choisie sur Cindygraber (6 poses en 6 jours) puis reprise sans changement pour les 10 objets, pour comparer à armes égales avec une fenêtre de même durée pour le MPC. C'est le choix qui crée le goulot : le registre propose d'y remédier.

| Alternative | Résultat | Pourquoi écartée |
|---|---|---|
| Fenêtre fixée en nombre de poses (par exemple les 6 premières) | non testé | proposé dans la « Suite » de docs/chaine-images.md ; demandera un nouveau préenregistrement |
| Joindre nos positions à celles du MPC | non testé | proposé dans la « Suite » ; changerait la question (aider le MPC plutôt que le concurrencer) |
| Départ de l'ajustement par la grille d'une nuit plutôt que par Gauss | non testé sur les pixels | proposé ; au tournoi la grille a 0 % d'échec à 3 h contre 34 % pour Gauss + DC |

*Référence :* Bellm, E. C. et al. (2019), « The Zwicky Transient Facility: System Overview, Performance, and First Results », Publications of the Astronomical Society of the Pacific 131, 018002 (cadence du relevé public ; le chiffre exact n'est pas vérifié dans le dépôt).

**Données.** source : results/orbite_pixels/*.json › mesures[] (pose, trouve, erreur) ; décompte refait par moi avec la date contenue dans l'identifiant de pose (filefracday) ; combien : 7 objets dont le détail existe (1507, 9569, 7605, 3681, 88333, 9213, 17430) ; periode : 26/11/2025 – 08/02/2026 ; nettoyage : poses de 30 s, seeing < 3″, profondeur limite > V + 1 mag (pipeline/42:95-100) ; fenêtre [t0 − 0,3 j ; t0 + 7 j] autour de la première pose retrouvée

**Preuve.**

- code : `pipeline/42_orbite_depuis_pixels.py:93-100 — sélection des poses : toutes les poses de chaque jour de la fenêtre d'éphéméride (réponse d'IRSA), puis exptime = 30, seeing < 3, maglimit > V + 1`
- code : `pipeline/42_orbite_depuis_pixels.py:103-108 — une exception pendant la mesure d'une pose (dont HTTP 503) donne trouve = False avec le message dans « erreur »`
- code : `pipeline/42_orbite_depuis_pixels.py:109-111 — fenêtre : bons = trouvés non ambigus ; fit = jd ≤ t0 + 7 j`
- code : `results/orbite_pixels_replication.log:6-45 — journal de la 1re passe : lignes « HTTP Error 503: Service Temporarily Unavailable » en série pour 1995 UX5`
- code : `registry/resultat_reprise_orbite_pixels_2026-12-09.json › lecture : « la panne réseau n'était pas le vrai goulot. Une fenêtre de 7 jours ne donne à ZTF que 3 ou 4 poses pour la plupart des objets »`
- test : `tests/test_gel.py::test_fichier_scelle[pipeline/42_orbite_depuis_pixels.py] (idem [pipeline/43_replication_orbite_pixels.py], [pipeline/46_reprise_orbite_pixels.py], [src/trajectoires/images.py], [src/trajectoires/initial.py]) — chaque script scellé garde l'empreinte écrite dans le registre`
- test : `tests/test_registre.py::test_empreinte[prereg_orbite_pixels_2026-12-09.json-…] (idem verdict, additif, résultat de reprise) — un fichier du registre ne se réécrit pas sans que le test casse`
- test : `tests/test_configs.py::test_config_valide_et_sourcee[orbite_pixels] et ::test_scripts_migres_lisent_leur_config[42_orbite_depuis_pixels] — la config est valide et le script la lit`
- test : `AUCUN test ne vérifie le calcul numérique des objets (orbite, Wilcoxon, bootstrap) : il est prouvé par le gel du code et par le rejeu des résultats, pas par un test unitaire`
- sceau : registry/prereg_orbite_pixels_2026-12-09.json (tag git prereg-orbite-pixels, commit 667fbbd, 09/12/2026 17:42:30 +01:00, poussé avant le téléchargement des objets tirés) ; verdict registry/verdict_orbite_pixels_2026-12-09.json (tag verdict-orbite-pixels, 49e111b) ; additif registry/additif_orbite_pixels_reprise_2026-12-09.json (tag additif-orbite-pixels-reprise, 32a0ed0) ; résultat de la reprise registry/resultat_reprise_orbite_pixels_2026-12-09.json (commit 28fa7d7, sans tag). L'horodatage est celui de l'horloge locale de git, pas celui d'un tiers (docs/decouvertes.md, priorité 2 des questions ouvertes). Le décompte ci-dessus n'est pas scellé : il vient de ma relecture des fichiers de résultats.
- rejouer : `Python : pour chaque results/orbite_pixels/<num>.json, convertir filefracday en jd, compter les mesures dans [t0 − 0,3 ; t0 + 7] j et leur champ « erreur » (script : /private/tmp/claude-501/s/239419387922/scratchpad/labo-v4/verif_ch7.py, hors dépôt)`
- résultat : `results/orbite_pixels/*.json ; registry/resultat_reprise_orbite_pixels_2026-12-09.json › bilan_des_10`

**Hypothèses.**

- La cadence de ZTF est une contrainte de l'instrument, pas du hasard : raisonnable, mais la fenêtre de 7 jours a été choisie sur un seul objet.
- Les poses perdues par HTTP 503 auraient donné des positions valides : non prouvé (non rejoué).

**Limites.**

- Les 4 échecs numériques n'ont pas laissé de fichier de détail : on ne peut pas dire combien de positions ils avaient.
- Ma lecture suppose que « nuit » ≈ jour entier de décalage depuis la première pose : approximation.
- Je n'ai pas rejoué les poses perdues : « 1995 UX5 aurait eu 8 positions » est une borne, pas un résultat.

**Questions du jury.**

- **Le registre dit que la panne réseau n'était pas le goulot. Vos chiffres disent autre chose ?** Pour les 5 objets repris, au niveau de l'objet : oui, le registre a raison (Vaasa réussit, les autres tombent sur 3-4 positions ou NaN). Mais au niveau des poses, 1995 UX5 a perdu 24 poses sur 37 en HTTP 503, 1989 KF 9 sur 34 même pendant la reprise, 2001 OV60 12 sur 26 hors fenêtre, Quintenmatsijs 4 de ses 10 poses de fenêtre. Ces pertes ne sont pas comptées comme pannes par la règle. Le goulot est donc double : cadence pour 2 objets, réseau et cadence mêlés pour 2 autres. Non prouvé pour les 4 échecs numériques.
- **Quintenmatsijs est retenu avec 6 positions : un autre jour réseau aurait-il donné 10 ?** Oui : sa fenêtre contenait 10 poses retenues dont 4 en HTTP 503. Son résultat (117″ contre 230″) est celui d'un sous-ensemble tiré par la panne. Rejouer avec toutes les poses donnerait un autre ajustement ; la reproductibilité des erreurs n'est pas garantie.
- **Combien de poses faut-il, et comment vérifier que ZTF en fournit ?** Au minimum 6 positions (12 mesures pour 6 inconnues). En fenêtre de 7 jours, Boyan en a eu 4 sur 3 nuits et 2001 OV60 4 sur 2 nuits : la cadence réelle est de 2 à 4 nuits par semaine pour ces champs. Pour le vérifier à grande échelle, il faudrait interroger IRSA pour tous les candidats avant le tirage et exiger ≥ 6 poses dans la fenêtre.
- **Quel chiffre de cadence ZTF faut-il croire ?** Celui du dépôt est « quelques nuits par semaine » (docs/chaine-images.md). La littérature (Bellm et al. 2019) décrit un relevé public avec revisites en g et r séparées de quelques nuits ; je n'ai pas vérifié l'article ici. Les poses retrouvées ici donnent 2 à 4 nuits par fenêtre de 7 jours pour 6 des 7 objets, 7 pour Quintenmatsijs.

### Poses mesurées par nous (tuile : 26 sur 28, 2 non trouvées) — Cindygraber

*tuile* · identifiant `orbite-vue-tuile-poses-mesurees`

**En une phrase.** Sur 28 images où Cindygraber aurait dû apparaître, notre chaîne l'a retrouvé et mesuré sur 26.

**Ce qui est calculé.** Décompte des mesures dont le champ « trouve » est vrai et qui ont une erreur contre Horizons, rapporté au nombre total de poses retenues. Les 2 non trouvées n'ont aucune source appariée à moins de 4″ de la position attendue.

**Formule.**

`trouvées = |{ poses : trouve ∧ err_horizons défini }| = 26 ; total = 28 ; manquantes = 28 − 26 = 2`

| Symbole | Sens |
|---|---|
| trouve | vrai si une source détectée est à moins de rayon_appariement_arcsec (4″) de la position Horizons |

**Pas à pas, avec nos valeurs.**

1. 1. 30 poses contiennent Cindygraber dans le champ ; 28 sont assez profondes (maglimit > V + 1 = 18,5).
2. 2. 26 sont retrouvées, 2 non (20251221505232 et 20260206317500), aucune erreur de téléchargement n'est signalée sur ces deux.
3. 3. 0 mesure ambiguë (aucune autre source à moins de 3″).

**Algorithme : Mesure de position : découpe de 15′, filtre adapté, calibration Gaia, appariement à 4″ de la position Horizons.** On télécharge un carré de 15′ de la pose autour de l'astre attendu. On retire le fond, on lisse avec la forme d'une étoile (filtre adapté) pour repérer les sources. On calibre pixels → ciel avec les étoiles Gaia de la même image (polynôme de degré 1 ou 2 choisi par validation croisée à 5 plis, au moins 15 étoiles). On garde la source la plus proche de la position Horizons, si elle est à moins de 4″.

*Pourquoi lui :* C'est la chaîne de T12, jugée sur des quadrants jamais vus : 0,087″ contre 0,176″ pour le catalogue ZTF, nos positions meilleures dans 81,7 % des 93 paires. Ici elle mesure 0,032″ sur Cindygraber (brillant, connu, recherche guidée).

| Alternative | Résultat | Pourquoi écartée |
|---|---|---|
| WCS livré par ZTF | médiane 0,176″ en T12 (registry/verdict_test_images_2026-12-09.json), 2 fois moins juste | moins juste que notre régression sur Gaia (chapitre 6) |

*Référence :* Bertin, E. et Arnouts, S. (1996), « SExtractor : Software for source extraction », Astronomy & Astrophysics Supplement 117, 393 (SEP en dérive) ; Gaia Collaboration (2023), « Gaia Data Release 3 : Summary of the content and survey properties », Astronomy & Astrophysics 674, A1.

**Données.** source : results/orbite_pixels.json › mesures ; combien : 28 poses, 26 retrouvées ; periode : 26/11/2025 – 08/02/2026 ; nettoyage : poses de 30 s, seeing < 3″, profondeur > V + 1

**Preuve.**

- code : `pipeline/42_orbite_depuis_pixels.py:55-67 — mesure() : trouve = False si aucun appariement à 4″`
- code : `index.html:1078 — tuile`
- test : `tests/test_gel.py::test_fichier_scelle[pipeline/42_orbite_depuis_pixels.py] (idem [pipeline/43_replication_orbite_pixels.py], [pipeline/46_reprise_orbite_pixels.py], [src/trajectoires/images.py], [src/trajectoires/initial.py]) — chaque script scellé garde l'empreinte écrite dans le registre`
- test : `tests/test_configs.py::test_config_valide_et_sourcee[orbite_pixels] et ::test_scripts_migres_lisent_leur_config[42_orbite_depuis_pixels] — la config est valide et le script la lit`
- test : `AUCUN test ne vérifie le calcul numérique des objets (orbite, Wilcoxon, bootstrap) : il est prouvé par le gel du code et par le rejeu des résultats, pas par un test unitaire`
- sceau : non scellé (exploratoire) : pipeline/42 et results/orbite_pixels.json datent du commit 86f4874 (17:40:11), avant le préenregistrement de la réplication (commit 667fbbd, 17:42:30)
- rejouer : `.venv/bin/python pipeline/42_orbite_depuis_pixels.py (depuis /Users/hugob/Dev/trajectoires ; réseau requis sauf cache data/external/ztf ; écrit results/orbite_pixels.json ; pas de cible make)`
- résultat : `results/orbite_pixels.json › mesures[].trouve`

**Hypothèses.**

- L'absence de détection est liée à la profondeur ou à la position sur le capteur, pas à un biais de la méthode : non vérifié pour les 2 poses.

**Limites.**

- On ne sait pas pourquoi 2 poses ne sont pas retrouvées (pas de message d'erreur) ; Cindygraber est brillant (V ≈ 17,5), le taux serait plus bas pour un objet faible : 2001 OV60 (V 18) a 13 poses non retrouvées sur 26, dont 12 en HTTP 503.
- Un taux de 26/28 = 93 % n'est pas un rappel au sens de T12 (82 %) : ici l'objet est connu et la recherche est guidée.

**Questions du jury.**

- **Pourquoi 2 poses perdues ne sont-elles pas expliquées ?** Parce que mesure() ne note pas la cause d'une non-détection (pipeline/42:63-64 renvoie seulement trouve = False). Les causes plausibles (objet sous le seuil de détection, bord de capteur, fantôme) ne sont pas distinguées. Non prouvé.
- **Ce taux de 93 % est-il comparable à T12 ?** Non : T12 donne un rappel de 82,2 % (97 retrouvés sur 118 éligibles) sur 6 quadrants jamais vus, sur des objets jusqu'à V 19,5 ; ici un objet brillant et connu, retrouvé à 4″ près d'une position Horizons.
- **Une pose non trouvée est-elle un échec ou une information ?** Pour l'orbite c'est une perte de position : 2 sur 28. Les deux poses manquantes sont après la fenêtre (à J+25,0 et J+71,9 environ) : elles n'ont pas privé l'ajustement de positions, elles retirent seulement 2 cibles de la prédiction.

### Erreur médiane de mesure (tuile : 0,032″, maximum 0,096″) — Cindygraber

*tuile* · identifiant `orbite-vue-tuile-erreur-mediane-mesure`

**En une phrase.** À quel point nos positions de Cindygraber s'écartent de la position vraie : 0,032 seconde d'arc au milieu, 0,096″ au pire, soit environ 1/32 de pixel.

**Ce qui est calculé.** Pour chacune des 26 poses retrouvées, distance angulaire entre notre position mesurée et la position Horizons au milieu de pose. On affiche la médiane et le maximum.

**Formule.**

`err_horizons(pose) = d( (α_mesuré, δ_mesuré), (α_Horizons, δ_Horizons) ) en ″ ; tuile = médiane_26(err_horizons)`

| Symbole | Sens |
|---|---|
| α, δ | ascension droite et déclinaison, les deux coordonnées d'une position sur le ciel |

**Pas à pas, avec nos valeurs.**

1. 1. 26 erreurs, de 0,0107″ à 0,0955″.
2. 2. Médiane = 0,03195″ (affichée 0,032″) ; 90e centile 0,074″ ; maximum 0,0955″.
3. 3. Ces mesures sont sur 2 filtres : 14 en zr, 12 en zg.
4. 4. Rapport signal sur bruit des détections : de 40,7 à 427,8 (médiane 165,4).

**Algorithme : Mesure de position : découpe de 15′, filtre adapté, calibration Gaia, appariement à 4″ de la position Horizons.** On télécharge un carré de 15′ de la pose autour de l'astre attendu. On retire le fond, on lisse avec la forme d'une étoile (filtre adapté) pour repérer les sources. On calibre pixels → ciel avec les étoiles Gaia de la même image (polynôme de degré 1 ou 2 choisi par validation croisée à 5 plis, au moins 15 étoiles). On garde la source la plus proche de la position Horizons, si elle est à moins de 4″.

*Pourquoi lui :* C'est la chaîne de T12, jugée sur des quadrants jamais vus : 0,087″ contre 0,176″ pour le catalogue ZTF, nos positions meilleures dans 81,7 % des 93 paires. Ici elle mesure 0,032″ sur Cindygraber (brillant, connu, recherche guidée).

| Alternative | Résultat | Pourquoi écartée |
|---|---|---|
| WCS livré par ZTF | médiane 0,176″ en T12 (registry/verdict_test_images_2026-12-09.json), 2 fois moins juste | moins juste que notre régression sur Gaia (chapitre 6) |

*Référence :* Bertin, E. et Arnouts, S. (1996), « SExtractor : Software for source extraction », Astronomy & Astrophysics Supplement 117, 393 (SEP en dérive) ; Gaia Collaboration (2023), « Gaia Data Release 3 : Summary of the content and survey properties », Astronomy & Astrophysics 674, A1.

**Données.** source : results/orbite_pixels.json › mesures[].err_horizons ; combien : 26 poses ; periode : 26/11/2025 – 08/02/2026 ; nettoyage : mesures ambiguës exclues du calcul d'orbite (aucune ici)

**Preuve.**

- code : `pipeline/42_orbite_depuis_pixels.py:65-67 — err_horizons = round(d[0], 4), ambigu, snr, degré, étoiles`
- code : `index.html:1079 — tuile avec médiane et maximum`
- test : `tests/test_gel.py::test_fichier_scelle[pipeline/42_orbite_depuis_pixels.py] (idem [pipeline/43_replication_orbite_pixels.py], [pipeline/46_reprise_orbite_pixels.py], [src/trajectoires/images.py], [src/trajectoires/initial.py]) — chaque script scellé garde l'empreinte écrite dans le registre`
- test : `tests/test_configs.py::test_config_valide_et_sourcee[orbite_pixels] et ::test_scripts_migres_lisent_leur_config[42_orbite_depuis_pixels] — la config est valide et le script la lit`
- test : `AUCUN test ne vérifie le calcul numérique des objets (orbite, Wilcoxon, bootstrap) : il est prouvé par le gel du code et par le rejeu des résultats, pas par un test unitaire`
- sceau : non scellé (exploratoire) : pipeline/42 et results/orbite_pixels.json datent du commit 86f4874 (17:40:11), avant le préenregistrement de la réplication (commit 667fbbd, 17:42:30)
- rejouer : `.venv/bin/python pipeline/42_orbite_depuis_pixels.py (depuis /Users/hugob/Dev/trajectoires ; réseau requis sauf cache data/external/ztf ; écrit results/orbite_pixels.json ; pas de cible make)`
- résultat : `results/orbite_pixels.json › mesures`

**Hypothèses.**

- Horizons est la bonne position à ce niveau de précision (voir la fiche H2).

**Limites.**

- Recherche guidée : seule une source à moins de 4″ de Horizons peut être retenue.
- Un seul objet, un seul champ.

**Questions du jury.**

- **Pourquoi 0,032″ ici et 0,087″ en T12 ?** T12 prend tous les astéroïdes connus de 8 quadrants (objets jusqu'à V 19,5, 97 trouvés), ici un objet brillant. Les causes de l'écart (magnitude, découpe de 15′ plutôt qu'un quadrant entier, degré de calibration plus bas) ne sont pas séparées : non prouvé.
- **L'erreur dépend-elle du rapport signal sur bruit ?** Je n'ai pas calculé la corrélation pour cette fiche. Le fichier contient « snr » et « err_horizons » pour chaque pose : c'est vérifiable. Non fait.
- **Cette précision est-elle compatible avec l'erreur de l'orbite ?** Elle l'explique en partie : 0,03″ de bruit de mesure donne des erreurs d'orbite qui croissent jusqu'à 82″ à J+74 par propagation. Le rapport entre erreur de nos pixels et celle du MPC (≈ 4,6) est du même ordre que le rapport de leurs rms d'ajustement (0,0807 / 0,0127 ≈ 6,4) mais pas égal.

### rms d'ajustement, nos pixels (tuile : 0,013″, 6 poses sur 5,96 jours) — Cindygraber

*tuile* · identifiant `orbite-vue-tuile-rms-ajustement-nous`

**En une phrase.** À quel point l'orbite ajustée colle aux 6 positions qu'on lui a données : à 0,013 seconde d'arc près ; mais comme il n'y a que 6 positions, ce chiffre est trop flatteur.

**Ce qui est calculé.** Après l'ajustement, on calcule la racine de la moyenne des carrés (rms) des résidus (position mesurée moins position de l'orbite) sur les positions gardées, composantes RA·cosδ et δ confondues.

**Formule.**

`rms = √( (1 / 2n) · Σ_i ( ΔRA_i · cos δ_i )² + Δδ_i² )`

| Symbole | Sens |
|---|---|
| n | nombre de positions gardées dans l'ajustement (6) |
| ΔRA, Δδ | écart entre position mesurée et position de l'orbite ajustée, en ″ |

**Pas à pas, avec nos valeurs.**

1. 1. Ajustement : 6 positions, soit 12 mesures, pour 6 inconnues (A2 fixé à 0) : 6 degrés de liberté.
2. 2. rms = 0,0127″, sur un arc de 5,958 jours (src/yarkovsky.py:46 : sqrt((r0**2).mean()) sans correction de degrés de liberté).
3. 3. Les 6 positions ont pourtant une erreur de 0,0120 à 0,0804″ contre Horizons (rms 0,0485″, médiane 0,0334″). L'orbite ajustée s'approche donc des 6 positions plus que celles-ci ne s'approchent de la vérité : c'est le signe du sur-ajustement avec peu de degrés de liberté.
4. 4. Pour comparaison : 1989 KF avait 3 positions (6 mesures, 6 inconnues) : rms = 0,0 exactement ; Boyan 4 positions : 0,0065″.

**Algorithme : Orbite par méthode de Gauss, puis moindres carrés (corrections différentielles) avec propagation N-corps.** La méthode de Gauss déduit une première orbite de trois positions seulement (la première, la médiane, la dernière). Elle peut donner plusieurs solutions possibles, appelées racines. Chaque racine sert de départ à un ajustement par moindres carrés, qui corrige les 6 nombres de l'état (position et vitesse dans l'espace) jusqu'à coller à toutes les positions mesurées. On garde la racine dont l'écart résiduel (rms) est le plus petit. L'orbite est ensuite propagée dans le temps par intégration numérique, en comptant l'attraction des planètes et un terme relativiste.

*Pourquoi lui :* Le tournoi des orbites (15 objets, arcs d'une nuit) a montré qu'à 24 h Gauss + corrections différentielles est indiscernable des méthodes lourdes : erreur médiane tous horizons 94″ contre 68″ (grille), 110″ (MCMC), 73″ (LOV), aucune paire d'orbites significative, pour 1 s de calcul contre 124 s pour la grille (docs/tournoi.md §2 et §6). Limite mesurée : à 3 h Gauss ne trouve aucune racine pour 5 objets sur 15. Sur nos arcs ZTF de 7 jours, 4 objets sur 10 échouent (3 « infs or NaNs », 1 sans racine) : la cause exacte n'est pas prouvée, aucune trace n'a été gardée (pipeline/43:24 coupe le message à 150 caractères).

| Alternative | Résultat | Pourquoi écartée |
|---|---|---|
| Grille adaptative sur la région admissible (candidat 7) | erreur médiane 68″ [27 ; 237] à 24 h, 124 s de calcul, 0 % d'échec à 3 h (docs/tournoi.md §2) | même précision que Gauss à 24 h, 100 fois plus lente ; pensée pour des arcs très courts, pas pour 6 positions sur 7 jours. Elle est citée comme piste de départ plus robuste (docs/chaine-images.md, « Suite »), non testée sur les pixels. |
| MCMC (candidat 8) | 110″ [39 ; 376] à 24 h, 43 s, 0 % d'échec à 3 h | plus lent, centre indiscernable de Gauss à 24 h ; désigné « gagnant » par la règle écrite mais de façon fragile (docs/tournoi.md §4) |
| Grand cercle / extrapolation linéaire (candidats 2 et 1) | 1 075″ et 1 123″ à 24 h tous horizons, soit 11 à 16 fois plus d'erreur que Gauss + DC | pas d'orbite physique : ils ne peuvent pas prédire à 70 jours (ils ne battent les orbites qu'à 3 h) |

*Référence :* Gauss, C. F. (1809), Theoria motus corporum coelestium in sectionibus conicis solem ambientium ; Milani, A. et Gronchi, G. F. (2010), Theory of Orbit Determination, Cambridge University Press.

**Données.** source : results/orbite_pixels.json › ajustement = {n: 6, arc_j: 5,958, rms_arcsec: 0,0127} ; combien : 6 positions ; periode : du 26/11/2025 (J+0) à J+5,96 ; nettoyage : rejet à 3 σ à partir de la 3e itération, seuil minimal 1″ : aucune position rejetée à ce niveau de bruit

**Preuve.**

- code : `src/trajectoires/yarkovsky.py:34-48 — ajuste7 : rms = sqrt((r0[garde]**2).mean()), rejet à 3 σ si it ≥ 2`
- code : `pipeline/42_orbite_depuis_pixels.py:113-115 — ajustement : n, arc_j, rms_arcsec`
- code : `docs/chaine-images.md:142-144 — « 6 mesures pour 6 paramètres, donc aucun degré de liberté : le rms ne veut rien dire » (affirmation corrigée : 6 degrés de liberté)`
- test : `tests/test_gel.py::test_fichier_scelle[pipeline/42_orbite_depuis_pixels.py] (idem [pipeline/43_replication_orbite_pixels.py], [pipeline/46_reprise_orbite_pixels.py], [src/trajectoires/images.py], [src/trajectoires/initial.py]) — chaque script scellé garde l'empreinte écrite dans le registre`
- test : `tests/test_configs.py::test_config_valide_et_sourcee[orbite_pixels] et ::test_scripts_migres_lisent_leur_config[42_orbite_depuis_pixels] — la config est valide et le script la lit`
- test : `AUCUN test ne vérifie le calcul numérique des objets (orbite, Wilcoxon, bootstrap) : il est prouvé par le gel du code et par le rejeu des résultats, pas par un test unitaire`
- sceau : non scellé (exploratoire) : pipeline/42 et results/orbite_pixels.json datent du commit 86f4874 (17:40:11), avant le préenregistrement de la réplication (commit 667fbbd, 17:42:30)
- rejouer : `.venv/bin/python pipeline/42_orbite_depuis_pixels.py (depuis /Users/hugob/Dev/trajectoires ; réseau requis sauf cache data/external/ztf ; écrit results/orbite_pixels.json ; pas de cible make)`
- résultat : `results/orbite_pixels.json › ajustement`

**Hypothèses.**

- Bruit gaussien indépendant sur chaque composante : simplification ; les erreurs réelles sont corrélées par station et par nuit (A5, M21).

**Limites.**

- Un rms ne mesure pas la précision de l'orbite : l'erreur de prédiction à J+74 (82″) est environ 6 500 fois plus grande (82,4 / 0,0127).
- Sans correction des degrés de liberté, le rms sous-estime la dispersion du bruit d'un facteur d'environ √(12/6) = 1,41.

**Questions du jury.**

- **Peut-on comparer ce rms (0,013″) au rms MPC (0,081″) pour dire que nos mesures sont 6 fois meilleures ?** Non : nos 12 mesures pour 6 inconnues donnent un rms mécaniquement plus petit que les 46 mesures du MPC pour 6 inconnues. La bonne comparaison est l'erreur contre Horizons : 0,032″ pour nous, et pour le MPC non mesurée dans le dépôt.
- **Le doc dit « aucun degré de liberté ». Est-ce vrai ?** Non, 6 degrés de liberté (12 mesures − 6 paramètres). Zéro degré correspond à 3 positions. La conclusion du doc (le rms ne prouve rien) reste valable, son arithmétique est fausse.
- **Le rms de 0,0127″ est-il suspect ?** Il est plus petit que la moitié des erreurs réelles des mêmes points (0,0485″ rms contre Horizons). Avec 6 degrés de liberté c'est possible par hasard ; je n'ai pas fait de test du χ². C'est la raison pour laquelle on juge sur Horizons et pas sur le rms.

### rms d'ajustement, positions MPC (tuile : 0,081″, 23 positions, 5 stations) — Cindygraber

*tuile* · identifiant `orbite-vue-tuile-rms-ajustement-mpc`

**En une phrase.** Le même calcul de collage de l'orbite, mais avec les 23 positions publiées par 5 observatoires : l'orbite ne les suit qu'à 0,081″ près, signe que ces positions sont moins précises que les nôtres.

**Ce qui est calculé.** Même fonction que pour nos pixels (ajuste_et_predit), appliquée à toutes les positions MPC de la fenêtre (du premier jour de nos poses jusqu'à 7 jours après, tolérance de 0,01 jour avant) ; on rend le rms de l'ajustement.

**Formule.**

`rms_MPC = √( moyenne des résidus² des 23 positions MPC sur les composantes RA·cosδ et δ )`

| Symbole | Sens |
|---|---|
| stations | codes observatoire du MPC : D29, F51, R17, T08, W68 |

**Pas à pas, avec nos valeurs.**

1. 1. Lecture des observations MPC de (7605) (format OBS80, API data.minorplanetcenter.net).
2. 2. Filtre : t0 − 0,01 ≤ date ≤ t0 + 7 j, soit 23 positions de 5 stations.
3. 3. Ajustement identique, rms 0,0807″ ; prédiction aux mêmes poses cibles, erreur médiane 123,0″ contre 26,6″ pour nous.
4. 4. Autres objets de l'expérience : rms MPC de 0,115″ (1989 KF) à 0,319″ (Vaasa), contre 0,007 à 0,040″ pour nos ajustements ; ces rms ne sont pas comparables telle quelle, à cause des degrés de liberté très différents.

**Algorithme : Orbite par méthode de Gauss, puis moindres carrés (corrections différentielles) avec propagation N-corps.** La méthode de Gauss déduit une première orbite de trois positions seulement (la première, la médiane, la dernière). Elle peut donner plusieurs solutions possibles, appelées racines. Chaque racine sert de départ à un ajustement par moindres carrés, qui corrige les 6 nombres de l'état (position et vitesse dans l'espace) jusqu'à coller à toutes les positions mesurées. On garde la racine dont l'écart résiduel (rms) est le plus petit. L'orbite est ensuite propagée dans le temps par intégration numérique, en comptant l'attraction des planètes et un terme relativiste.

*Pourquoi lui :* Le tournoi des orbites (15 objets, arcs d'une nuit) a montré qu'à 24 h Gauss + corrections différentielles est indiscernable des méthodes lourdes : erreur médiane tous horizons 94″ contre 68″ (grille), 110″ (MCMC), 73″ (LOV), aucune paire d'orbites significative, pour 1 s de calcul contre 124 s pour la grille (docs/tournoi.md §2 et §6). Limite mesurée : à 3 h Gauss ne trouve aucune racine pour 5 objets sur 15. Sur nos arcs ZTF de 7 jours, 4 objets sur 10 échouent (3 « infs or NaNs », 1 sans racine) : la cause exacte n'est pas prouvée, aucune trace n'a été gardée (pipeline/43:24 coupe le message à 150 caractères).

| Alternative | Résultat | Pourquoi écartée |
|---|---|---|
| Grille adaptative sur la région admissible (candidat 7) | erreur médiane 68″ [27 ; 237] à 24 h, 124 s de calcul, 0 % d'échec à 3 h (docs/tournoi.md §2) | même précision que Gauss à 24 h, 100 fois plus lente ; pensée pour des arcs très courts, pas pour 6 positions sur 7 jours. Elle est citée comme piste de départ plus robuste (docs/chaine-images.md, « Suite »), non testée sur les pixels. |
| MCMC (candidat 8) | 110″ [39 ; 376] à 24 h, 43 s, 0 % d'échec à 3 h | plus lent, centre indiscernable de Gauss à 24 h ; désigné « gagnant » par la règle écrite mais de façon fragile (docs/tournoi.md §4) |
| Grand cercle / extrapolation linéaire (candidats 2 et 1) | 1 075″ et 1 123″ à 24 h tous horizons, soit 11 à 16 fois plus d'erreur que Gauss + DC | pas d'orbite physique : ils ne peuvent pas prédire à 70 jours (ils ne battent les orbites qu'à 3 h) |

*Référence :* Gauss, C. F. (1809), Theoria motus corporum coelestium in sectionibus conicis solem ambientium ; Milani, A. et Gronchi, G. F. (2010), Theory of Orbit Determination, Cambridge University Press.

**Données.** source : MPC : API get-obs, format OBS80 ; results/orbite_pixels.json › base_mpc = {n: 23, stations: [D29, F51, R17, T08, W68], rms_arcsec: 0,0807} ; combien : 23 positions, 5 stations ; periode : même fenêtre que nos pixels (6 jours effectifs) ; nettoyage : aucun rejet sauf celui de l'ajustement (3 σ, minimum 1″) ; aucune position MPC de la station ZTF (I41) dans les 7 objets étudiés

**Preuve.**

- code : `pipeline/42_orbite_depuis_pixels.py:119-128 — base_mpc : téléchargement OBS80, fenêtre, ajuste_et_predit`
- code : `src/trajectoires/orbite.py:72 et :80 — lire_obscodes et lire_obs80 : lecture des codes observatoire et du format 80 colonnes`
- code : `index.html:1081 — tuile`
- test : `tests/test_gel.py::test_fichier_scelle[pipeline/42_orbite_depuis_pixels.py] (idem [pipeline/43_replication_orbite_pixels.py], [pipeline/46_reprise_orbite_pixels.py], [src/trajectoires/images.py], [src/trajectoires/initial.py]) — chaque script scellé garde l'empreinte écrite dans le registre`
- test : `tests/test_configs.py::test_config_valide_et_sourcee[orbite_pixels] et ::test_scripts_migres_lisent_leur_config[42_orbite_depuis_pixels] — la config est valide et le script la lit`
- test : `AUCUN test ne vérifie le calcul numérique des objets (orbite, Wilcoxon, bootstrap) : il est prouvé par le gel du code et par le rejeu des résultats, pas par un test unitaire`
- sceau : non scellé (exploratoire) : pipeline/42 et results/orbite_pixels.json datent du commit 86f4874 (17:40:11), avant le préenregistrement de la réplication (commit 667fbbd, 17:42:30)
- rejouer : `.venv/bin/python pipeline/42_orbite_depuis_pixels.py (depuis /Users/hugob/Dev/trajectoires ; réseau requis sauf cache data/external/ztf ; écrit results/orbite_pixels.json ; pas de cible make)`
- résultat : `results/orbite_pixels.json › base_mpc`

**Hypothèses.**

- Les positions MPC sont prises telles quelles, sans pondération par incertitude (ADES non utilisé, test T7 non fait) : simplification qui défavorise le MPC si certaines stations sont bien meilleures que d'autres.

**Limites.**

- Aucun poids par station : le MPC est ajusté comme si ses 5 stations avaient la même précision.
- Les stations dépendent de la fenêtre : « la qualité MPC dépend des stations présentes dans la fenêtre » (limites connues du préenregistrement).
- Le rms ne s'interprète que si on connaît les degrés de liberté : ici 46 mesures − 6 = 40.

**Questions du jury.**

- **Le MPC est-il désavantagé par l'absence de pondération ?** Probablement un peu. L'ADES (format avec incertitudes) n'a pas été utilisé : l'hypothèse T7 « pondération par incertitude ADES » est marquée « données à télécharger » dans docs/cadrage.md. Un ajustement pondéré pourrait réduire l'erreur du MPC. Non testé.
- **Pourquoi l'ajustement MPC prédit-il 4,6 fois moins bien alors qu'il a 4 fois plus de points ?** Les positions MPC sont plus bruitées (0,08 à 0,32″ de rms) et surtout un arc court est limité par le bruit : l'erreur de prédiction est proportionnelle au bruit des mesures (docs/chaine-images.md). Le rapport des erreurs (≈ 4,6) est constant sur les 20 poses (3,7 à 4,7), ce qui va dans ce sens ; il n'est pas prouvé que ce soit la seule cause.
- **Les positions MPC viennent-elles de la même caméra ZTF ?** Non : aucune des stations MPC des 7 objets n'est I41 (Palomar, ZTF). Les deux sources sont donc indépendantes dans la fenêtre pour ces objets.

### Erreur de prédiction, depuis le début des mesures

*pour aller plus loin* · identifiant `orbite-graphique-erreur-depuis-debut`

**En une phrase.** Une courbe qui montre comment l'erreur de prédiction de Cindygraber grandit au fil des jours après la première pose, avec nos pixels (bleu) et avec le MPC (orange) : les deux montent vite, la bleue reste environ 4 à 5 fois plus basse.

**Ce qui est calculé.** Chaque point est une pose postérieure à la fenêtre d'ajustement : en abscisse, les jours depuis la première pose retrouvée ; en ordonnée, la distance entre la position prédite et la position Horizons, sur une échelle logarithmique (chaque graduation multiplie par un facteur constant). La zone grise est la fenêtre de 7 jours qui a servi à ajuster. En survolant, on lit les deux erreurs d'une pose et leur rapport.

**Formule.**

`point(k) = ( j_k = t_k − t0 ,  log10 E(t_k) ) avec E(t_k) = d( orbite ajustée sur la fenêtre propagée à t_k , position Horizons à t_k )`

| Symbole | Sens |
|---|---|
| t0 | date de la première pose retrouvée (jd 2461005,96) |
| E(t_k) | erreur de prédiction à la pose k, en ″ |
| échelle log | un pas vertical = un facteur multiplicatif ; une droite est une loi de puissance |

**Pas à pas, avec nos valeurs.**

1. 1. 20 poses prédites, de J+8,93 à J+73,81 (les deux dernières, à J+73,81, sont séparées de moins d'un quart d'heure : même jour au centième près).
2. 2. Nos pixels : 0,204″ (J+8,9) ; 1,12″ (J+16) ; 3,66″ (J+25) ; 25,0″ (J+48,9) ; 45,8″ (J+59,9) ; 82,4″ (J+73,8).
3. 3. MPC : 0,755″ ; 4,57″ ; 15,96″ ; 115,5″ ; 213,0″ ; 384,6″ aux mêmes dates.
4. 4. Rapports MPC / nous : 3,70 (J+8,9) à 4,67 (J+73,8) ; médiane 4,62 ; l'erreur du MPC est plus grande sur les 20 poses sur 20.
5. 5. Pente en échelle logarithmique (régression log-log, ma lecture, non écrite dans le dépôt) : l'erreur croît comme l'horizon à la puissance 2,83 pour nos pixels et 2,93 pour le MPC, de J+8,9 à J+73,8. Le doc cite M20 (exposant médian 1,54) : même famille, pas le même exposant.
6. 6. Les courbes ont un trou d'observation entre J+25 et J+49 (pas de pose ZTF), d'où un saut de 3,7″ à 25″.

**Algorithme : Orbite par méthode de Gauss, puis moindres carrés (corrections différentielles) avec propagation N-corps.** La méthode de Gauss déduit une première orbite de trois positions seulement (la première, la médiane, la dernière). Elle peut donner plusieurs solutions possibles, appelées racines. Chaque racine sert de départ à un ajustement par moindres carrés, qui corrige les 6 nombres de l'état (position et vitesse dans l'espace) jusqu'à coller à toutes les positions mesurées. On garde la racine dont l'écart résiduel (rms) est le plus petit. L'orbite est ensuite propagée dans le temps par intégration numérique, en comptant l'attraction des planètes et un terme relativiste.

*Pourquoi lui :* Le tournoi des orbites (15 objets, arcs d'une nuit) a montré qu'à 24 h Gauss + corrections différentielles est indiscernable des méthodes lourdes : erreur médiane tous horizons 94″ contre 68″ (grille), 110″ (MCMC), 73″ (LOV), aucune paire d'orbites significative, pour 1 s de calcul contre 124 s pour la grille (docs/tournoi.md §2 et §6). Limite mesurée : à 3 h Gauss ne trouve aucune racine pour 5 objets sur 15. Sur nos arcs ZTF de 7 jours, 4 objets sur 10 échouent (3 « infs or NaNs », 1 sans racine) : la cause exacte n'est pas prouvée, aucune trace n'a été gardée (pipeline/43:24 coupe le message à 150 caractères).

| Alternative | Résultat | Pourquoi écartée |
|---|---|---|
| Grille adaptative sur la région admissible (candidat 7) | erreur médiane 68″ [27 ; 237] à 24 h, 124 s de calcul, 0 % d'échec à 3 h (docs/tournoi.md §2) | même précision que Gauss à 24 h, 100 fois plus lente ; pensée pour des arcs très courts, pas pour 6 positions sur 7 jours. Elle est citée comme piste de départ plus robuste (docs/chaine-images.md, « Suite »), non testée sur les pixels. |
| MCMC (candidat 8) | 110″ [39 ; 376] à 24 h, 43 s, 0 % d'échec à 3 h | plus lent, centre indiscernable de Gauss à 24 h ; désigné « gagnant » par la règle écrite mais de façon fragile (docs/tournoi.md §4) |
| Grand cercle / extrapolation linéaire (candidats 2 et 1) | 1 075″ et 1 123″ à 24 h tous horizons, soit 11 à 16 fois plus d'erreur que Gauss + DC | pas d'orbite physique : ils ne peuvent pas prédire à 70 jours (ils ne battent les orbites qu'à 3 h) |

*Référence :* Gauss, C. F. (1809), Theoria motus corporum coelestium in sectionibus conicis solem ambientium ; Milani, A. et Gronchi, G. F. (2010), Theory of Orbit Determination, Cambridge University Press.

**Données.** source : results/orbite_pixels.json › prediction[].{jours, err_horizons, err_nos_mesures} et base_mpc.err_horizons ; combien : 20 poses prédites ; 6 poses dans la fenêtre grisée ; periode : J+0 = 26/11/2025 11 h UTC environ, jusqu'à J+73,8 ; nettoyage : lignes sans erreur strictement positive écartées (index.html:370)

**Preuve.**

- code : `index.html:1040-1053 — drawOrb : points, échelle logarithmique, fenêtre grisée ; :1034-1039 fenetreOrb ; :1066-1069 infoOrb`
- code : `index.html:367-373 — orbiteStats : associe les erreurs nous et MPC dans le même ordre de poses`
- code : `pipeline/42_orbite_depuis_pixels.py:112-117 — erreur de chaque pose après la fenêtre, contre Horizons et contre nos mesures`
- code : `pipeline/42_orbite_depuis_pixels.py:126-128 — base MPC aux mêmes poses`
- test : `tests/test_gel.py::test_fichier_scelle[pipeline/42_orbite_depuis_pixels.py] (idem [pipeline/43_replication_orbite_pixels.py], [pipeline/46_reprise_orbite_pixels.py], [src/trajectoires/images.py], [src/trajectoires/initial.py]) — chaque script scellé garde l'empreinte écrite dans le registre`
- test : `tests/test_configs.py::test_config_valide_et_sourcee[orbite_pixels] et ::test_scripts_migres_lisent_leur_config[42_orbite_depuis_pixels] — la config est valide et le script la lit`
- test : `AUCUN test ne vérifie le calcul numérique des objets (orbite, Wilcoxon, bootstrap) : il est prouvé par le gel du code et par le rejeu des résultats, pas par un test unitaire`
- sceau : non scellé (exploratoire) : pipeline/42 et results/orbite_pixels.json datent du commit 86f4874 (17:40:11), avant le préenregistrement de la réplication (commit 667fbbd, 17:42:30)
- rejouer : `.venv/bin/python pipeline/42_orbite_depuis_pixels.py (depuis /Users/hugob/Dev/trajectoires ; réseau requis sauf cache data/external/ztf ; écrit results/orbite_pixels.json ; pas de cible make)`
- résultat : `results/orbite_pixels.json › prediction, base_mpc.err_horizons`

**Hypothèses.**

- Les deux orbites sont propagées par le même intégrateur ; seule la provenance des 6 ou 23 positions change.
- Les erreurs des poses voisines (J+48,90 et J+48,96) ne sont pas indépendantes : elles sont deux points d'une même orbite.

**Limites.**

- Un seul objet, une seule fenêtre.
- L'échelle logarithmique rend les deux courbes presque parallèles et masque l'écart absolu (302″ à J+73,8).
- Les points sont groupés en 5 paquets de dates (cadence ZTF) : les trous (J+25 à J+49) ne sont pas interpolés.

**Questions du jury.**

- **La courbe bleue est toujours sous l'orange : est-ce suspect ?** Les deux orbites partent des mêmes dates et sont propagées de la même façon, donc leurs erreurs sont fortement corrélées (même poses cibles, même dynamique) ; la bleue reste sous l'orange parce que ses 6 positions sont environ 3 fois plus justes que celles du MPC (0,032″ contre 0,08-0,3″ de rms). Un rapport constant (3,7 à 4,7) est ce qu'on attend si l'erreur de prédiction est proportionnelle au bruit.
- **Que valent ces erreurs par rapport à la loi de précision v2 ?** La loi v2 (erreur ≈ √(0,42² + (2,1 · H^1,60 / L^1,58)²)) annonce environ 120″ pour L = 6 jours et H = 74 jours (docs/chaine-images.md) : les positions du MPC (123″ médian) tombent dessus, les nôtres sont environ 4,6 fois meilleures. Le calcul de 120″ n'est pas refait ici : non vérifié.
- **Pourquoi la prédiction contre « nos mesures » est-elle si proche de celle contre Horizons ?** Parce que nos mesures sont proches de la vérité (0,032″ au milieu) : à J+74, 82,37″ contre Horizons et 82,39″ contre nos mesures. Ce n'est pas une preuve d'indépendance : nos propres mesures ultérieures se comparent à des positions Horizons qui les guidaient (recherche à 4″).
- **Quelle est l'incertitude sur ces courbes ?** Aucune barre d'erreur : un seul objet, une seule orbite ajustée par source. L'incertitude de l'ajustement n'est pas propagée dans ce chapitre.

### Tableau des 20 prédictions (Jours · Nos pixels · MPC · Rapport · Contre nos mesures)

*tableau* · identifiant `orbite-tableau-vingt-predictions`

**En une phrase.** Les 20 points de la courbe écrits en chiffres : pour chaque pose, l'erreur avec nos pixels, avec le MPC, leur rapport, et l'erreur de notre orbite contre nos propres mesures.

**Ce qui est calculé.** Colonne « Jours » : date de la pose moins date de la première pose. « Nos pixels » et « MPC » : erreur de prédiction contre Horizons. « Rapport » : MPC divisé par nous (× 3,7 = le MPC se trompe 3,7 fois plus). « Contre nos mesures » : erreur de la même orbite comparée à NOS positions mesurées plus tard au lieu de Horizons.

**Formule.**

`rapport = E_MPC / E_nous ; contre nos mesures = d( position prédite , position que nous mesurons à t_k )`

| Symbole | Sens |
|---|---|
| E_MPC, E_nous | erreurs de prédiction contre Horizons, en ″ |

**Pas à pas, avec nos valeurs.**

1. 1. Première ligne : J+8,9 ; nous 0,204″ ; MPC 0,755″ ; rapport 0,7554 / 0,2044 = ×3,7 ; contre nos mesures 0,251″.
2. 2. Dernière : J+73,8 ; 82,4″ ; 385″ ; 384,6154 / 82,3705 = ×4,7 ; contre nos mesures 82,4″.
3. 3. Rapport médian : ×4,62 (page : ×4,6) ; 20 lignes sur 20 au-dessus de 1.
4. 4. Médiane des erreurs : nous 26,64″ ; MPC 123,01″ (ce sont les valeurs du graphique principal du chapitre).

**Algorithme : Orbite par méthode de Gauss, puis moindres carrés (corrections différentielles) avec propagation N-corps.** La méthode de Gauss déduit une première orbite de trois positions seulement (la première, la médiane, la dernière). Elle peut donner plusieurs solutions possibles, appelées racines. Chaque racine sert de départ à un ajustement par moindres carrés, qui corrige les 6 nombres de l'état (position et vitesse dans l'espace) jusqu'à coller à toutes les positions mesurées. On garde la racine dont l'écart résiduel (rms) est le plus petit. L'orbite est ensuite propagée dans le temps par intégration numérique, en comptant l'attraction des planètes et un terme relativiste.

*Pourquoi lui :* Le tournoi des orbites (15 objets, arcs d'une nuit) a montré qu'à 24 h Gauss + corrections différentielles est indiscernable des méthodes lourdes : erreur médiane tous horizons 94″ contre 68″ (grille), 110″ (MCMC), 73″ (LOV), aucune paire d'orbites significative, pour 1 s de calcul contre 124 s pour la grille (docs/tournoi.md §2 et §6). Limite mesurée : à 3 h Gauss ne trouve aucune racine pour 5 objets sur 15. Sur nos arcs ZTF de 7 jours, 4 objets sur 10 échouent (3 « infs or NaNs », 1 sans racine) : la cause exacte n'est pas prouvée, aucune trace n'a été gardée (pipeline/43:24 coupe le message à 150 caractères).

| Alternative | Résultat | Pourquoi écartée |
|---|---|---|
| Grille adaptative sur la région admissible (candidat 7) | erreur médiane 68″ [27 ; 237] à 24 h, 124 s de calcul, 0 % d'échec à 3 h (docs/tournoi.md §2) | même précision que Gauss à 24 h, 100 fois plus lente ; pensée pour des arcs très courts, pas pour 6 positions sur 7 jours. Elle est citée comme piste de départ plus robuste (docs/chaine-images.md, « Suite »), non testée sur les pixels. |
| MCMC (candidat 8) | 110″ [39 ; 376] à 24 h, 43 s, 0 % d'échec à 3 h | plus lent, centre indiscernable de Gauss à 24 h ; désigné « gagnant » par la règle écrite mais de façon fragile (docs/tournoi.md §4) |
| Grand cercle / extrapolation linéaire (candidats 2 et 1) | 1 075″ et 1 123″ à 24 h tous horizons, soit 11 à 16 fois plus d'erreur que Gauss + DC | pas d'orbite physique : ils ne peuvent pas prédire à 70 jours (ils ne battent les orbites qu'à 3 h) |

*Référence :* Gauss, C. F. (1809), Theoria motus corporum coelestium in sectionibus conicis solem ambientium ; Milani, A. et Gronchi, G. F. (2010), Theory of Orbit Determination, Cambridge University Press.

**Données.** source : results/orbite_pixels.json › prediction[] et base_mpc.err_horizons ; combien : 20 lignes ; periode : J+8,9 à J+73,8 ; nettoyage : voir cOrb

**Preuve.**

- code : `index.html:1084 — construction du tableau, colonne Rapport = r.mpc / r.nous`
- code : `index.html:367-373 — orbiteStats`
- test : `tests/test_gel.py::test_fichier_scelle[pipeline/42_orbite_depuis_pixels.py] (idem [pipeline/43_replication_orbite_pixels.py], [pipeline/46_reprise_orbite_pixels.py], [src/trajectoires/images.py], [src/trajectoires/initial.py]) — chaque script scellé garde l'empreinte écrite dans le registre`
- test : `tests/test_configs.py::test_config_valide_et_sourcee[orbite_pixels] et ::test_scripts_migres_lisent_leur_config[42_orbite_depuis_pixels] — la config est valide et le script la lit`
- test : `AUCUN test ne vérifie le calcul numérique des objets (orbite, Wilcoxon, bootstrap) : il est prouvé par le gel du code et par le rejeu des résultats, pas par un test unitaire`
- sceau : non scellé (exploratoire) : pipeline/42 et results/orbite_pixels.json datent du commit 86f4874 (17:40:11), avant le préenregistrement de la réplication (commit 667fbbd, 17:42:30)
- rejouer : `.venv/bin/python pipeline/42_orbite_depuis_pixels.py (depuis /Users/hugob/Dev/trajectoires ; réseau requis sauf cache data/external/ztf ; écrit results/orbite_pixels.json ; pas de cible make)`
- résultat : `results/orbite_pixels.json`

**Hypothèses.**

- La ligne i du MPC correspond à la ligne i de nos pixels : même pose, garanti par le fait qu'elles sont construites à partir de la même liste verite_apres (pipeline/42:112-126).

**Limites.**

- Deux lignes presque identiques à J+73,81 : deux poses à moins d'un quart d'heure d'écart (même jour au centième près), donc non indépendantes.
- Colonne « Contre nos mesures » : compare à nos propres positions, pas à une vérité indépendante : elle ne sert qu'à voir qu'elles concordent.

**Questions du jury.**

- **Que veut dire « contre nos mesures » ?** C'est l'écart entre la position prédite par l'orbite et la position que nous mesurons nous-mêmes à cette pose. Elle donne 0,25″ à J+8,9 contre 0,20″ pour Horizons ; l'écart médian entre les deux colonnes est de 0,018″, de l'ordre du bruit de nos mesures (0,032″). Elle vérifie qu'on n'a pas besoin d'Horizons pour se juger, pas qu'on soit exact.
- **Le rapport est stable : n'est-ce pas trop beau ?** Il oscille entre 3,7 et 4,7 sur 20 poses. Si l'erreur de prédiction est dominée par une dérive linéaire de l'orbite fixée par les 6 ou 23 positions, les erreurs des deux orbites sont deux multiples d'une même courbe (même dynamique) : un rapport stable est attendu. Ce n'est pas une répétition de l'expérience mais une seule expérience lue 20 fois.
- **Pourquoi le rapport est-il plus faible au début (3,7) qu'à la fin (4,7) ?** Je n'ai pas d'explication vérifiée. Pistes : le biais de position de l'ajustement MPC croît plus vite avec le temps, ou la forme de l'erreur change quand la période orbitale commence à compter. Non prouvé.

### Les poses mesurées et leur erreur

*pour aller plus loin* · identifiant `orbite-graphique-frise-poses`

**En une phrase.** Une frise de toutes les poses de Cindygraber : un trait bleu par pose retrouvée, dont la hauteur est l'erreur de notre mesure, et une croix rouge là où l'astéroïde n'a pas été retrouvé.

**Ce qui est calculé.** Pour chaque pose, en abscisse le jour depuis la première pose, en ordonnée l'erreur de mesure contre Horizons (échelle linéaire, de 0 à 1,2 fois la plus grande). La même zone grise que le graphique du dessus marque la fenêtre d'ajustement. Les poses manquantes sont marquées d'une croix rouge sur l'axe.

**Formule.**

`hauteur(pose) = err_horizons si trouvée ; croix si non trouvée`

| Symbole | Sens |
|---|---|
| err_horizons | distance entre notre position mesurée et celle d'Horizons, en ″ |

**Pas à pas, avec nos valeurs.**

1. 1. 28 poses retenues : 26 traits bleus (erreurs de 0,0107″ à 0,0955″), 2 croix rouges (J+25,0 et J+71,9).
2. 2. Les 6 poses de la fenêtre grisée ont des erreurs de 0,012 à 0,080″ (médiane 0,033″) ; l'ensemble, médiane 0,032″.
3. 3. Aucune tendance visible d'une erreur de mesure qui croîtrait avec le temps : non quantifiée.

**Algorithme : Mesure de position : découpe de 15′, filtre adapté, calibration Gaia, appariement à 4″ de la position Horizons.** On télécharge un carré de 15′ de la pose autour de l'astre attendu. On retire le fond, on lisse avec la forme d'une étoile (filtre adapté) pour repérer les sources. On calibre pixels → ciel avec les étoiles Gaia de la même image (polynôme de degré 1 ou 2 choisi par validation croisée à 5 plis, au moins 15 étoiles). On garde la source la plus proche de la position Horizons, si elle est à moins de 4″.

*Pourquoi lui :* C'est la chaîne de T12, jugée sur des quadrants jamais vus : 0,087″ contre 0,176″ pour le catalogue ZTF, nos positions meilleures dans 81,7 % des 93 paires. Ici elle mesure 0,032″ sur Cindygraber (brillant, connu, recherche guidée).

| Alternative | Résultat | Pourquoi écartée |
|---|---|---|
| WCS livré par ZTF | médiane 0,176″ en T12 (registry/verdict_test_images_2026-12-09.json), 2 fois moins juste | moins juste que notre régression sur Gaia (chapitre 6) |

*Référence :* Bertin, E. et Arnouts, S. (1996), « SExtractor : Software for source extraction », Astronomy & Astrophysics Supplement 117, 393 (SEP en dérive) ; Gaia Collaboration (2023), « Gaia Data Release 3 : Summary of the content and survey properties », Astronomy & Astrophysics 674, A1.

**Données.** source : results/orbite_pixels.json › mesures[] ; combien : 28 poses ; periode : 26/11/2025 – 08/02/2026 ; nettoyage : poses ambiguës : aucune

**Preuve.**

- code : `index.html:1054-1065 — drawFrise10 : traits et croix`
- code : `pipeline/42_orbite_depuis_pixels.py:55-67 — mesure()`
- test : `tests/test_gel.py::test_fichier_scelle[pipeline/42_orbite_depuis_pixels.py] (idem [pipeline/43_replication_orbite_pixels.py], [pipeline/46_reprise_orbite_pixels.py], [src/trajectoires/images.py], [src/trajectoires/initial.py]) — chaque script scellé garde l'empreinte écrite dans le registre`
- test : `tests/test_configs.py::test_config_valide_et_sourcee[orbite_pixels] et ::test_scripts_migres_lisent_leur_config[42_orbite_depuis_pixels] — la config est valide et le script la lit`
- test : `AUCUN test ne vérifie le calcul numérique des objets (orbite, Wilcoxon, bootstrap) : il est prouvé par le gel du code et par le rejeu des résultats, pas par un test unitaire`
- sceau : non scellé (exploratoire) : pipeline/42 et results/orbite_pixels.json datent du commit 86f4874 (17:40:11), avant le préenregistrement de la réplication (commit 667fbbd, 17:42:30)
- rejouer : `.venv/bin/python pipeline/42_orbite_depuis_pixels.py (depuis /Users/hugob/Dev/trajectoires ; réseau requis sauf cache data/external/ztf ; écrit results/orbite_pixels.json ; pas de cible make)`
- résultat : `results/orbite_pixels.json › mesures`

**Hypothèses.**

- Horizons sert de vérité pour juger chaque mesure.

**Limites.**

- Ne distingue pas les deux filtres (g et r) ; l'erreur peut dépendre du filtre (14 poses en zr, 12 en zg) : non analysée.
- La frise ne dit pas la cause des 2 croix.

**Questions du jury.**

- **Les erreurs de la fenêtre (0,012 à 0,080″) sont-elles plus grandes que celles des autres poses ?** Médiane 0,033″ dans la fenêtre contre 0,032″ pour l'ensemble : pas de différence nette. Le maximum global (0,0955″) est hors fenêtre.
- **Ces erreurs sont-elles des erreurs aléatoires ou systématiques ?** Non séparé dans ce chapitre : aucun test de biais moyen par rapport à Horizons n'est calculé pour Cindygraber. Un biais constant serait absorbé par l'orbite ; seul le caractère aléatoire a un effet visible sur la prédiction.
- **Pourquoi une échelle linéaire ici et logarithmique au-dessus ?** Les erreurs de mesure restent dans un rapport de 1 à 9 ; la linéaire montre leur dispersion. La logarithmique du dessus couvre quatre ordres de grandeur.

### Constat et « À retenir » du premier objet suivi de bout en bout (« à J+73,8, notre orbite se trompe de 82,4″, la même chaîne nourrie du MPC de 385″, soit 4,7 fois moins » ; « mieux sur 20 prédictions sur 20, facteur médian 4,6 »)

*pour aller plus loin* · identifiant `orbite-vue-constat-retenir`

**En une phrase.** La phrase de résumé de l'objet exploratoire : sur Cindygraber, nos pixels gagnent 20 fois sur 20 et d'un facteur médian de 4,6 ; mais elle rappelle que c'est un objet favorable.

**Ce qui est calculé.** Le texte est calculé à partir du fichier : dernière ligne (J+73,81 : 82,37″ contre 384,6″, rapport 4,67), première ligne (J+8,93 : 0,204″ contre 0,755″), nombre de poses où le rapport MPC/nous dépasse 1 (20 sur 20) et médiane des rapports (4,6). La phrase de fin compare au résultat des objets suivis jusqu'au bout (2 sur 3).

**Formule.**

`gagnées = |{ k : E_MPC(k) > E_nous(k) }| = 20 ; facteur médian = médiane_k( E_MPC(k) / E_nous(k) ) = 4,62`

| Symbole | Sens |
|---|---|
| k | indice des 20 poses prédites |

**Pas à pas, avec nos valeurs.**

1. 1. 20 rapports, de 3,696 (J+8,93) à 4,669 (J+73,81).
2. 2. Médiane : moyenne des 10e et 11e valeurs = 4,6176.
3. 3. Les 20 sont supérieurs à 1 → « mieux sur 20 prédictions sur 20 ».
4. 4. Dernier point : 82,3705 / 384,6154 → le MPC se trompe 4,67 fois plus (affiché 4,7).
5. 5. Dernière phrase : sur les 3 objets suivis (Cindygraber compris), nos pixels gagnent 2 fois sur 3.

**Algorithme : Orbite par méthode de Gauss, puis moindres carrés (corrections différentielles) avec propagation N-corps.** La méthode de Gauss déduit une première orbite de trois positions seulement (la première, la médiane, la dernière). Elle peut donner plusieurs solutions possibles, appelées racines. Chaque racine sert de départ à un ajustement par moindres carrés, qui corrige les 6 nombres de l'état (position et vitesse dans l'espace) jusqu'à coller à toutes les positions mesurées. On garde la racine dont l'écart résiduel (rms) est le plus petit. L'orbite est ensuite propagée dans le temps par intégration numérique, en comptant l'attraction des planètes et un terme relativiste.

*Pourquoi lui :* Le tournoi des orbites (15 objets, arcs d'une nuit) a montré qu'à 24 h Gauss + corrections différentielles est indiscernable des méthodes lourdes : erreur médiane tous horizons 94″ contre 68″ (grille), 110″ (MCMC), 73″ (LOV), aucune paire d'orbites significative, pour 1 s de calcul contre 124 s pour la grille (docs/tournoi.md §2 et §6). Limite mesurée : à 3 h Gauss ne trouve aucune racine pour 5 objets sur 15. Sur nos arcs ZTF de 7 jours, 4 objets sur 10 échouent (3 « infs or NaNs », 1 sans racine) : la cause exacte n'est pas prouvée, aucune trace n'a été gardée (pipeline/43:24 coupe le message à 150 caractères).

| Alternative | Résultat | Pourquoi écartée |
|---|---|---|
| Grille adaptative sur la région admissible (candidat 7) | erreur médiane 68″ [27 ; 237] à 24 h, 124 s de calcul, 0 % d'échec à 3 h (docs/tournoi.md §2) | même précision que Gauss à 24 h, 100 fois plus lente ; pensée pour des arcs très courts, pas pour 6 positions sur 7 jours. Elle est citée comme piste de départ plus robuste (docs/chaine-images.md, « Suite »), non testée sur les pixels. |
| MCMC (candidat 8) | 110″ [39 ; 376] à 24 h, 43 s, 0 % d'échec à 3 h | plus lent, centre indiscernable de Gauss à 24 h ; désigné « gagnant » par la règle écrite mais de façon fragile (docs/tournoi.md §4) |
| Grand cercle / extrapolation linéaire (candidats 2 et 1) | 1 075″ et 1 123″ à 24 h tous horizons, soit 11 à 16 fois plus d'erreur que Gauss + DC | pas d'orbite physique : ils ne peuvent pas prédire à 70 jours (ils ne battent les orbites qu'à 3 h) |

*Référence :* Gauss, C. F. (1809), Theoria motus corporum coelestium in sectionibus conicis solem ambientium ; Milani, A. et Gronchi, G. F. (2010), Theory of Orbit Determination, Cambridge University Press.

**Données.** source : results/orbite_pixels.json ; combien : 20 prédictions, 1 objet ; periode : 26/11/2025 – 08/02/2026 ; nettoyage : voir cOrb

**Preuve.**

- code : `index.html:1074 et 1086 — construction du constat et du « À retenir » à partir de orbiteStats()`
- code : `index.html:367-373 — orbiteStats : rat, mediane, gagne`
- test : `tests/test_gel.py::test_fichier_scelle[pipeline/42_orbite_depuis_pixels.py] (idem [pipeline/43_replication_orbite_pixels.py], [pipeline/46_reprise_orbite_pixels.py], [src/trajectoires/images.py], [src/trajectoires/initial.py]) — chaque script scellé garde l'empreinte écrite dans le registre`
- test : `tests/test_configs.py::test_config_valide_et_sourcee[orbite_pixels] et ::test_scripts_migres_lisent_leur_config[42_orbite_depuis_pixels] — la config est valide et le script la lit`
- test : `AUCUN test ne vérifie le calcul numérique des objets (orbite, Wilcoxon, bootstrap) : il est prouvé par le gel du code et par le rejeu des résultats, pas par un test unitaire`
- sceau : non scellé (exploratoire) : pipeline/42 et results/orbite_pixels.json datent du commit 86f4874 (17:40:11), avant le préenregistrement de la réplication (commit 667fbbd, 17:42:30)
- rejouer : `.venv/bin/python pipeline/42_orbite_depuis_pixels.py (depuis /Users/hugob/Dev/trajectoires ; réseau requis sauf cache data/external/ztf ; écrit results/orbite_pixels.json ; pas de cible make)`
- résultat : `results/orbite_pixels.json`

**Hypothèses.**

- Les 20 prédictions comptent comme 20 comparaisons : elles ne sont pas indépendantes (même orbite).

**Limites.**

- « 20 sur 20 » ressemble à un grand échantillon mais c'est une seule comparaison d'orbites : l'effectif réel est de 1.
- La phrase finale corrige elle-même la lecture : « ce résultat porte sur un objet favorable ».

**Questions du jury.**

- **20 sur 20 est-il significatif ?** Non : les 20 poses viennent de deux orbites uniques ; leurs erreurs sont corrélées. Un test de signe sur 20 donnerait p ≈ 10⁻⁶ pour une indépendance qui n'existe pas. La page ne calcule pas de p ici.
- **Pourquoi « facteur médian 4,6 » alors que le dernier point est 4,7 ?** Le premier est la médiane des 20 rapports (4,62), le second le rapport du dernier point (4,67). Les deux sont des résumés d'une même courbe presque stable.
- **Cet encart peut-il être lu comme un résultat de l'expérience préenregistrée ?** Non : il porte sur l'essai exploratoire, étiqueté « exploratoire » et rappelé par la phrase finale. La statistique officielle (H1) ne le compte pas.
