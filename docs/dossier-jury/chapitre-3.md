# Chapitre 3 : Une seule nuit : la direction, pas la distance

17 fiches. Écrites et vérifiées contre le code par un agent en lecture seule, fusionnées par l’orchestratrice. Les corrections faites après coup sont dans [ecarts.md](ecarts.md), qui fait foi.

### La réponse du chapitre 3 : « …la direction est connue, mais la distance reste incertaine d'un facteur 13,2, entre 0,027 et 0,36 UA »

*texte « La réponse » (haut du chapitre 3)* · identifiant `ch3-reponse-une-nuit`

**En une phrase.** Avec 3 heures de mesures sur 2025 UV, on sait dans quelle direction regarder mais pas à quelle distance se trouve l'astéroïde : les possibilités vont de 0,027 UA à 0,36 UA, soit un facteur 13,2 ; avec 24 heures la distance est presque fixée (facteur 1,02).

**Ce qui est calculé.** La page prend les 600 tirages de la fibre pour l'objet et la fenêtre choisis (3 h ou 24 h), trie leurs distances ρ et lit le 5e et le 95e centile. Le facteur est ρ₉₅ / ρ₅. Si ce facteur est inférieur à 1,5, la phrase dit que la distance est « presque connue ».

**Formule.**

`facteur = ρ₉₅ / ρ₅ ;  si facteur < 1,5 : « presque connue » ;  fourchette = [ρ₅ ; ρ₉₅]`

| Symbole | Sens |
|---|---|
| ρ₅, ρ₉₅ | 5e et 95e centiles des distances ρ (UA) des 600 tirages ; 9 tirages sur 10 sont dans la fourchette |
| UA | unité astronomique, distance Terre-Soleil = 149 597 870,7 km |

**Pas à pas, avec nos valeurs.**

1. 1. 2025 UV, 3 h : ρ₅ = 0,027387 UA, ρ₉₅ = 0,360477 UA ; facteur = 13,162 → « 13,2 ». fmax(·, 3) affiche « 0,027 » et « 0,36 » (le zéro final est supprimé).
2. 2. En kilomètres : 4,1 à 53,9 millions de km, soit 11 à 140 fois la distance Terre-Lune (384 400 km).
3. 3. 2025 UV, 24 h : ρ₅ = 0,22059, ρ₉₅ = 0,22567 → facteur 1,023 < 1,5 → phrase « la distance est déjà presque connue (incertitude d'un facteur 1,02) ».
4. 4. Les cinq objets, facteur à 3 h / à 24 h : 2025 UV 13,2 / 1,02 ; 2025 UQ4 18,4 / 1,04 ; 2025 SE4 2,1 / 1,13 ; 2025 RS5 180,9 / 144,3 ; 2025 SW 112,7 / 1,01.
5. 5. 2025 RS5 : les deux fenêtres contiennent les MÊMES 3 mesures (arc 0,15 h = 9 minutes) ; la « fenêtre 24 h » est donc la même que celle de 3 h (même ESS 681,7, même meilleur point) et affiche 144 au lieu de 181 seulement à cause du tirage aléatoire.
6. 6. Piège de lecture : un facteur de 1,02 ne veut pas dire « vrai » : à 24 h, la vérité de 2025 UV tombe HORS de la région à 95 % (rang 0,978 et 0,994). Une fibre très étroite et fausse est pire qu'une fibre large.

**Algorithme : Grille adaptative en (log ρ, ρ̇) avec poids de Laplace, puis tirages pondérés (corps_neuf.grille_adaptative).** Une nuit mesure la direction et le mouvement apparent de l'astéroïde, pas sa distance. On essaie donc beaucoup de distances et de vitesses radiales sur une grille ; pour chacune on trouve les 4 autres nombres qui collent le mieux aux mesures ; on garde un poids d'autant plus fort que l'accord est bon. On zoome sur la zone qui compte puis on tire des orbites au hasard selon ces poids.

*Pourquoi lui :* Pour une nuit de 3 h, la méthode de Gauss ne trouve aucune racine pour 5 objets sur 15 et les méthodes à covariance linéaire échouent ou donnent des régions inutilisables ; seuls la grille et le MCMC ont 0 % d'échec (docs/tournoi.md §2). Voir la fiche « Pourquoi une grille plutôt qu'un MCMC ? ».

| Alternative | Résultat | Pourquoi écartée |
|---|---|---|
| Gauss + corrections différentielles + ellipse | échoue pour 34 % des cas à 3 h ; à 24 h région 90″, couverture 96 % | échoue à 3 h ; reste meilleure à 24 h (docs/tournoi.md) |
| MCMC (mcmc3) | 0 % d'échec, couverture 96 % (3 h) et 92 % (24 h) ; 3 fois plus rapide | non significativement différent de la grille ; désigné gagnant par la règle écrite (docs/tournoi.md §4) |

*Référence :* Région admissible et attributable : Milani, A., Gronchi, G. F., de' Michieli Vitturi, M. et Knežević, Z., « Orbit determination with very short arcs. I Admissible regions », Celestial Mechanics and Dynamical Astronomy 90, 57-85 (2004).

**Données.** source : results/labo.json, écrit par pipeline/34_labo_donnees.py (le fichier lu par la page, artifacts-pages/laboratoire/labo.json, est identique : comparaison des deux JSON faite, égalité exacte). Mesures brutes : data/raw/obs_2025_UV.json, _UQ4, _SE4, _RS5, _SW (réponses du MPC, champ OBS80). ; combien : 600 tirages par objet et par fenêtre (10 jeux : 5 objets × 2 fenêtres) ; periode : Mesures de septembre à décembre 2025 : 2025 UV du 16/10/2025 au 24/12/2025 ; 2025 UQ4 du 20/10/2025 au 25/12/2025 ; 2025 SE4 du 21/09/2025 au 24/10/2025 ; 2025 RS5 du 13/09/2025 au 16/12/2025 ; 2025 SW du 17/09/2025 au 03/11/2025. ; nettoyage : Voir la fiche « Mesures reçues » du chapitre 2 : lire_obs80 (src/trajectoires/orbite.py:80-95) écarte les lignes de type S, s, R, r, V, v, X, x et celles dont la station n'a pas de constantes de parallaxe ; les quasi-doublons sont repérés (pipeline/34_labo_donnees.py:47-52) mais PAS retirés du calcul.

**Preuve.**

- code : `index.html:1355-1372 — chNuit : calcule fac, lo, hi et la phrase de réponse (lignes de rep)`
- code : `index.html:280 — quant : index arrondi, sans interpolation`
- code : `pipeline/34_labo_donnees.py:116-154 — fenetre() : grille, tirages, nuage_fibre (échantillon 600)`
- code : `src/trajectoires/corps_neuf.py:405-473 — grille_adaptative`
- code : `configs/labo.json:9-16 — fenetre : mesures_min = 3, echantillon_fibre = 600, graine_fibre = 0, rtol = 1e-9`
- test : `tests/test_rang.py::test_rang_uniforme (réussi) — valide le thermomètre de la calibration ; aucun test ne vérifie la largeur de la fibre`
- test : `rejeu fait pour cette fiche : fenetre() sur 2025 UV (3 h et 24 h), 2025 RS5 (3 h), 2025 SW (24 h) redonne exactement labo.json (ρ des 600 tirages identiques)`
- sceau : Export non scellé (exploratoire) : pipeline/34_labo_donnees.py rejoue l'algorithme sans toucher aux sceaux. La méthode rejouée, corps_neuf.grille_adaptative, est gelée : sha256 de src/trajectoires/corps_neuf.py = ffe88832…53ef5f5 (registry/prereg_iter4_2026-12-09.json, tag git prereg-iter4 ; empreinte revérifiée aujourd'hui, identique). Résultats scellés voisins : tag verdict-O3-iter4 (porte synthétique), tag verdict-O1 (test à l'aveugle).
- rejouer : `make labo   (équivaut à .venv/bin/python -u pipeline/34_labo_donnees.py > results/labo.log ; nécessite data/external/de440s.bsp ; environ 6 minutes avec 5 processus, labo.log note 41 s à 358 s par objet). Rejeu partiel vérifié pour ces fiches : fenetre() de 34_labo_donnees.py relancée pour 2025 UV (3 h et 24 h), 2025 RS5 (3 h) et 2025 SW (24 h) redonne exactement les nombres du JSON (balayage, ESS, nuage ρ, meilleur point, rangs, rayons).`
- résultat : `results/labo.json › objets[].fenetres[].nuage_fibre`

**Hypothèses.**

- Prior : log ρ uniforme sur [0,001 ; 5] UA, ρ̇ uniforme sur [−0,03 ; +0,03] UA/jour, orbite liée au Soleil et pas satellite de la Terre (corps_neuf.py:443). Les hyperboliques et mini-lunes sont exclues (limite connue).
- Bruit de mesure σ = max(0,5″, √(χ²min/ddl)) : a priori de l'astrométrie moderne (rms d'Apophis 0,38″).

**Limites.**

- Le facteur dépend fortement de l'objet : de 2,1 à 181 à 3 h sur 5 objets.
- Les tirages sont limités à une région de prior : la fibre ne peut pas dépasser ρ = 5 UA ni ρ̇ = ±0,03 UA/j (52 km/s).
- Fibre étroite ne signifie pas fibre juste (2025 UV à 24 h : vérité hors région à 95 %, voir fiche d'honnêteté).

**Questions du jury.**

- **Votre « facteur 13,2 » est-il une incertitude statistique honnête ?** C'est la largeur de l'intervalle à 90 % de la distribution a posteriori sous les hypothèses ci-dessus (prior log-uniforme, bruit 0,5″). La couverture de ces régions a été testée : à 3 h les régions à 95 % couvrent 100 % mais parce qu'elles couvrent 95 à 104° de ciel (non informatives à J+30) ; à 24 h, sur 9 objets à l'aveugle, 75 % et 71,4 % (< 85 %, réfuté).
- **Pourquoi le résultat dépend-il tant du prior ?** Parce que la nuit ne contraint presque pas ρ : le a posteriori hérite du prior. Un prior en ρ uniforme (pas log) donnerait une autre fourchette. D-07 a choisi un seul prior explicite, log ρ uniforme (≡ ρ⁻⁵ en coordonnées cartésiennes), et a supprimé le second prior incohérent ; aucune sensibilité au prior n'est publiée : non prouvé.
- **Pourquoi la fenêtre « 24 h » de 2025 RS5 n'a-t-elle que 0,15 h d'arc ?** Parce que 2025 RS5 n'a que 3 mesures dans son premier jour. Le test à l'aveugle O1 l'exclut de la strate 24 h (arc < 12 h) ; la page l'affiche quand même sous le nom « 24 h » : c'est un écart avec la règle D-08.
- **Le tirage de 600 points suffit-il pour un centile à 5 % ?** Non pour une mesure fine. La preuve est dans les données : 2025 RS5 a exactement la même grille pour ses deux fenêtres (ESS 681,7), mais ses 600 tirages diffèrent (graine différente) et le facteur ρ₉₅/ρ₅ vaut 181 pour l'une et 144 pour l'autre, soit 25 % d'écart dû au seul échantillonnage de la queue de ρ. Suffisant pour un affichage, pas pour comparer deux facteurs.

### Tuile « Arc de la première nuit » (ex. 0,88 h · 4 mesures dans la fenêtre de 3 h)

*tuile (chapitre 3, dans « Pour aller plus loin »)* · identifiant `ch3-tuile-arc-premiere-nuit`

**En une phrase.** La durée entre la première et la dernière mesure utilisées, et leur nombre : c'est ce que l'ordinateur a réellement vu pour deviner la trajectoire.

**Ce qui est calculé.** On garde les mesures dont la date est au plus 3 h (ou 24 h) après la première. L'arc est (dernière − première) × 24, en heures ; le nombre est le compte de ces mesures. On exige au moins 3 mesures.

**Formule.**

`fenêtre = {i : t_i ≤ t₀ + fen} ;  arc_h = (t_dernière − t₀) × 24 ;  n = |fenêtre| ≥ 3`

| Symbole | Sens |
|---|---|
| fen | 0,125 j (3 h) ou 1,0 j (24 h) |
| t₀ | instant de la première mesure gardée |

**Pas à pas, avec nos valeurs.**

1. Arc et nombre de mesures (3 h / 24 h) par objet : 2025 UV 0,88 h, 4 mes. / 17,15 h, 16 mes. ; 2025 UQ4 1,06 h, 8 mes. / 23,97 h, 15 mes. ; 2025 SE4 2,06 h, 11 mes. / 23,20 h, 24 mes. ; 2025 RS5 0,15 h, 3 mes. / 0,15 h, 3 mes. ; 2025 SW 0,48 h, 4 mes. / 23,27 h, 34 mes..
2. 1. 2025 UV, 3 h : les 4 premières mesures sont aux jours 0 ; 0,01218 ; 0,02451 ; 0,0367. Arc = 0,0367 × 24 = 0,881 h → « 0,88 h ».
3. 2. 2025 UV, 24 h : 16 mesures, arc 17,15 h (jour 0,7146 × 24 = 17,15), de 5 stations : le premier « jour » de mesures se termine avant les 24 h.
4. 3. Le mot « première nuit » est un raccourci : la fenêtre 3 h contient 0,15 à 2,06 h d'arc réel, la fenêtre « 24 h » 0,15 à 23,97 h.
5. 4. Règle de strate (D-08) : « 3 h » = arc ≤ 3 h ; « 24 h » = arc ≥ 12 h. 2025 RS5 (0,15 h) ne la remplit pas pour la fenêtre 24 h.

**Algorithme : Sélection de mesures par fenêtre temporelle.** Coupe la série de mesures à 3 h ou 24 h après la première pour simuler « on vient de découvrir l'objet et on n'a qu'une nuit ».

*Pourquoi lui :* C'est le scénario de la question de départ (un astéroïde neuf) ; 3 h et 24 h sont deux situations typiques de l'EDA (docs/eda.md §4).

| Alternative | Résultat | Pourquoi écartée |
|---|---|---|
| Découpe par nuit astronomique | non mesuré | le dépôt a choisi des fenêtres fixes pour les stratifier et comparer |

**Données.** source : results/labo.json, écrit par pipeline/34_labo_donnees.py (le fichier lu par la page, artifacts-pages/laboratoire/labo.json, est identique : comparaison des deux JSON faite, égalité exacte). Mesures brutes : data/raw/obs_2025_UV.json, _UQ4, _SE4, _RS5, _SW (réponses du MPC, champ OBS80). ; combien : 10 fenêtres (5 objets × 2) ; periode : Mesures de septembre à décembre 2025 : 2025 UV du 16/10/2025 au 24/12/2025 ; 2025 UQ4 du 20/10/2025 au 25/12/2025 ; 2025 SE4 du 21/09/2025 au 24/10/2025 ; 2025 RS5 du 13/09/2025 au 16/12/2025 ; 2025 SW du 17/09/2025 au 03/11/2025. ; nettoyage : mesures gardées par lire_obs80 uniquement ; fenêtre exclue si moins de 3 mesures (configs/labo.json:10)

**Preuve.**

- code : `pipeline/34_labo_donnees.py:117-119 — i1 = t ≤ t[0] + fen ; exclusion si < 3 mesures`
- code : `pipeline/34_labo_donnees.py:150 — arc_h = (t[i1[-1]] − t[0]) × 24`
- code : `index.html:607-645 — vueNuit : tuile « Arc de la première nuit »`
- code : `configs/cibles_aveugle.json — fenetres_j = [0,125 ; 1,0]`
- test : `aucun test de ce découpage`
- sceau : Export non scellé (exploratoire) : pipeline/34_labo_donnees.py rejoue l'algorithme sans toucher aux sceaux. La méthode rejouée, corps_neuf.grille_adaptative, est gelée : sha256 de src/trajectoires/corps_neuf.py = ffe88832…53ef5f5 (registry/prereg_iter4_2026-12-09.json, tag git prereg-iter4 ; empreinte revérifiée aujourd'hui, identique). Résultats scellés voisins : tag verdict-O3-iter4 (porte synthétique), tag verdict-O1 (test à l'aveugle).
- rejouer : `make labo   (équivaut à .venv/bin/python -u pipeline/34_labo_donnees.py > results/labo.log ; nécessite data/external/de440s.bsp ; environ 6 minutes avec 5 processus, labo.log note 41 s à 358 s par objet). Rejeu partiel vérifié pour ces fiches : fenetre() de 34_labo_donnees.py relancée pour 2025 UV (3 h et 24 h), 2025 RS5 (3 h) et 2025 SW (24 h) redonne exactement les nombres du JSON (balayage, ESS, nuage ρ, meilleur point, rangs, rayons).`
- résultat : `results/labo.json › fenetres[].arc_h, n_nuit`

**Hypothèses.**

- Les premières mesures d'un objet sont représentatives de « la nuit de la découverte » : faux pour 8 objets sur 20 du banc, dont la première mesure précède la ligne de découverte de 5 à 84 jours (docs/eda.md §4).

**Limites.**

- Le mot « nuit » est trompeur : 3 h veut dire une seule station pour 14 objets sur 20 (EDA) ; 24 h veut souvent dire deux nuits.

**Questions du jury.**

- **Pourquoi 3 h et 24 h ?** Deux scénarios représentatifs choisis par le dépôt (cibles_aveugle.json) : il y a ≥ 3 mesures dans les 3 premières heures pour 15 objets sur 20 et un arc ≥ 12 h dans les 24 premières heures pour 13 sur 20 (EDA §4). Ce ne sont pas des optimaux.
- **Une fenêtre de 0,15 h (9 minutes) peut-elle porter le nom « 24 h » ?** Non, c'est une erreur d'étiquette pour 2025 RS5 (3 mesures seulement dans le premier jour). Le test O1 l'exclut ; la page la garde et la nomme « 24 h ».
- **Quelle est l'influence du nombre de mesures sur la fibre ?** Directe : 3 mesures (RS5) donnent un facteur 181, 34 mesures sur 23 h (SW) donnent 1,005. Mais 4 mesures de 2025 UV en 0,88 h donnent 13,2 : la durée d'arc compte autant que le nombre.

### Tuile « Stations dans la fenêtre » (ex. 1 · σ = 0,5″ · ESS = 366)

*tuile (chapitre 3, dans « Pour aller plus loin »)* · identifiant `ch3-tuile-stations-sigma-ess`

**En une phrase.** Combien d'observatoires ont fourni les mesures de la fenêtre, quel bruit de mesure (σ) le calcul a retenu, et combien de tirages « utiles » (ESS) la grille a obtenus.

**Ce qui est calculé.** n_stations = nombre de codes de station distincts dans la fenêtre. σ est le bruit de mesure supposé : au moins 0,5″, davantage si les mesures s'écartent trop de n'importe quelle orbite. ESS (taille d'échantillon effective) = 1 / Σ wᵢ², où wᵢ sont les poids normalisés des cases de la dernière grille.

**Formule.**

`σ = max(σ₀, √(χ²min / ddl)) si ddl ≥ 4, sinon σ₀ ;  ddl = 2n − 6 ;  ESS = 1 / Σᵢ wᵢ²  avec Σ wᵢ = 1`

| Symbole | Sens |
|---|---|
| σ₀ | 0,5″, bruit a priori d'une mesure moderne (corps_neuf.py:405-414) |
| χ²min | plus petite somme des carrés des écarts, en secondes d'arc au carré, sur la grille la plus fine |
| ddl | degrés de liberté : 2 coordonnées par mesure moins 6 paramètres d'orbite |
| ESS | nombre de tirages indépendants équivalent aux poids : 1 si un seul nœud domine, N si les N nœuds pèsent pareil |

**Pas à pas, avec nos valeurs.**

1. (n_stations ; σ ; ESS) par objet : 2025 UV 3 h (1 ; 0,500 ; 366,0), 24 h (5 ; 0,500 ; 40,4) ; 2025 UQ4 3 h (1 ; 0,500 ; 453,3), 24 h (3 ; 0,500 ; 37,5) ; 2025 SE4 3 h (2 ; 1,395 ; 173,8), 24 h (5 ; 1,223 ; 40,7) ; 2025 RS5 3 h (1 ; 0,500 ; 681,7), 24 h (1 ; 0,500 ; 681,7) ; 2025 SW 3 h (1 ; 0,500 ; 561,5), 24 h (9 ; 0,500 ; 31,4).
2. 1. 2025 UV, 3 h : n = 4 mesures → m = 8 → ddl = 8 − 6 = 2 < 4 : on garde σ = σ₀ = 0,5″. ESS = 366,0.
3. 2. 2025 UV, 24 h : n = 16 → ddl = 26 ; χ²min = 4,855″² → √(4,855 / 26) = 0,432 < 0,5 → σ = 0,5″. ESS = 40,4.
4. 3. 2025 SE4, 3 h : n = 11 → ddl = 16 ; χ²min = 31,148″² → √(31,148 / 16) = 1,395 → σ = 1,395″ (calcul refait, égal au JSON). 24 h : n = 24 → ddl = 42, χ²min = 62,781 → 1,223.
5. 4. Pourquoi σ sort du calcul : si les mesures s'écartent plus que 0,5″ d'une orbite (bruit sous-estimé, modèle imparfait), on élargit σ pour que les régions ne soient pas trop étroites (correction « à la Birge » : σ devient √(χ²min/ddl) dès que cette valeur dépasse σ₀, c'est-à-dire dès que le χ² réduit calculé avec σ₀ dépasse 1).

**Algorithme : Estimation du bruit par le χ² réduit (facteur de Birge) ; taille d'échantillon effective de Kish.** Le bruit est le bruit minimal supposé tant que les mesures s'accordent avec une orbite ; sinon on l'élargit au niveau que les mesures imposent. L'ESS compte combien de cases pèsent vraiment : 1 000 cases dont une seule pèse 99 % donnent ESS ≈ 1.

*Pourquoi lui :* La version 3 estimait σ sur la grille grossière, très loin du minimum : σ jusqu'à 146 391″ pour un bruit vrai de 0,5″ (porte O3 réfutée). Prendre le χ² de la grille la plus fine répare cela : D-15, M1 (χ²min de 20 à 5·10¹¹ sur la grille grossière à 24 h).

| Alternative | Résultat | Pourquoi écartée |
|---|---|---|
| σ estimé sur la grille grossière (itération 3) | région à 50 % couvre 65,3 % (hors de [40 ; 60]) sur 98 cibles synthétiques | verdict O3 réfuté (tag verdict-O3) |
| σ fixé à 0,8″ quand ddl < 4 (itération 3) | 10 cas sur 15 à 3 h concernés | vrai bruit 0,5″ : régions trop larges |

*Référence :* Birge, R. T., « The calculation of errors by the method of least squares », Physical Review 40, 207-227 (1932) ; taille d'échantillon effective : Kish, L., « Survey Sampling », Wiley (1965).

**Données.** source : results/labo.json, écrit par pipeline/34_labo_donnees.py (le fichier lu par la page, artifacts-pages/laboratoire/labo.json, est identique : comparaison des deux JSON faite, égalité exacte). Mesures brutes : data/raw/obs_2025_UV.json, _UQ4, _SE4, _RS5, _SW (réponses du MPC, champ OBS80). ; combien : 10 fenêtres ; periode : Mesures de septembre à décembre 2025 : 2025 UV du 16/10/2025 au 24/12/2025 ; 2025 UQ4 du 20/10/2025 au 25/12/2025 ; 2025 SE4 du 21/09/2025 au 24/10/2025 ; 2025 RS5 du 13/09/2025 au 16/12/2025 ; 2025 SW du 17/09/2025 au 03/11/2025. ; nettoyage : Voir la fiche « Mesures reçues » du chapitre 2 : lire_obs80 (src/trajectoires/orbite.py:80-95) écarte les lignes de type S, s, R, r, V, v, X, x et celles dont la station n'a pas de constantes de parallaxe ; les quasi-doublons sont repérés (pipeline/34_labo_donnees.py:47-52) mais PAS retirés du calcul.

**Preuve.**

- code : `src/trajectoires/corps_neuf.py:439-441 — bruit(c2, ok) : σ = max(σ₀, √(cmin/ddl)) si ddl ≥ 4`
- code : `src/trajectoires/corps_neuf.py:459 — ess = 1 / Σ w²`
- code : `pipeline/34_labo_donnees.py:63-106 — balayage() : evalue(), mêmes formules que grille_adaptative`
- code : `index.html:607-645 — vueNuit : tuile « Stations dans la fenêtre »`
- test : `aucun test direct de σ ni de l'ESS ; porte synthétique O3 (verdict_O3_iter4) valide l'ensemble`
- sceau : Export non scellé (exploratoire) : pipeline/34_labo_donnees.py rejoue l'algorithme sans toucher aux sceaux. La méthode rejouée, corps_neuf.grille_adaptative, est gelée : sha256 de src/trajectoires/corps_neuf.py = ffe88832…53ef5f5 (registry/prereg_iter4_2026-12-09.json, tag git prereg-iter4 ; empreinte revérifiée aujourd'hui, identique). Résultats scellés voisins : tag verdict-O3-iter4 (porte synthétique), tag verdict-O1 (test à l'aveugle).
- rejouer : `make labo   (équivaut à .venv/bin/python -u pipeline/34_labo_donnees.py > results/labo.log ; nécessite data/external/de440s.bsp ; environ 6 minutes avec 5 processus, labo.log note 41 s à 358 s par objet). Rejeu partiel vérifié pour ces fiches : fenetre() de 34_labo_donnees.py relancée pour 2025 UV (3 h et 24 h), 2025 RS5 (3 h) et 2025 SW (24 h) redonne exactement les nombres du JSON (balayage, ESS, nuage ρ, meilleur point, rangs, rayons).`
- résultat : `results/labo.json › fenetres[].sigma, ess, n_stations`

**Hypothèses.**

- Le bruit des mesures est le même pour toutes les stations : faux, l'EDA mesure un facteur 17 entre stations ; l'itération 5 ajoute un décalage commun par bloc station × nuit (b = 0,206″), sans effet mesurable à l'aveugle sur O1.

**Limites.**

- Un seul σ pour toute la nuit ; avec 1 seule station (3 h), le bruit réel est celui de cette station, inconnu.
- ESS ≥ 30 est un seuil choisi (prereg iter4), pas optimisé.

**Questions du jury.**

- **Pourquoi 0,5″ comme plancher ?** C'est l'ordre de grandeur de l'astrométrie moderne (rms 0,38″ sur Apophis, docs/eda.md) ; la sensibilité a été testée dans le tournoi : sig0 0,25″ → 0,5″ sans effet significatif sur la couverture ; 0,5″ → 1,0″ donne des régions 1,9 fois plus grandes à couverture déjà 100 % (docs/tournoi.md §5).
- **Pourquoi σ passe-t-il à 1,4″ pour 2025 SE4 ?** Parce que 11 mesures de 2 stations s'accordent mal avec une orbite à 0,5″ (χ²min = 31,1″², soit 1,95 par degré de liberté). Le code compense en élargissant σ. La cause (bruit réel de ces stations, modèle, mesure aberrante) n'est pas établie : non prouvé.
- **Un ESS de 31,4 pour 2025 SW (24 h) est-il suffisant ?** Il est tout juste au-dessus du seuil de 30 écrit d'avance. Le zoom s'arrête dès que ESS ≥ 30. Aucune étude n'établit que 30 suffit pour estimer un centile à 95 % ; l'ESS 31,4 est calculé sur 665 cases avec poids sur 900.

### Tuile « Tirages compatibles » (600 · « couples (ρ, ρ̇) qui expliquent aussi bien les mesures »)

*tuile (chapitre 3, dans « Pour aller plus loin »)* · identifiant `ch3-tuile-tirages-compatibles`

**En une phrase.** Le nombre de points dessinés dans le graphique principal : 600 orbites possibles tirées au sort, chacune compatible avec les mesures ; c'est un échantillon, pas un décompte de toutes les possibilités.

**Ce qui est calculé.** Le calcul tire 1 200 orbites au hasard selon les poids de la grille, retire celles qui ne sont pas liées au Soleil ou qui sont satellites de la Terre, puis le script d'export garde au hasard 600 d'entre elles (graine 0). La page compte celles dont ρ > 0 et ρ̇ est un nombre.

**Formule.**

`k ~ Catégorielle(w) ;  ρ_s = exp(ln ρ_k + U(−Δℓ/2, Δℓ/2)) ;  ρ̇_s = ρ̇_k + U(−Δr/2, Δr/2) ;  attributable_s ~ N(att_k, Σ_k), Σ_k = (H_k/σ² + 10⁻¹² I)⁻¹`

| Symbole | Sens |
|---|---|
| w | poids normalisés des cases de la dernière grille |
| Δℓ, Δr | pas de la grille en ln ρ et en ρ̇ : on déplace le point au hasard dans sa case |
| H_k | matrice 4 × 4 de Gauss-Newton au nœud k (information sur l'attributable) |

**Pas à pas, avec nos valeurs.**

1. 1. n_ech = 1 200 tirages par fenêtre (corps_neuf.py:405, n_ech = 1200). On retient les orbites admissibles : liées au Soleil (énergie héliocentrique négative) et non liées à la Terre (énergie géocentrique positive).
2. 2. fenetre() choisit min(600, nombre d'orbites) au hasard, sans remise, avec la graine 0 (configs/labo.json : echantillon_fibre = 600, graine_fibre = 0).
3. 3. Pour chacune, ρ = norme de (position − observateur) ; ρ̇ = (position − observateur)·(vitesse − vitesse de la Terre)/ρ (pipeline/34_labo_donnees.py:127).
4. 4. Les 10 jeux (5 objets × 2 fenêtres) ont 600 tirages chacun : la tuile affiche 600 partout. Le nombre réel d'orbites admissibles (n_ech de info) n'est pas exporté.
5. 5. Exemple 2025 UV, 3 h : ρ de 0,0108 à 0,4894 UA ; ρ̇ de -0,0251 à 0,0107 UA/jour ; ρ médian 0,0980 UA.

**Algorithme : Échantillonnage pondéré discret avec bruitage dans la case (« jitter ») et gaussienne sur l'attributable.** On choisit une case de la grille avec une probabilité proportionnelle à son poids, on déplace le point au hasard dans la case, et on tire les quatre autres nombres (l'attributable) autour de leur meilleure valeur selon la loi gaussienne que donne l'information de Gauss-Newton.

*Pourquoi lui :* Le déplacement dans la case évite que le nuage soit une grille régulière ; la gaussienne sur les 4 nombres bien contraints complète l'orbite à 6 dimensions.

| Alternative | Résultat | Pourquoi écartée |
|---|---|---|
| MCMC | échantillons corrélés, R-hat médian 1,59 à 3 h sur le banc réel (itération 3) | non convergé à 3 h ; voir fiche grille contre MCMC |

*Référence :* Échantillonnage par inversion de la fonction de répartition discrète : technique standard (numpy.random.Generator.choice avec probabilités).

**Données.** source : results/labo.json, écrit par pipeline/34_labo_donnees.py (le fichier lu par la page, artifacts-pages/laboratoire/labo.json, est identique : comparaison des deux JSON faite, égalité exacte). Mesures brutes : data/raw/obs_2025_UV.json, _UQ4, _SE4, _RS5, _SW (réponses du MPC, champ OBS80). ; combien : 600 tirages × 10 jeux ; periode : Mesures de septembre à décembre 2025 : 2025 UV du 16/10/2025 au 24/12/2025 ; 2025 UQ4 du 20/10/2025 au 25/12/2025 ; 2025 SE4 du 21/09/2025 au 24/10/2025 ; 2025 RS5 du 13/09/2025 au 16/12/2025 ; 2025 SW du 17/09/2025 au 03/11/2025. ; nettoyage : Voir la fiche « Mesures reçues » du chapitre 2 : lire_obs80 (src/trajectoires/orbite.py:80-95) écarte les lignes de type S, s, R, r, V, v, X, x et celles dont la station n'a pas de constantes de parallaxe ; les quasi-doublons sont repérés (pipeline/34_labo_donnees.py:47-52) mais PAS retirés du calcul.

**Preuve.**

- code : `src/trajectoires/corps_neuf.py:459-467 — tirages, jitter, gaussienne, admissibilité`
- code : `pipeline/34_labo_donnees.py:127-129 — ρ, ρ̇ des tirages ; échantillon de 600`
- code : `index.html:607-645 — tuile « Tirages compatibles » : idx.length`
- test : `tests/test_admissible.py::test_apophis_admissible et ::test_vitesse_excessive_non_liee (réussis) — vérifient le filtre « lié au Soleil »`
- sceau : Export non scellé (exploratoire) : pipeline/34_labo_donnees.py rejoue l'algorithme sans toucher aux sceaux. La méthode rejouée, corps_neuf.grille_adaptative, est gelée : sha256 de src/trajectoires/corps_neuf.py = ffe88832…53ef5f5 (registry/prereg_iter4_2026-12-09.json, tag git prereg-iter4 ; empreinte revérifiée aujourd'hui, identique). Résultats scellés voisins : tag verdict-O3-iter4 (porte synthétique), tag verdict-O1 (test à l'aveugle).
- rejouer : `make labo   (équivaut à .venv/bin/python -u pipeline/34_labo_donnees.py > results/labo.log ; nécessite data/external/de440s.bsp ; environ 6 minutes avec 5 processus, labo.log note 41 s à 358 s par objet). Rejeu partiel vérifié pour ces fiches : fenetre() de 34_labo_donnees.py relancée pour 2025 UV (3 h et 24 h), 2025 RS5 (3 h) et 2025 SW (24 h) redonne exactement les nombres du JSON (balayage, ESS, nuage ρ, meilleur point, rangs, rayons).`
- résultat : `results/labo.json › fenetres[].nuage_fibre`

**Hypothèses.**

- Les orbites hyperboliques et satellites de la Terre n'existent pas : le prior les exclut ; limite connue (mini-lunes, objets interstellaires).

**Limites.**

- 600 est la taille d'export, pas une mesure ; la tuile dit « couples » alors que chaque tirage est une orbite complète (6 nombres).
- Les tirages ne sont pas indépendants : ESS (de 31 à 682) est plus petit que 1 200.

**Questions du jury.**

- **« 600 tirages compatibles » est-il un résultat ?** Non : c'est la taille de l'échantillon exporté. Le résultat est la forme du nuage ; le nombre de tirages est un choix de configuration (configs/labo.json).
- **Ces tirages sont-ils indépendants ?** Non. Ils sont tirés d'un petit nombre de cases effectives (ESS 31 à 682 selon la fenêtre) avec un déplacement aléatoire dans la case. Plusieurs tirages peuvent venir de la même case.
- **Pourquoi « compatibles » ?** Parce qu'ils sont admissibles (liés au Soleil, non liés à la Terre) et pondérés par leur accord aux mesures ; leur accord n'est pas égal, les poids vont de ≈ 1 à e⁻⁶⁰ ; le qualificatif signifie « pas absurdes », pas « également bons ».

### Tuile « Meilleur point » (ex. 0,068 UA · ρ̇ = 0,0092 UA/j)

*tuile (chapitre 3) ; le point blanc cerclé de bleu du graphique principal* · identifiant `ch3-tuile-meilleur-point`

**En une phrase.** Parmi toutes les cases de la grille, celle qui a le plus fort poids : la distance et la vitesse radiale les plus favorisées par les mesures. Ce n'est pas le centre du nuage.

**Ce qui est calculé.** Dans la dernière grille, on prend la case de poids maximal (argmax). On lit la distance ρ de l'astéroïde à l'observateur et sa vitesse radiale ρ̇ pour l'orbite de cette case.

**Formule.**

`ib = argmax w ;  ρ = ‖r − O‖ ;  ρ̇ = (r − O)·(v − v_⊕) / ρ`

| Symbole | Sens |
|---|---|
| r, v | état (position, vitesse) de l'orbite de la case ib à l'instant de la première mesure |
| O, v_⊕ | position de l'observateur et vitesse de la Terre |

**Pas à pas, avec nos valeurs.**

1. 1. 2025 UV, 3 h : meilleur = {ρ = 0,067528 UA, ρ̇ = 0,0092415 UA/j} (labo.json).
2. 2. Distance : 0,067528 × 149 597 870,7 = 10,10 millions de km (26 fois la distance Terre-Lune).
3. 3. Vitesse : 0,0092415 UA/j × 149 597 870,7 / 86 400 = 16,00 km/s, positif = l'astéroïde s'éloigne.
4. 4. Position dans le nuage : ρ médian des 600 tirages = 0,0980 UA (le meilleur est plus près) ; ρ̇ médian = -0,00720 UA/j ; seulement 0,67 % des tirages ont un ρ̇ plus grand que celui du meilleur point : il est au bord du nuage en ρ̇.
5. 5. Meilleur points des 5 objets (3 h) : 2025 UV ρ = 0,0675 UA, ρ̇ = 0,00924 ; 2025 UQ4 ρ = 0,0993 UA, ρ̇ = -0,02172 ; 2025 SE4 ρ = 0,5232 UA, ρ̇ = 0,01228 ; 2025 RS5 ρ = 0,5690 UA, ρ̇ = -0,00517 ; 2025 SW ρ = 0,0083 UA, ρ̇ = 0,00903.
6. 6. La page l'affiche en blanc cerclé de bleu sur le graphique principal et comme disque blanc dans l'emboîtement des grilles.

**Algorithme : Mode (maximum a posteriori discrétisé) de la grille.** Choisit la case la plus probable, pas la moyenne ni la médiane des possibilités.

*Pourquoi lui :* C'est le point de départ naturel d'une propagation « meilleure estimation » : le tournoi montre qu'à 3 h prendre le meilleur point de la grille plutôt que le centre du nuage divise l'erreur par 4,7 (2 786″ contre 13 001″ ; docs/decouvertes.md M26).

| Alternative | Résultat | Pourquoi écartée |
|---|---|---|
| Centre (moyenne sur la sphère) du nuage | erreur 13 001″ contre 2 786″ pour le meilleur point (tournoi, 3 h, tous horizons) | à 3 h le nuage est courbé, son centre tombe dans une zone où l'objet ne peut pas être |

**Données.** source : results/labo.json, écrit par pipeline/34_labo_donnees.py (le fichier lu par la page, artifacts-pages/laboratoire/labo.json, est identique : comparaison des deux JSON faite, égalité exacte). Mesures brutes : data/raw/obs_2025_UV.json, _UQ4, _SE4, _RS5, _SW (réponses du MPC, champ OBS80). ; combien : 1 meilleur point par fenêtre ; periode : Mesures de septembre à décembre 2025 : 2025 UV du 16/10/2025 au 24/12/2025 ; 2025 UQ4 du 20/10/2025 au 25/12/2025 ; 2025 SE4 du 21/09/2025 au 24/10/2025 ; 2025 RS5 du 13/09/2025 au 16/12/2025 ; 2025 SW du 17/09/2025 au 03/11/2025. ; nettoyage : Voir la fiche « Mesures reçues » du chapitre 2 : lire_obs80 (src/trajectoires/orbite.py:80-95) écarte les lignes de type S, s, R, r, V, v, X, x et celles dont la station n'a pas de constantes de parallaxe ; les quasi-doublons sont repérés (pipeline/34_labo_donnees.py:47-52) mais PAS retirés du calcul.

**Preuve.**

- code : `src/trajectoires/corps_neuf.py:468 — ib = np.argmax(w) ; retour X[ib]`
- code : `pipeline/34_labo_donnees.py:126-128 — rb, rho_b, rdot_b du meilleur état`
- code : `index.html:555-566 — drawFibre : disque blanc du meilleur point`
- test : `aucun test`
- sceau : Export non scellé (exploratoire) : pipeline/34_labo_donnees.py rejoue l'algorithme sans toucher aux sceaux. La méthode rejouée, corps_neuf.grille_adaptative, est gelée : sha256 de src/trajectoires/corps_neuf.py = ffe88832…53ef5f5 (registry/prereg_iter4_2026-12-09.json, tag git prereg-iter4 ; empreinte revérifiée aujourd'hui, identique). Résultats scellés voisins : tag verdict-O3-iter4 (porte synthétique), tag verdict-O1 (test à l'aveugle).
- rejouer : `make labo   (équivaut à .venv/bin/python -u pipeline/34_labo_donnees.py > results/labo.log ; nécessite data/external/de440s.bsp ; environ 6 minutes avec 5 processus, labo.log note 41 s à 358 s par objet). Rejeu partiel vérifié pour ces fiches : fenetre() de 34_labo_donnees.py relancée pour 2025 UV (3 h et 24 h), 2025 RS5 (3 h) et 2025 SW (24 h) redonne exactement les nombres du JSON (balayage, ESS, nuage ρ, meilleur point, rangs, rayons).`
- résultat : `results/labo.json › fenetres[].meilleur`

**Hypothèses.**

- Le maximum d'une grille discrète représente le mode continu : la résolution est de 0,243 en ln ρ et 0,002 UA/j en ρ̇ au premier passage.

**Limites.**

- Le meilleur point peut être très éloigné du centre du nuage (ici au bord en ρ̇) : un mode n'est pas un centre.
- À 24 h, un point très favorisé peut manquer la vérité (2025 UV à 24 h).

**Questions du jury.**

- **Pourquoi le « meilleur » point est-il en bordure du nuage ?** Parce que le poids d'une case combine l'accord aux mesures et un facteur de volume (déterminant de H) ; la distribution est asymétrique et bornée par la contrainte « lié au Soleil » : le maximum est au bord alors que la masse est ailleurs. Pour 2025 UV, 0,67 % des tirages dépassent son ρ̇.
- **Le meilleur point est-il la meilleure prédiction ?** Pas toujours. À 3 h, il est 4,7 fois plus précis que le centre du nuage (tournoi), mais le grand cercle (méthode naïve) est encore meilleur sur le centre (1 358″ contre 12 471″ pour le MCMC). À 24 h les trois sont ex æquo.
- **La vitesse radiale de 16 km/s est-elle plausible ?** C'est un ordre de grandeur usuel pour un géocroiseur (non vérifié dans le dépôt) et elle est dans le prior de ±52 km/s. C'est une valeur parmi un nuage dont ρ̇ va de −0,025 à +0,011 UA/j (−43 à +18 km/s).

### Graphique « Le plan distance, vitesse radiale » (nuage de 600 tirages, point blanc = meilleur point) — la fibre

*graphique principal* · identifiant `ch3-plan-rho-rdot-fibre`

**En une phrase.** Chaque point bleu est une trajectoire possible de l'astéroïde qui explique aussi bien les mesures de la nuit : en largeur sa distance, en hauteur sa vitesse d'éloignement ; plus le nuage est étalé, moins on sait.

**Ce qui est calculé.** Pour chaque tirage on calcule sa distance à l'observateur ρ (axe horizontal, échelle logarithmique) et la vitesse à laquelle cette distance varie ρ̇ (axe vertical). Les 600 points sont tracés avec 40 % d'opacité ; le meilleur point est en blanc.

**Formule.**

`Une orbite = 6 nombres (3 de position, 3 de vitesse) = 4 « attribuables » mesurés (α, δ, α̇, δ̇) + 2 inconnues (ρ, ρ̇) ;  r = O + ρ·u ;  v = v_⊕ + ρ̇·u + ρ·(α̇·u_α + δ̇·u_δ)`

| Symbole | Sens |
|---|---|
| u | vecteur unitaire dans la direction mesurée (cosδ cosα, cosδ sinα, sinδ) |
| u_α, u_δ | dérivées de u par rapport à α et δ |
| α, δ | ascension droite et déclinaison |
| α̇, δ̇ | vitesses angulaires sur le ciel (rad/jour) |
| ρ | distance observateur-astéroïde (UA) |
| ρ̇ | vitesse radiale (UA/jour) |

**Pas à pas, avec nos valeurs.**

1. 1. Ce qu'une nuit mesure : la direction (2 nombres) et la vitesse apparente sur le ciel (2 nombres) = l'attributable. Comme une voiture dont on ne voit que les phares passer : on sait où elle va, pas si elle est petite et proche ou grosse et loin.
2. 2. Ce qu'elle ne mesure pas : la distance ρ et la vitesse radiale ρ̇. Pour chaque couple (ρ, ρ̇) il existe une orbite qui reproduit les mesures : ces couples forment la fibre (au-dessus de chaque attribuable, une famille de dimension 2).
3. 3. Preuve par les nombres (2025 SW, results/geometrie-sortie.txt, matrice d'information de Fisher à σ = 0,5″) : à 3 h (4 mesures), les 6 valeurs singulières sont [4,05·10⁷ ; 4,05·10⁷ ; 3,10·10⁵ ; 3,10·10⁵ ; 68,8 ; 5,97] : quatre directions sont bien mesurées, deux le sont de 10⁵ à 10⁶ fois moins (ce sont, d'après la géométrie, les directions de la distance et de la vitesse radiale : l'attribution à (ρ, ρ̇) n'est pas lue dans ce fichier) ; rapport 6,8·10⁶. À 24 h (34 mesures) : [5,74·10⁷ ; 5,74·10⁷ ; 1,28·10⁷ ; 1,28·10⁷ ; 1,30·10⁵ ; 9,01·10³], rapport 6,4·10³.
4. 4. 2025 UV, 3 h : ρ de 0,0274 à 0,3605 UA (5-95 %) et ρ̇ de -0,0216 à 0,0074 UA/j ; le nuage est un amas étalé (corrélation entre ln ρ et ρ̇ : −0,21 ; ρ̇ va de −0,025 à +0,011 pour ρ < 0,055 UA et de −0,022 à +0,006 pour ρ > 0,18 UA). La « banane » n'apparaît que plus tard, sur le ciel (fiche du nuage sur le ciel).
5. 5. 2025 UV, 24 h : ρ de 0,2206 à 0,2257 UA (facteur 1,02), ρ̇ de -0,00099 à -0,00017 UA/j : la courbure de la trajectoire sur 17 h fixe presque ρ et ρ̇.
6. 6. Axes : abscisse = ln ρ (ticks en UA), les marges de 8 % sont ajoutées ; ordonnée = ρ̇ en échelle linéaire (index.html:555-566).
7. 7. Contraintes sur les tirages (prior) : log ρ uniforme dans [0,001 ; 5] UA, ρ̇ uniforme dans [−0,03 ; +0,03] UA/j (= ±52 km/s), orbite liée au Soleil (énergie héliocentrique < 0) et non liée à la Terre (énergie géocentrique > 0).

**Algorithme : Région admissible en (ρ, ρ̇) avec marginalisation de Laplace sur l'attributable (4 paramètres) et balayage de grille sur les 2 autres.** Au lieu d'estimer UNE orbite, on cartographie toutes celles qui vont avec les mesures. Les 4 nombres bien contraints sont ajustés pour chaque (ρ, ρ̇) ; les 2 mal contraints sont balayés sur une grille.

*Pourquoi lui :* Seul moyen de représenter proprement l'ignorance sur la distance avec une nuit (voir fiche suivante sur la grille et la fiche « Pourquoi une grille plutôt qu'un MCMC ? »).

| Alternative | Résultat | Pourquoi écartée |
|---|---|---|
| Orbite unique (méthode de Gauss ou moindres carrés) | Gauss échoue (aucune racine) pour 5 objets sur 15 à 3 h ; erreur 3 à 4° pour les autres | tournoi (docs/tournoi.md §2) |
| Line of Variations (Milani 1999) | échoue dans 54 % des cas à 3 h ; couverture 39 % | trop étroite à 3 h, échecs de l'intégration |

*Référence :* Attributable, région admissible : Milani et al., CeMDA 90, 57-85 (2004) ; Line of Variations : Milani, A., Icarus 137, 269-292 (1999).

**Données.** source : results/labo.json, écrit par pipeline/34_labo_donnees.py (le fichier lu par la page, artifacts-pages/laboratoire/labo.json, est identique : comparaison des deux JSON faite, égalité exacte). Mesures brutes : data/raw/obs_2025_UV.json, _UQ4, _SE4, _RS5, _SW (réponses du MPC, champ OBS80). ; combien : 600 tirages par fenêtre ; periode : Mesures de septembre à décembre 2025 : 2025 UV du 16/10/2025 au 24/12/2025 ; 2025 UQ4 du 20/10/2025 au 25/12/2025 ; 2025 SE4 du 21/09/2025 au 24/10/2025 ; 2025 RS5 du 13/09/2025 au 16/12/2025 ; 2025 SW du 17/09/2025 au 03/11/2025. ; nettoyage : Voir la fiche « Mesures reçues » du chapitre 2 : lire_obs80 (src/trajectoires/orbite.py:80-95) écarte les lignes de type S, s, R, r, V, v, X, x et celles dont la station n'a pas de constantes de parallaxe ; les quasi-doublons sont repérés (pipeline/34_labo_donnees.py:47-52) mais PAS retirés du calcul.

**Preuve.**

- code : `src/trajectoires/corps_neuf.py:310-319 — _u et etat_attr : état (r, v) à partir de (attributable, ρ, ρ̇) avec temps de lumière`
- code : `src/trajectoires/corps_neuf.py:128-134 — admissible : énergies héliocentrique et géocentrique`
- code : `src/trajectoires/corps_neuf.py:443 — bornes du prior`
- code : `index.html:555-566 — drawFibre`
- code : `pipeline/10_geometrie.py:19-31 et results/geometrie-sortie.txt — valeurs singulières de Fisher (Sylvester)`
- test : `tests/test_admissible.py — le filtre lié/non lié (2 tests, réussis)`
- test : `tests/test_rang.py — calibration du rang (réussi)`
- sceau : Export non scellé (exploratoire) : pipeline/34_labo_donnees.py rejoue l'algorithme sans toucher aux sceaux. La méthode rejouée, corps_neuf.grille_adaptative, est gelée : sha256 de src/trajectoires/corps_neuf.py = ffe88832…53ef5f5 (registry/prereg_iter4_2026-12-09.json, tag git prereg-iter4 ; empreinte revérifiée aujourd'hui, identique). Résultats scellés voisins : tag verdict-O3-iter4 (porte synthétique), tag verdict-O1 (test à l'aveugle).
- rejouer : `make labo   (équivaut à .venv/bin/python -u pipeline/34_labo_donnees.py > results/labo.log ; nécessite data/external/de440s.bsp ; environ 6 minutes avec 5 processus, labo.log note 41 s à 358 s par objet). Rejeu partiel vérifié pour ces fiches : fenetre() de 34_labo_donnees.py relancée pour 2025 UV (3 h et 24 h), 2025 RS5 (3 h) et 2025 SW (24 h) redonne exactement les nombres du JSON (balayage, ESS, nuage ρ, meilleur point, rangs, rayons). ; .venv/bin/python pipeline/10_geometrie.py pour les valeurs singulières`
- résultat : `results/labo.json ; results/geometrie-sortie.txt`

**Hypothèses.**

- Le bruit est blanc et gaussien de σ = 0,5″ ; les erreurs de station corrélées ne sont pas dans la grille (itération 4).
- Le modèle de forces est suffisant sur quelques jours (Soleil, planètes, Lune, relativité du Soleil).

**Limites.**

- Le nuage dépend du prior : à 3 h le a posteriori hérite en grande partie du prior en ρ.
- Un seul instrument physique pour 3 h : une seule station dans 14 cas sur 20.
- À 24 h une région fine peut être fausse : M8 (erreur d'environ 3 σ sur ρ̇ pour 2025 UV : ρ à −1,0 σ, ρ̇ à −2,8 σ).

**Questions du jury.**

- **Pourquoi une grille en (ρ, ρ̇) et pas une ellipse gaussienne ?** Parce que la distribution est étalée sur un facteur 13 en distance (échelle log) et que la propagation d'une incertitude aussi grande est très non linéaire : sur le ciel le nuage devient une banane. Une ellipse (approximation linéaire) n'est valable que si l'incertitude est petite. À 3 h, la covariance linéaire échoue ou donne des régions inutilisables (candidat 4 du tournoi : 29 à 38 % d'échecs).
- **L'axe horizontal est logarithmique : pourquoi ?** Parce que le prior est log-uniforme et que ρ varie de 0,001 à 5 UA (un facteur 5 000). Sur un axe linéaire tous les points seraient collés à gauche.
- **La fibre contient-elle toutes les orbites possibles ?** Non : elle est limitée au prior (ρ < 5 UA, |ρ̇| < 52 km/s, liée au Soleil, non satellite de la Terre). Les objets hyperboliques et les mini-lunes sont exclus ; le dépôt le nomme « limite connue » (corps_neuf.py, en-tête de la méthode grille).
- **Pourquoi n'y a-t-il pas de loi mathématique donnant ρ ?** Parce que le problème est mal posé avec 4 nombres mesurés pour 6 inconnues : il manque de l'information, pas de la méthode. C'est une limite physique, distincte de l'impossibilité d'une formule par radicaux (fiche Lagrange et Galois).

### Pourquoi une nuit ne donne pas la distance par une formule : l'équation de Lagrange de degré 8 et le groupe de Galois S₈ (explication de fond, absente de la page actuelle)

*graphique principal (complément proposé ; la page ne contient ni « Lagrange » ni « Galois »)* · identifiant `ch3-lagrange-degre-8-galois-s8`

**En une phrase.** Avec trois mesures, la méthode de Gauss ramène la recherche de la distance au Soleil à une équation de degré 8 ; il n'existe pas de formule avec racines pour la résoudre (son groupe de Galois est S₈), donc on la résout par calcul numérique, et on ne s'en sert pas pour les nuits courtes.

**Ce qui est calculé.** Les trois directions observées et les trois instants donnent trois nombres A, B, E ; la distance r au Soleil à l'instant du milieu est racine d'un polynôme r⁸ + a r⁶ + b r³ + c = 0 dont les coefficients sortent de A, B, E, de la distance R Terre-Soleil et de μ = GM☉. Le code cherche les racines numériquement (numpy.roots) et garde les réelles positives.

**Formule.**

`r⁸ − (A² + 2AE + R²)·r⁶ − 2μB(A + E)·r³ − μ²B² = 0   (a = −(A²+2AE+R²), b = −2μB(A+E), c = −μ²B²) ;  ρ₂ = A + μB/r³`

| Symbole | Sens |
|---|---|
| r | distance héliocentrique de l'astéroïde à l'instant 2 (inconnue) |
| ρ₂ | distance observateur-astéroïde à l'instant 2 |
| A, B | constantes déduites des trois directions observées (rapports de déterminants) et des instants (orbite.py:167-169) |
| E | produit scalaire de la position héliocentrique de l'observateur R par la direction observée à l'instant 2 |
| μ | GM du Soleil en UA³/jour² |
| Galois S₈ | groupe de toutes les permutations des 8 racines : le plus grand possible ; pas de résolution par radicaux |

**Pas à pas, avec nos valeurs.**

1. 1. D'où vient le degré 8 : l'orbite képlérienne relie la distance observateur-astéroïde ρ₂ à r par ρ₂ = A + μB/r³ ; la géométrie du triangle Soleil-Terre-astéroïde donne r² = ρ₂² + 2ρ₂E + R². On remplace ρ₂ : r² = (A + μB/r³)² + 2E(A + μB/r³) + R². On multiplie par r⁶ : r⁸ = (A r³ + μB)² + 2E(A r³ + μB) r³ + R² r⁶, soit r⁸ − (A² + 2AE + R²) r⁶ − 2μB(A + E) r³ − μ²B² = 0. Les coefficients de r⁷, r⁵, r⁴, r², r sont nuls (orbite.py:170 : [1, 0, a, 0, 0, b, 0, 0, c]).
2. 2. Combien de solutions utiles : A² + 2AE + R² = (A + E)² + (R² − E²) ≥ 0 car R² ≥ E² (inégalité de Cauchy-Schwarz) et μ²B² ≥ 0. Les signes des coefficients sont donc (+, ≤0, ?, ≤0) : la règle de Descartes donne 1 ou 3 racines positives. Mesuré : Apophis décembre 2004 : 3 racines positives (3,655 ; 1,011 ; 0,982 UA) ; 2025 SW, UF4, TO8, RK1 : 1 racine ; 2025 SV : 3 (1,962 ; 1,195 ; 0,844).
3. 3. On filtre ensuite les racines pour lesquelles les trois distances ρ₁, ρ₂, ρ₃ sont positives (orbite.py:181). Pour Apophis il ne reste qu'une racine physique, ρ = 0,134 UA (docs/debats/contexte_galois.md).
4. 4. Pourquoi pas de formule : le théorème d'Abel-Ruffini (1824) puis Galois : une équation polynomiale se résout par radicaux (+, −, ×, ÷, √, ∛…) si et seulement si son groupe de Galois est résoluble. S₈ ne l'est pas.
5. 5. Preuve que le groupe est S₈ (docs/preuves/E6.md), polynôme témoin f₀ = r⁸ − 3r⁶ + 2r³ − 1 : (i) irréductible sur ℚ → groupe transitif ; (ii) discriminant = −2⁸·5²·71·593 < 0, non carré → le groupe contient une permutation impaire, il n'est pas dans A₈ ; (iii) modulo 7, f₀ se factorise en degrés 7 + 1 → le groupe contient un 7-cycle (théorème de Dedekind) → il est 2-transitif, donc primitif ; (iv) modulo 53, type (5, 2, 1) → le carré de ce Frobenius est un 5-cycle ; (v) théorème de Jordan (1873) : un groupe primitif de degré n contenant un cycle de longueur première p ≤ n − 3 contient A_n : ici p = 5 = 8 − 3 → A₈ ⊆ G ; avec (ii) G = S₈. Je l'ai revérifié aujourd'hui avec sympy 1.14 : irréductible, disc = −2⁸·5²·71·593, types 7+1 mod 7 et 5+2+1 mod 53.
6. 6. De f₀ à la famille physique : coefficients (A, B, E, R², μ) = (1/2, 1/3, −1/4, 1, 1) donnent a = −1, b = −1/6, c = −1/9, soit f₀ = 18r⁸ − 18r⁶ − 3r³ − 2 ; sympy : irréductible, discriminant non carré, type 7+1 modulo 53 et (5, 2, 1) modulo 7. Un second point (3/2, 1/5, −1/3, 5/4, 1) donne aussi S₈ selon E6.md (non revérifié ici). La dominance (la géométrie réelle remplit un ouvert de dimension 4 de la famille) est vérifiée numériquement : jacobienne de rang 4, plus petite valeur singulière ≥ 0,19 (results/dominance_E6.json : 1,401 ; 1,028 ; 0,970 ; 0,195 pour Apophis déc. 2004).
7. 7. Ce que cela NE dit PAS : S₈ interdit une formule exacte, pas un calcul numérique (np.roots trouve les racines en quelques millisecondes). Et ce n'est pas la raison pour laquelle une nuit ne donne pas la distance : la vraie raison est le manque d'information (4 nombres mesurés, 6 inconnues : fibre). Le rapport (§8) le dit : « on ne s'en sert pas pour affirmer il faut des régions » ; la conclusion « régions » vient des tests à l'aveugle.

**Algorithme : Méthode de Gauss (orbite préliminaire à partir de trois observations) ; irréductibilité et types de factorisation modulo p (théorème de Dedekind, Jordan) pour le groupe de Galois.** Gauss est la méthode classique : trois directions → une équation de degré 8 en r → une orbite par racine. Elle sert de point de départ pour les arcs de plus d'un jour (initial.py). Pour les nuits courtes elle échoue souvent : sur 15 objets à 3 h, aucune racine pour 5.

*Pourquoi lui :* Pour l'orbite de départ des arcs ≥ 1 jour : repartir de Gauss sur trois mesures espacées évite la divergence (initial.py, test_uf10_converge). Pour la fibre, la grille la remplace : elle ne résout pas Lagrange.

| Alternative | Résultat | Pourquoi écartée |
|---|---|---|
| Méthode de Laplace | non testée dans le dépôt | Gauss est plus stable pour des arcs courts selon la littérature ; non mesuré ici |
| Grille sur (ρ, ρ̇) | 0 % d'échec à 3 h, contre 34 % pour Gauss + corrections (docs/tournoi.md) | n/a : c'est la méthode retenue |

*Référence :* Gauss, C. F., « Theoria motus corporum coelestium » (1809) ; Bate, R. R., Mueller, D. D. et White, J. E., « Fundamentals of Astrodynamics », Dover (1971), chap. 5 ; Milani, A. et Gronchi, G. F., « Theory of Orbit Determination », Cambridge University Press (2010) ; pour Galois : Cox, D. A., « Galois Theory », Wiley (2004).

**Données.** source : src/trajectoires/orbite.py (gauss), results/galois_resultats.json (12 cas), results/dominance_E6.json, docs/preuves/E6.md ; données des cas : Apophis (data/raw/apophis_obs.json) et 5 corps neufs de 2025 ; combien : 12 cas dans pipeline/09_galois.py (1 Apophis, 5 corps neufs, 6 coefficients rationnels aléatoires) ; 2 points témoins symboliques ; periode : Apophis décembre 2004 ; premières nuits de 2025 ; nettoyage : coefficients arrondis à 12 chiffres significatifs : ce ne sont PAS des points physiques (E6.md « Ce qu'il ne faut pas dire »)

**Preuve.**

- code : `src/trajectoires/orbite.py:157-185 — gauss() ; ligne 170 : co = [1, 0, −(A²+2AE+R²), 0, 0, −2μB(A+E), 0, 0, −μ²B²] ; ligne 171 : racines réelles positives`
- code : `src/trajectoires/initial.py:39-62 — orbite_initiale : Gauss sur trois mesures espacées`
- code : `pipeline/09_galois.py:17-60 — irréductibilité, discriminant, types de Frobenius pour p < 4 000`
- code : `pipeline/22_dominance_E6.py — rang de la jacobienne (différences finies)`
- code : `docs/preuves/E6.md — la preuve, relue par un agent indépendant le 09/12/2026`
- test : `tests/test_initial.py::test_uf10_converge (marqué lent, réussi) — l'orbite de départ par Gauss converge sur 2025 UF10 (rms < 1″)`
- test : `aucun test automatisé de la preuve de Galois : preuve relue à la main (« correcte avec corrections mineures »), points témoins revérifiés avec sympy pour cette fiche ; la dominance n'est vérifiée que numériquement (différences finies), pas formellement : non prouvé de façon exacte`
- sceau : docs/preuves/E6.md « prouvé » pour les coefficients indépendants ; famille physique « prouvé avec une étape vérifiée numériquement » (la dominance). Résultat non scellé dans registry/.
- rejouer : `make maths (équivaut à pipeline/09_galois.py, 10, 11, 22) ; ou, pour le témoin : .venv/bin/python -c "import sympy as sp; r=sp.symbols('r'); f=r**8-3*r**6+2*r**3-1; print(sp.Poly(f,r).is_irreducible, sp.factorint(sp.discriminant(f,r)), sp.Poly(f,r,modulus=7).factor_list(), sp.Poly(f,r,modulus=53).factor_list())"`
- résultat : `results/galois_resultats.json ; results/dominance_E6.json`

**Hypothèses.**

- Mouvement képlérien entre les trois instants (développement de f et g à l'ordre 3 en τ) : valable pour des arcs courts ; sur de longs arcs, le méthode de Gauss est une orbite préliminaire corrigée ensuite par moindres carrés.
- Le groupe de Galois générique vaut pour des coefficients génériques (indéterminés) ; par irréductibilité de Hilbert, les exceptions forment un ensemble mince, mais un jeu particulier de coefficients peut avoir un groupe plus petit.

**Limites.**

- La conclusion physique (« il faut raisonner en régions ») ne découle pas de S₈.
- Dominance vérifiée en 6 points par différences finies, pas par un calcul symbolique exact.
- La page actuelle ne mentionne ni Lagrange ni Galois : cette fiche est à insérer.

**Questions du jury.**

- **S₈ rend-il la détermination d'orbite impossible ?** Non. S₈ interdit seulement une formule avec radicaux. Les racines se calculent numériquement avec une précision arbitraire. Les 12 cas de 09_galois.py ont été résolus ; Apophis en décembre 2004 donne 3 racines positives dont 1 physique.
- **Pourquoi alors utiliser une grille plutôt que Gauss ?** Parce que sur trois mesures d'une nuit de 3 h Gauss échoue (aucune racine pour 5 objets sur 15) ou donne une erreur de 3 à 4° ; et surtout parce qu'une orbite unique cache l'incertitude : le nuage est le vrai résultat.
- **Votre preuve de S₈ est-elle formelle ?** Pour les coefficients indépendants, elle repose sur des théorèmes classiques (Dedekind, Jordan) et un point témoin que j'ai revérifié avec sympy (irréductibilité, discriminant, types modulo 7 et 53). Pour la famille physique il reste l'étape de dominance, numérique (rang 4 en 6 points, plus petite valeur singulière 0,19). Elle n'a pas été formalisée dans un assistant de preuve : non prouvé formellement.
- **Les 12 cas de 09_galois.py prouvent-ils que le groupe de cette nuit est S₈ ?** Non, et le dépôt le dit : l'arrondi à 12 chiffres casse la relation c = −(μB)², ces polynômes ne sont pas des points physiques. Le résultat juste est générique ; les exceptions sont un ensemble mince (Hilbert).

### Graphique « Le balayage de la grille » (gauche : emboîtement des grilles, rectangles étape 0, 1, 2…)

*pour aller plus loin (sous-bloc « Comment le nuage est construit : le balayage de la grille »)* · identifiant `ch3-balayage-emboitement-grilles`

**En une phrase.** On quadrille d'abord toutes les distances et vitesses possibles, puis on zoome plusieurs fois sur la zone qui explique les mesures : chaque rectangle est la grille d'une étape, de plus en plus petit.

**Ce qui est calculé.** Le script rejoue les passes de grille_adaptative et exporte, pour chaque étape, les coordonnées de la grille et les poids. La page dessine le contour de chaque étape jusqu'à celle choisie par le curseur, dans le repère (ln ρ, ρ̇) de l'étape 0.

**Formule.**

`étape 0 : ln ρ ∈ [ln 0,001 ; ln 5] en 36 pas, ρ̇ ∈ [−0,03 ; +0,03] en 31 pas ;  étape k+1 : boîte englobante des cases avec ln w > −25, élargie d'une case, en 30 × 30 pas`

| Symbole | Sens |
|---|---|
| ln w | logarithme du poids relatif au maximum (ln w = 0 pour la meilleure case) |
| −25 | seuil : une case dont le poids est inférieur à e⁻²⁵ ≈ 1,4·10⁻¹¹ du maximum n'oriente pas le zoom |
| 30 | ESS minimal visé avant d'arrêter les zooms ; au plus 6 zooms |

**Pas à pas, avec nos valeurs.**

1. 1. 2025 UV, 24 h : étape 0 : 36×31 cases, largeur ρ̇ 0,06000 UA/j, ρ de 0,0010 à 4,9998 UA, σ 0,970″, ESS 1,7, χ²min 24,465″², 4 cases avec poids | étape 1 : 30×30 cases, largeur ρ̇ 0,00800 UA/j, ρ de 0,1657 à 0,2696 UA, σ 0,500″, ESS 4,8, χ²min 5,058″², 129 cases avec poids | étape 2 : 30×30 cases, largeur ρ̇ 0,00359 UA/j, ρ de 0,2096 à 0,2357 UA, σ 0,500″, ESS 40,4, χ²min 4,855″², 868 cases avec poids.
2. 2. Calcul des pas de l'étape 0 : Δ ln ρ = ln(5 / 0,001) / 35 = 8,5172 / 35 = 0,2434 (JSON : logrho[1] − logrho[0] = 0,2434) ; Δρ̇ = 0,06 / 30 = 0,002.
3. 3. Zoom de l'étape 0 à 1 : la largeur en ρ̇ passe de 0,06 à 0,008 (facteur 7,5) ; en ln ρ de 8,52 à ln(0,2696 / 0,1657) = 0,487 (facteur 17,5).
4. 4. Règle d'arrêt (corps_neuf.py:449) : tant que zooms < 6 et (zooms = 0 ou ESS < 30). Le premier zoom est inconditionnel ; 2025 UV à 3 h s'arrête à l'étape 1 (ESS 366 ≥ 30) ; à 24 h il faut 2 zooms (ESS 1,7 → 4,8 → 40,4). 2025 SW à 24 h : 3 zooms (ESS 1,0 → 1,0 → 10,5 → 31,4).
5. 5. Évaluations : 36 × 31 = 1 116 nœuds à l'étape 0 puis 30 × 30 = 900 par zoom ; 2025 UV à 24 h : 1 116 + 900 + 900 = 2 916 nœuds. Chaque nœud : 6 itérations de Gauss-Newton sur 4 paramètres, chacune intégrant 5 orbites (une de base et 4 perturbées pour les différences finies) : (1 + 4) × 6 = 30 orbites intégrées par nœud plus 1 finale (DOP853, rtol 10⁻⁹).
6. 6. Temps : labo.log note 41 s (2025 RS5) à 358 s (2025 SE4) pour tout l'objet (2 fenêtres + ajustement) avec 5 processus en parallèle ; rejeu de la fenêtre 3 h de 2025 UV : 11 s, 24 h : 126 s, 2025 SW 24 h : 135 s (mesuré aujourd'hui).

**Algorithme : Grille adaptative à zoom emboîté (raffinement de maillage guidé par les poids).** Comme chercher un objet dans une pièce : on balaie d'abord la pièce entière à grands pas, on repère la zone où il y a quelque chose, puis on refait un balayage fin de cette zone seulement, et ainsi de suite jusqu'à avoir assez de points utiles.

*Pourquoi lui :* Une grille fixe de 40 × 40 sur la totalité du domaine manque le minimum à 24 h : à l'itération 3 la région à 50 % couvrait 65,3 % (hors de [40 ; 60]). Le zoom adaptatif, avec le χ² pris sur la grille la plus fine, ramène 40,8 % / 93,9 % (porte O3 itération 4, passée de justesse).

| Alternative | Résultat | Pourquoi écartée |
|---|---|---|
| Grille fixe 40 × 40 sur deux passes (itération 3, grille()) | 65,3 % à 50 %, 88,8 % à 95 % sur 98 cibles synthétiques | réfutée par la porte O3 |
| MCMC | R-hat médian 1,59 à 3 h | non convergé ; voir fiche dédiée |

*Référence :* Raffinement adaptatif de maillage : technique générale ; ici décision D-15 du dépôt (docs/decisions.md).

**Données.** source : results/labo.json, écrit par pipeline/34_labo_donnees.py (le fichier lu par la page, artifacts-pages/laboratoire/labo.json, est identique : comparaison des deux JSON faite, égalité exacte). Mesures brutes : data/raw/obs_2025_UV.json, _UQ4, _SE4, _RS5, _SW (réponses du MPC, champ OBS80). (champ balayage[]) ; combien : 2 à 4 étapes par fenêtre ; periode : Mesures de septembre à décembre 2025 : 2025 UV du 16/10/2025 au 24/12/2025 ; 2025 UQ4 du 20/10/2025 au 25/12/2025 ; 2025 SE4 du 21/09/2025 au 24/10/2025 ; 2025 RS5 du 13/09/2025 au 16/12/2025 ; 2025 SW du 17/09/2025 au 03/11/2025. ; nettoyage : Voir la fiche « Mesures reçues » du chapitre 2 : lire_obs80 (src/trajectoires/orbite.py:80-95) écarte les lignes de type S, s, R, r, V, v, X, x et celles dont la station n'a pas de constantes de parallaxe ; les quasi-doublons sont repérés (pipeline/34_labo_donnees.py:47-52) mais PAS retirés du calcul.

**Preuve.**

- code : `src/trajectoires/corps_neuf.py:443-458 — boucle de zoom ; ligne 450 : sel = lw > −25`
- code : `pipeline/34_labo_donnees.py:63-106 — balayage() : rejoue les passes en gardant chaque étape`
- code : `index.html:568-584 — extent() et drawZoom()`
- code : `configs/labo.json:17-28 — grille1 = [36, 31], grille2 = [30, 30], iters = 6, ess_min = 30, zooms_max = 6, rho_min = 0,001, rho_max = 5, rdot_max = 0,03, seuil_logw = −25`
- test : `aucun test du balayage ; vérifié par rejeu : l'export (balayage entier) est identique à un nouveau calcul pour 2025 UV 3 h et 24 h, 2025 RS5 3 h, 2025 SW 24 h ; la porte O3 (registry/verdict_O3_iter4_2026-12-09.json) valide l'algorithme global`
- sceau : Export non scellé (exploratoire) : pipeline/34_labo_donnees.py rejoue l'algorithme sans toucher aux sceaux. La méthode rejouée, corps_neuf.grille_adaptative, est gelée : sha256 de src/trajectoires/corps_neuf.py = ffe88832…53ef5f5 (registry/prereg_iter4_2026-12-09.json, tag git prereg-iter4 ; empreinte revérifiée aujourd'hui, identique). Résultats scellés voisins : tag verdict-O3-iter4 (porte synthétique), tag verdict-O1 (test à l'aveugle).
- rejouer : `make labo   (équivaut à .venv/bin/python -u pipeline/34_labo_donnees.py > results/labo.log ; nécessite data/external/de440s.bsp ; environ 6 minutes avec 5 processus, labo.log note 41 s à 358 s par objet). Rejeu partiel vérifié pour ces fiches : fenetre() de 34_labo_donnees.py relancée pour 2025 UV (3 h et 24 h), 2025 RS5 (3 h) et 2025 SW (24 h) redonne exactement les nombres du JSON (balayage, ESS, nuage ρ, meilleur point, rangs, rayons).`
- résultat : `results/labo.json › fenetres[].balayage`

**Hypothèses.**

- La zone utile est convexe et compacte : le rectangle englobant des nœuds ln w > −25 la contient. Si la distribution est multimodale (deux îlots éloignés), le rectangle englobe aussi l'espace entre eux ; la méthode reste valide mais gaspille des cases.

**Limites.**

- Le seuil −25 et le seuil ESS ≥ 30 sont des choix du préenregistrement, pas des optima : l'ablation du tournoi ne voit aucun effet du zoom à 15 objets.
- Le domaine de départ est fixé (ρ ∈ [0,001 ; 5] UA, |ρ̇| ≤ 0,03) : une orbite hors domaine n'est jamais visitée.
- 2025 SW à 24 h : à l'étape 1 une seule case avec poids sur 900 (ESS 1,0) : le zoom a failli perdre la zone.

**Questions du jury.**

- **Pourquoi ESS ≥ 30 et −25 ?** Choix du préenregistrement de l'itération 4 (registry/prereg_iter4_2026-12-09.json) sans calibration publiée. La porte synthétique O3 a été passée avec ces valeurs (40,8 % et 93,9 %, une seule cible au-dessus de la borne basse) ; aucune sensibilité n'est publiée : non prouvé.
- **Le zoom peut-il manquer un second pic de la distribution ?** Oui en principe : la boîte englobante couvre les deux pics s'ils sont à des poids > e⁻²⁵ ; mais si le premier balayage grossier ne voit pas un pic étroit, le zoom le manque. Le dépôt ne teste pas la multimodalité (limite connue sur les hyperboliques et mini-lunes).
- **La grille est-elle déterministe ?** Le balayage l'est (aucun hasard). Les tirages qui suivent utilisent un générateur dont la graine est fixée par objet et fenêtre dans le labo (graine(des) + fen × 1000) ; le script rejoue ces tirages à l'identique, vérifié aujourd'hui sur quatre fenêtres.
- **Pourquoi 6 itérations de Gauss-Newton par nœud ?** Choix de l'itération 4 (« 6 pas au lieu de 4 »). Aucune étude de convergence par nœud n'est publiée ; le χ² min est cohérent d'un zoom à l'autre (ex. 24,465 → 5,058 → 4,855 pour 2025 UV à 24 h).

### Graphique « Le balayage de la grille » (droite : carte de chaleur des poids de la grille ; légende poids faible à maximal, non admissible, case de poids maximal)

*pour aller plus loin (sous-bloc « Comment le nuage est construit : le balayage de la grille »)* · identifiant `ch3-balayage-carte-de-chaleur`

**En une phrase.** Chaque case de la grille est colorée selon son poids : sombre si les mesures la rejettent, bleue vive si elles la préfèrent ; les cases claires sont celles qu'on ne peut pas retenir (orbite non liée au Soleil ou poids quasi nul).

**Ce qui est calculé.** Pour la grille de l'étape choisie, la page lit log w (logarithme du poids relatif au maximum) de chaque case et l'affiche : opacité = 0,06 + 0,94 × √(exp(log w)). Une case sans valeur est dessinée de la couleur du fond. Un anneau marque la case de poids maximal.

**Formule.**

`w(ρ, ρ̇) ∝ exp(−χ²min(ρ, ρ̇) / (2σ²)) × det(H(ρ, ρ̇)/σ²)^(−1/2) ;  log w = ln w − max ln w ;  case colorée si log w ≥ −60, sinon grisée`

| Symbole | Sens |
|---|---|
| χ²min(ρ, ρ̇) | plus petite somme des carrés des écarts (″²) quand on ajuste les 4 autres paramètres, ρ et ρ̇ étant fixés |
| H | matrice 4 × 4 JᵀJ de Gauss-Newton : l'information sur les 4 paramètres ajustés |
| det(H/σ²)^(−1/2) | volume du « tube » d'orbites autour de l'optimum (approximation de Laplace) |
| non admissible | orbite non liée au Soleil, ou liée à la Terre, ou calcul non fini : poids exclu (−∞) |

**Pas à pas, avec nos valeurs.**

1. 1. Principe : pour chaque couple (ρ, ρ̇), on fait 6 itérations de Gauss-Newton sur (α, δ, α̇, δ̇) à partir d'une droite ajustée sur les mesures (attr_initial), on obtient χ²min et H. Cela revient à « tester si une orbite de cette distance et de cette vitesse peut coller aux mesures ».
2. 2. Poids : log w = −χ²min/(2σ²) − ½ ln det(H/σ²) si l'orbite est admissible, −∞ sinon ; puis on retranche le maximum. Le second terme est la marginalisation de Laplace de l'intégrale gaussienne sur les 4 paramètres (corps_neuf.py:435-437).
3. 3. Exemple 2025 UV, 24 h, étape 2 : grille de 30 × 30 cases, 868 avec un poids (96 %) ; σ = 0,5″, ESS = 40,4, χ² min = 4,855.
4. 4. Exemple 2025 UV, 3 h, étape 0 (affichée par défaut) : grille de 36 × 31 = 1 116 cases, 311 avec un poids (28 %) ; σ = 0,5″, ESS = 185 (184,8), χ² min = 0,012.
5. 5. Opacité : une case à 1 % du poids maximal (log w = −4,6) a une opacité 0,06 + 0,94 × √0,01 = 0,154 ; une case à 10⁻⁴ du maximum : 0,06 + 0,94 × 0,01 = 0,069. La racine carrée rend visibles des cases peu pondérées.
6. 6. Le JSON arrondit log w à 2 décimales et le remplace par null en dessous de −60 ou quand il n'est pas fini (pipeline/34_labo_donnees.py:97) : la légende « non admissible » regroupe donc les orbites exclues ET celles dont le poids est inférieur à e⁻⁶⁰.

**Algorithme : Vraisemblance profilée avec approximation de Laplace sur les paramètres de nuisance.** On veut, pour chaque (ρ, ρ̇), la probabilité qu'une orbite de ce type explique les mesures, quelles que soient les quatre autres valeurs. On remplace l'intégrale sur ces quatre valeurs par son approximation gaussienne autour de l'optimum, qui vaut exp(−χ²min/2σ²) fois un facteur de volume.

*Pourquoi lui :* Le calcul exact serait une intégrale à 4 dimensions par case ; l'approximation gaussienne est exacte si le modèle est linéaire dans les 4 paramètres, ce qui est raisonnable sur une nuit (ils sont bien contraints). Validée globalement par la porte O3 itération 4.

| Alternative | Résultat | Pourquoi écartée |
|---|---|---|
| MCMC sur les 6 paramètres | R-hat médian 1,59 à 3 h ; cœur à 35,7 % sur banc synthétique | non convergé ; voir fiche dédiée |
| Vraisemblance seule sans facteur de volume | non testé dans le dépôt | le facteur det(H)^(−1/2) corrige le biais de profilage ; non ablaté |

*Référence :* Approximation de Laplace : Tierney, L. et Kadane, J. B., « Accurate approximations for posterior moments and marginal densities », Journal of the American Statistical Association 81, 82-86 (1986) ; Gauss-Newton : Nocedal, J. et Wright, S. J., « Numerical Optimization », Springer, 2e éd. (2006), chap. 10.

**Données.** source : results/labo.json, écrit par pipeline/34_labo_donnees.py (le fichier lu par la page, artifacts-pages/laboratoire/labo.json, est identique : comparaison des deux JSON faite, égalité exacte). Mesures brutes : data/raw/obs_2025_UV.json, _UQ4, _SE4, _RS5, _SW (réponses du MPC, champ OBS80). (champ balayage[].logw, 1 matrice 36×31 puis 30×30 par étape) ; combien : 2 à 4 grilles par fenêtre, 900 à 1 116 cases ; periode : Mesures de septembre à décembre 2025 : 2025 UV du 16/10/2025 au 24/12/2025 ; 2025 UQ4 du 20/10/2025 au 25/12/2025 ; 2025 SE4 du 21/09/2025 au 24/10/2025 ; 2025 RS5 du 13/09/2025 au 16/12/2025 ; 2025 SW du 17/09/2025 au 03/11/2025. ; nettoyage : Voir la fiche « Mesures reçues » du chapitre 2 : lire_obs80 (src/trajectoires/orbite.py:80-95) écarte les lignes de type S, s, R, r, V, v, X, x et celles dont la station n'a pas de constantes de parallaxe ; les quasi-doublons sont repérés (pipeline/34_labo_donnees.py:47-52) mais PAS retirés du calcul.

**Preuve.**

- code : `src/trajectoires/corps_neuf.py:420-437 — passe() et poids()`
- code : `src/trajectoires/corps_neuf.py:120-126 — chi2_nuage : résidus (modèle − mesure) en secondes d'arc, temps de lumière inclus`
- code : `src/trajectoires/corps_neuf.py:128-134 — admissible`
- code : `pipeline/34_labo_donnees.py:63-106 — balayage() rejoué`
- code : `index.html:586-601 — drawHeat : opacité et statistiques de l'étape`
- test : `tests/test_admissible.py (2 tests, réussis) — admissibilité ; aucun test du poids de Laplace ; vérifié par rejeu identique à labo.json`
- sceau : Export non scellé (exploratoire) : pipeline/34_labo_donnees.py rejoue l'algorithme sans toucher aux sceaux. La méthode rejouée, corps_neuf.grille_adaptative, est gelée : sha256 de src/trajectoires/corps_neuf.py = ffe88832…53ef5f5 (registry/prereg_iter4_2026-12-09.json, tag git prereg-iter4 ; empreinte revérifiée aujourd'hui, identique). Résultats scellés voisins : tag verdict-O3-iter4 (porte synthétique), tag verdict-O1 (test à l'aveugle).
- rejouer : `make labo   (équivaut à .venv/bin/python -u pipeline/34_labo_donnees.py > results/labo.log ; nécessite data/external/de440s.bsp ; environ 6 minutes avec 5 processus, labo.log note 41 s à 358 s par objet). Rejeu partiel vérifié pour ces fiches : fenetre() de 34_labo_donnees.py relancée pour 2025 UV (3 h et 24 h), 2025 RS5 (3 h) et 2025 SW (24 h) redonne exactement les nombres du JSON (balayage, ESS, nuage ρ, meilleur point, rangs, rayons).`
- résultat : `results/labo.json › fenetres[].balayage[].logw`

**Hypothèses.**

- Le modèle est linéaire autour de l'optimum pour les 4 paramètres d'attributable : bon sur une nuit ; à 24 h avec des mesures très précises, la non-linéarité peut compter.
- Bruit blanc de σ commun à toutes les mesures.

**Limites.**

- La légende « non admissible » mélange exclusion physique et poids < e⁻⁶⁰.
- Pas de prise en compte des biais de station dans cette version (itération 4).

**Questions du jury.**

- **Pourquoi le facteur de volume det(H)^(−1/2) ?** Parce qu'on intègre sur 4 paramètres de nuisance et non qu'on les fixe à l'optimum : une case où l'optimum est étroit (H grand) occupe un petit volume d'orbites et compte moins. Sans ce facteur, les cases à ρ petit (où la parallaxe contraint fort) seraient surpondérées. L'effet de ce facteur n'est pas ablaté dans le dépôt : non prouvé.
- **Un poids très faible est-il un poids nul ?** Non : jusqu'à e⁻⁶⁰ environ (le JSON ne distingue pas en dessous). Un tirage dans ces cases est quasi impossible : avec ESS ≤ 700, la probabilité de tirer une case à e⁻²⁵ est de l'ordre de 10⁻¹¹.
- **La carte de chaleur dépend-elle de σ ?** Oui : un σ plus grand élargit la zone colorée. σ est le plancher de 0,5″ ou le résultat d'un χ² réduit : 1,395″ pour 2025 SE4 à 3 h. Le tournoi montre qu'un σ doublé double la taille de région à 24 h (×1,9) sans effet sur la couverture.

### Tableau du balayage : colonnes Étape, Grille, Largeur en ρ̇ (UA/j), σ (″), ESS, χ² min

*tableau (sous les deux graphiques du balayage)* · identifiant `ch3-balayage-tableau-des-etapes`

**En une phrase.** Pour chaque étape du zoom, le tableau donne la taille de la grille, la largeur de la zone explorée en vitesse radiale, le bruit retenu, la taille d'échantillon effective et la meilleure qualité d'accord ; il montre comment le zoom resserre le calcul.

**Ce qui est calculé.** Une ligne par étape de balayage. Largeur ρ̇ = max(ρ̇) − min(ρ̇) de la grille ; σ, ESS, χ²min sont ceux de l'étape ; la page n'ajoute que la mise en forme à 3 chiffres significatifs.

**Formule.**

`largeur_ρ̇ = max ρ̇ − min ρ̇ ;  σ = max(σ₀, √(χ²min/ddl)) ;  ESS = 1/Σw² ;  χ²min = min Σ résidus² (″²)`

| Symbole | Sens |
|---|---|
| Grille | nombre de pas en ln ρ × nombre de pas en ρ̇ |
| χ² min | en secondes d'arc au carré, non divisé par σ² |

**Pas à pas, avec nos valeurs.**

1. Tableaux complets (étape : grille, largeur ρ̇, σ, ESS, χ²min) :
2. 2025 UV 3 h : étape 0 : 36×31 cases, largeur ρ̇ 0,06000 UA/j, ρ de 0,0010 à 4,9998 UA, σ 0,500″, ESS 184,8, χ²min 0,012″², 311 cases avec poids | étape 1 : 30×30 cases, largeur ρ̇ 0,04000 UA/j, ρ de 0,0034 à 0,5595 UA, σ 0,500″, ESS 366,0, χ²min 0,011″², 619 cases avec poids.
3. 2025 UV 24 h : étape 0 : 36×31 cases, largeur ρ̇ 0,06000 UA/j, ρ de 0,0010 à 4,9998 UA, σ 0,970″, ESS 1,7, χ²min 24,465″², 4 cases avec poids | étape 1 : 30×30 cases, largeur ρ̇ 0,00800 UA/j, ρ de 0,1657 à 0,2696 UA, σ 0,500″, ESS 4,8, χ²min 5,058″², 129 cases avec poids | étape 2 : 30×30 cases, largeur ρ̇ 0,00359 UA/j, ρ de 0,2096 à 0,2357 UA, σ 0,500″, ESS 40,4, χ²min 4,855″², 868 cases avec poids.
4. 2025 UQ4 3 h : étape 0 : 36×31 cases, largeur ρ̇ 0,06000 UA/j, ρ de 0,0010 à 4,9998 UA, σ 0,500″, ESS 237,1, χ²min 0,991″², 361 cases avec poids | étape 1 : 30×30 cases, largeur ρ̇ 0,04000 UA/j, ρ de 0,0043 à 0,9103 UA, σ 0,500″, ESS 453,3, χ²min 0,991″², 689 cases avec poids.
5. 2025 UQ4 24 h : étape 0 : 36×31 cases, largeur ρ̇ 0,06000 UA/j, ρ de 0,0010 à 4,9998 UA, σ 0,725″, ESS 1,0, χ²min 12,620″², 5 cases avec poids | étape 1 : 30×30 cases, largeur ρ̇ 0,00600 UA/j, ρ de 0,1657 à 0,2696 UA, σ 0,500″, ESS 8,5, χ²min 2,219″², 203 cases avec poids | étape 2 : 30×30 cases, largeur ρ̇ 0,00352 UA/j, ρ de 0,2061 à 0,2479 UA, σ 0,500″, ESS 37,5, χ²min 2,151″², 746 cases avec poids.
6. 2025 SE4 3 h : étape 0 : 36×31 cases, largeur ρ̇ 0,06000 UA/j, ρ de 0,0010 à 4,9998 UA, σ 1,412″, ESS 30,5, χ²min 31,883″², 137 cases avec poids | étape 1 : 30×30 cases, largeur ρ̇ 0,03800 UA/j, ρ de 0,0799 à 0,5595 UA, σ 1,395″, ESS 173,8, χ²min 31,148″², 636 cases avec poids.
7. 2025 SE4 24 h : étape 0 : 36×31 cases, largeur ρ̇ 0,06000 UA/j, ρ de 0,0010 à 4,9998 UA, σ 1,359″, ESS 1,0, χ²min 77,571″², 10 cases avec poids | étape 1 : 30×30 cases, largeur ρ̇ 0,00800 UA/j, ρ de 0,2114 à 0,4387 UA, σ 1,223″, ESS 19,2, χ²min 62,814″², 516 cases avec poids | étape 2 : 30×30 cases, largeur ρ̇ 0,00497 UA/j, ρ de 0,2397 à 0,4171 UA, σ 1,223″, ESS 40,7, χ²min 62,781″², 829 cases avec poids.
8. 2025 RS5 3 h : étape 0 : 36×31 cases, largeur ρ̇ 0,06000 UA/j, ρ de 0,0010 à 4,9998 UA, σ 0,500″, ESS 432,1, χ²min 0,020″², 468 cases avec poids | étape 1 : 30×30 cases, largeur ρ̇ 0,04000 UA/j, ρ de 0,0010 à 0,7137 UA, σ 0,500″, ESS 681,7, χ²min 0,020″², 736 cases avec poids.
9. 2025 RS5 24 h : étape 0 : 36×31 cases, largeur ρ̇ 0,06000 UA/j, ρ de 0,0010 à 4,9998 UA, σ 0,500″, ESS 432,1, χ²min 0,020″², 468 cases avec poids | étape 1 : 30×30 cases, largeur ρ̇ 0,04000 UA/j, ρ de 0,0010 à 0,7137 UA, σ 0,500″, ESS 681,7, χ²min 0,020″², 736 cases avec poids.
10. 2025 SW 3 h : étape 0 : 36×31 cases, largeur ρ̇ 0,06000 UA/j, ρ de 0,0010 à 4,9998 UA, σ 0,500″, ESS 356,2, χ²min 0,133″², 489 cases avec poids | étape 1 : 30×30 cases, largeur ρ̇ 0,03800 UA/j, ρ de 0,0010 à 0,9103 UA, σ 0,500″, ESS 561,5, χ²min 0,132″², 774 cases avec poids.
11. 2025 SW 24 h : étape 0 : 36×31 cases, largeur ρ̇ 0,06000 UA/j, ρ de 0,0010 à 4,9998 UA, σ 3,472″, ESS 1,0, χ²min 747,602″², 1 cases avec poids | étape 1 : 30×30 cases, largeur ρ̇ 0,00400 UA/j, ρ de 0,0302 à 0,0491 UA, σ 0,500″, ESS 1,0, χ²min 7,262″², 2 cases avec poids | étape 2 : 30×30 cases, largeur ρ̇ 0,00028 UA/j, ρ de 0,0408 à 0,0422 UA, σ 0,500″, ESS 10,5, χ²min 2,783″², 279 cases avec poids | étape 3 : 30×30 cases, largeur ρ̇ 0,00013 UA/j, ρ de 0,0408 à 0,0418 UA, σ 0,500″, ESS 31,4, χ²min 2,744″², 665 cases avec poids.
12. Lecture : la largeur en ρ̇ passe de 0,06 à 0,00359 pour 2025 UV à 24 h (÷ 16,7) et de 0,06 à 0,00013 pour 2025 SW à 24 h (÷ 461) ; σ revient à 0,5″ dès que la grille fine contient le minimum (UV 24 h : 0,97″ à l'étape 0 → 0,5″) ; ESS monte de 1,7 à 40,4 ; χ²min tombe de 24,465 à 4,855.

**Algorithme : Diagnostic de convergence de la grille (taille d'échantillon effective).** Chaque zoom doit améliorer la résolution : la grille fine voit un χ²min plus petit (le minimum n'est pas raté) et un ESS plus grand ; on s'arrête quand ESS ≥ 30.

*Pourquoi lui :* Montre la correction de l'itération 4 : la valeur de σ ne se lit que sur la grille fine (χ²min de 20 à 5·10¹¹ sur la grille grossière à 24 h selon M1).

**Données.** source : results/labo.json, écrit par pipeline/34_labo_donnees.py (le fichier lu par la page, artifacts-pages/laboratoire/labo.json, est identique : comparaison des deux JSON faite, égalité exacte). Mesures brutes : data/raw/obs_2025_UV.json, _UQ4, _SE4, _RS5, _SW (réponses du MPC, champ OBS80). ; combien : 23 lignes pour les 10 fenêtres (2 à 4 étapes) ; periode : Mesures de septembre à décembre 2025 : 2025 UV du 16/10/2025 au 24/12/2025 ; 2025 UQ4 du 20/10/2025 au 25/12/2025 ; 2025 SE4 du 21/09/2025 au 24/10/2025 ; 2025 RS5 du 13/09/2025 au 16/12/2025 ; 2025 SW du 17/09/2025 au 03/11/2025. ; nettoyage : Voir la fiche « Mesures reçues » du chapitre 2 : lire_obs80 (src/trajectoires/orbite.py:80-95) écarte les lignes de type S, s, R, r, V, v, X, x et celles dont la station n'a pas de constantes de parallaxe ; les quasi-doublons sont repérés (pipeline/34_labo_donnees.py:47-52) mais PAS retirés du calcul.

**Preuve.**

- code : `index.html:603-606 — tableEtapes : lignes et colonnes`
- code : `index.html:568-572 — extent(), largeurRd()`
- code : `pipeline/34_labo_donnees.py:96-98 — étapes exportées (sigma, ess, chi2_min arrondis)`
- test : `aucun test du tableau ; valeurs identiques à un rejeu complet (4 fenêtres)`
- sceau : Export non scellé (exploratoire) : pipeline/34_labo_donnees.py rejoue l'algorithme sans toucher aux sceaux. La méthode rejouée, corps_neuf.grille_adaptative, est gelée : sha256 de src/trajectoires/corps_neuf.py = ffe88832…53ef5f5 (registry/prereg_iter4_2026-12-09.json, tag git prereg-iter4 ; empreinte revérifiée aujourd'hui, identique). Résultats scellés voisins : tag verdict-O3-iter4 (porte synthétique), tag verdict-O1 (test à l'aveugle).
- rejouer : `make labo   (équivaut à .venv/bin/python -u pipeline/34_labo_donnees.py > results/labo.log ; nécessite data/external/de440s.bsp ; environ 6 minutes avec 5 processus, labo.log note 41 s à 358 s par objet). Rejeu partiel vérifié pour ces fiches : fenetre() de 34_labo_donnees.py relancée pour 2025 UV (3 h et 24 h), 2025 RS5 (3 h) et 2025 SW (24 h) redonne exactement les nombres du JSON (balayage, ESS, nuage ρ, meilleur point, rangs, rayons).`
- résultat : `results/labo.json › fenetres[].balayage[]`

**Hypothèses.**

- σ, ESS et χ²min de l'étape sont comparables d'une étape à l'autre.

**Limites.**

- Le χ² min est exprimé en ″², pas en χ² réduit : il faut le diviser par σ² et ddl pour juger de l'accord.
- L'étape 0 à σ = 3,472″ (2025 SW, 24 h) montre qu'une grille grossière peut mal estimer σ : c'est précisément le défaut de l'itération 3.

**Questions du jury.**

- **Pourquoi σ change-t-il d'une étape à l'autre ?** Parce que σ = max(0,5″, √(χ²min/ddl)) et que χ²min diminue quand la grille fine voit le vrai minimum. 2025 SW à 24 h : σ = 3,472″ (χ²min = 747,6) à l'étape 0 puis 0,5″ (χ²min = 2,744) à l'étape 3.
- **Un ESS de 1,0 à l'étape 0 (UV 24 h : 1,7 ; SW : 1,0) n'invalide-t-il pas le zoom ?** C'est précisément ce que le zoom adaptatif traite : à l'étape 0, 1 à 4 cases sur 1 116 portent le poids ; on zoome sur elles. La fiabilité repose sur l'ESS de la dernière étape (≥ 30).
- **Pourquoi la grille 36 × 31 puis 30 × 30 ?** Choix de l'itération 3-4 sans optimisation publiée ; la grille fine de 30 × 30 donne ≈ 900 évaluations par zoom, compromis temps-résolution.

### Pourquoi une grille plutôt qu'un MCMC ? Comparaison des itérations 2, 3, 4 et 5 (explication de fond, absente de la page actuelle)

*pour aller plus loin (complément proposé au sous-bloc « le balayage de la grille »)* · identifiant `ch3-grille-contre-mcmc-iterations-2-a-5`

**En une phrase.** Nous avons d'abord utilisé une méthode de marche aléatoire (MCMC) qui n'avait pas convergé à 3 h ; nous l'avons remplacée par une grille déterministe, corrigée trois fois ; le tournoi d'algorithmes qui a suivi ne départage pas la grille et le MCMC, donc la supériorité de la grille n'est pas prouvée.

**Ce qui est calculé.** Pour chaque itération, on mesure sur un banc de 32 cas (20 objets, 2 fenêtres, 98 cibles) la part des cibles où la vérité est dans le cœur à 50 % et dans la région à 95 % du nuage (« couverture »). Un nuage honnête donne 50 % et 95 %. Le critère préenregistré de la porte O3 est [40 ; 60] % et [88 ; 99] %.

**Formule.**

`couverture_p = (nombre de cibles de rang ≤ p) / (nombre de cibles) ;  honnête si couverture_0,5 ≈ 50 % et couverture_0,95 ≈ 95 %`

| Symbole | Sens |
|---|---|
| rang | part des tirages du nuage plus denses que la vérité (rang_noyau, ou rang_densite par plus proches voisins à l'itération 2) |
| R-hat | indicateur de non-convergence d'un MCMC : 1,00 = convergé, ≥ 1,1 = suspect |

**Pas à pas, avec nos valeurs.**

1. Tableau recalculé pour cette fiche à partir de results/*.json (cibles de rang ≤ 0,5 et ≤ 0,95, sur 98 cibles sauf mention) :
2. • Itération 2 (MCMC avec point de départ par moindres carrés, 256 chaînes × 40 pas, rang par k plus proches voisins), banc RÉEL de 20 objets (banc_resultats_it2.json) : cœur 29/98 = 29,6 %, 95 % : 83/98 = 84,7 %.
3. • Itération 3 (MCMC avec a priori explicite ρ⁻⁵, 120 pas, rang par noyau), banc réel (banc3_resultats.json) : cœur 41/98 = 41,8 %, 95 % : 90/98 = 91,8 % ; R-hat médian 1,593 à 3 h et 1,062 à 24 h. Sur banc SYNTHÉTIQUE (synth2_resultats.json) : cœur 35/98 = 35,7 %, 95 % : 90/98 = 91,8 %.
4. • Itération 3 (grille fixe grille(), σ estimé sur la grille grossière), banc synthétique (synth_grille_resultats.json) : cœur 64/98 = 65,3 %, 95 % : 87/98 = 88,8 % → porte O3 RÉFUTÉE (cœur hors de [40 ; 60]).
5. • Itération 4 (grille_adaptative), banc synthétique (synth_grille4_resultats.json) : cœur 40/98 = 40,8 %, 95 % : 92/98 = 93,9 % → porte O3 PASSÉE d'une seule cible. Banc synthétique biaisé (biais de station 0,206″) : 95 % à 24 h 82,4 % (< 85 %), 3 h 90,9 %. À l'aveugle (O1, 20 objets) : 24 h : 75 % et 71,4 % à 95 % → réfuté ; 3 h : cœur 7,7 % à J+30/60 (non corroboré).
6. • Itération 5 (grille5 : covariance par bloc station × nuit, b = 0,206″), banc synthétique biaisé (synth_biais_grille5) : cœur 49/98 = 50,0 %, 95 % : 94/98 = 95,9 % (passée, mais auto-cohérence : b simulé = b supposé). À l'aveugle (O1-bis) : 24 h 92,3 % et 91,7 % à 95 %, mais cœur 69,2 % à J+1/2 → réfuté ; rejouée sur O1 : 75 % et 71,4 %, identique à l'itération 4.
7. • Tournoi de 8 algorithmes (15 objets d'apprentissage, 50 cas par fenêtre), grille contre MCMC : 3 h, couverture à 95 % : grille 100 %, MCMC 96 % ; taille médiane de région 75 796″ contre 55 341″ ; 24 h : couverture 100 % contre 92 %, taille 187″ contre 185″ ; temps 24 s contre 16 s (3 h), 124 s contre 43 s (24 h) ; échec 0 % pour les deux. Différence de taille non significative (+0,14 en log10 [−0,03 ; +0,30] à 3 h ; +0,00 [−0,18 ; +0,28] à 24 h). La règle écrite avant le calcul désigne le MCMC.
8. • Pourquoi D-10 a quitté le MCMC : R-hat médian 1,59 à 3 h (banc réel, itération 3) et cœur à 35 % au lieu de 50 % sur le banc synthétique. Aucune de ces deux raisons n'est une couverture à 95 % : celle du MCMC (91,8 %) était déjà conforme au critère [88 ; 99].

**Algorithme : Grille adaptative avec poids de Laplace (retenue) contre MCMC de type marche aléatoire à plusieurs chaînes (itérations 2 et 3).** Le MCMC explore la distribution des orbites en marchant au hasard depuis plusieurs départs et compte combien de temps il passe à chaque endroit. La grille visite systématiquement un quadrillage des deux directions mal contraintes (ρ, ρ̇) et traite analytiquement les quatre autres. Le MCMC peut rester coincé dans une partie de la « banane » ; la grille n'a pas ce risque mais ne voit que le domaine quadrillé.

*Pourquoi lui :* Mesuré : R-hat 1,59 (non convergé) à 3 h pour le MCMC sur le banc réel ; cœur à 35 % sur le banc synthétique ; calcul déterministe, ESS lisible. Pas mesuré : un avantage de couverture ou de précision de la grille ; le tournoi donne le MCMC aussi bon, 3 fois plus rapide, et désigné par la règle.

| Alternative | Résultat | Pourquoi écartée |
|---|---|---|
| MCMC mcmc3 (itération 3) | 95 % : 91,8 % (réel et synthétique), cœur 35,7 % (synthétique), R-hat 1,59 à 3 h | non convergé à 3 h (D-10) ; au tournoi il fait aussi bien que la grille |
| Gauss + corrections différentielles + ellipse linéaire (tournoi, candidat 4) | 24 h : région 90″, couverture 96 %, 1 s (contre 124 s) ; 3 h : 34 % d'échec | échoue à 3 h ; plus simple et aussi bon à 24 h (à retenir pour la suite) |

*Référence :* MCMC : Metropolis, N. et al., Journal of Chemical Physics 21, 1087 (1953) ; R-hat : Gelman, A. et Rubin, D. B., « Inference from iterative simulation using multiple sequences », Statistical Science 7(4), 457-472 (1992) ; échantillonneur à pas de 2,38/√d (utilisé par mcmc3) : Roberts, G. O., Gelman, A. et Gilks, W. R., Annals of Applied Probability 7, 110-120 (1997).

**Données.** source : results/banc_resultats_it2.json, banc3_resultats.json, synth2_resultats.json, synth_grille_resultats.json, synth_grille4_resultats.json, synth_biais_grille4/5_resultats.json, aveugle_O1_resultats.json, aveugle_O1bis_resultats.json, tournoi_orbites.json ; combien : 98 cibles par banc (32 cas) ; 15 objets au tournoi ; 20 objets par tirage à l'aveugle ; periode : 09/12/2026 pour les verdicts ; objets découverts en septembre à novembre 2025 ; nettoyage : strates 3 h (arc ≤ 3 h) et 24 h (arc ≥ 12 h) ; banc synthétique : vérité tirée du prior (plat=True), bruit blanc de 0,5″

**Preuve.**

- code : `src/trajectoires/corps_neuf.py:46-75 (nuage), 135-210 (moindres_carres, mcmc, teste2) — itération 2 ; src/trajectoires/corps_neuf_it2.py — copie archivée`
- code : `src/trajectoires/corps_neuf.py:264-304 — mcmc3 (itération 3, a priori ρ⁻⁵, R-hat)`
- code : `src/trajectoires/corps_neuf.py:328-375 — grille() (itération 3 en grille)`
- code : `src/trajectoires/corps_neuf.py:405-473 — grille_adaptative (itération 4)`
- code : `src/trajectoires/corps_neuf5.py — grille_systematique (itération 5)`
- code : `pipeline/03 à 06, 14, 19, 18, 20 — bancs et tests à l'aveugle ; pipeline/40_tournoi_orbites.py — tournoi`
- code : `docs/decisions.md D-10, D-14, D-15, D-16, D-18`
- test : `tests/test_gel.py — le code du cœur (corps_neuf.py, orbite.py) n'a qu'une empreinte permise : le code actuel est identique à celui qui a été scellé (réussi)`
- test : `tests/test_blanchiment.py — blanchiment de l'itération 5`
- test : `tests/test_candidats.py — méthodes du tournoi`
- test : `tests/test_verdicts.py — règle de lecture des verdicts`
- sceau : O3 grille v3 : registry/verdict_O3_2026-12-09.json (tag verdict-O3) ; O3 itération 4 : registry/verdict_O3_iter4_2026-12-09.json (tag verdict-O3-iter4) ; T5a/T5b : registry/verdict_iter5_T5ab_2026-12-09.json (tag verdict-iter5-porte) ; O1 : tag verdict-O1 ; O1-bis : tag verdict-O1bis. Itération 2 et 3 (MCMC), tournoi : non scellés (exploratoires).
- rejouer : `make bancs synthetique porte4 biais aveugle aveugle-bis (longs : heures) ; make calibration (couverture et bootstrap) ; .venv/bin/python pipeline/40_tournoi_orbites.py`
- résultat : `results/banc_resultats_it2.json ; banc3_resultats.json ; synth*_resultats.json ; aveugle_O1*.json ; tournoi_orbites.json`

**Hypothèses.**

- Un banc synthétique tiré du prior teste la cohérence interne de l'algorithme (si la vérité vient du prior, le rang doit être uniforme).

**Limites.**

- Les bancs ne sont pas comparables entre eux : réel contre synthétique, avec ou sans biais de station, rang par k plus proches voisins (itération 2) contre noyau (3 à 5).
- « Itération 3 » désigne deux objets : le MCMC mcmc3 (corps_neuf.py:264) et la grille fixe grille() (corps_neuf.py:328) ; docs/rapport.md et decouvertes.md M1 désignent la grille.
- Puissance : 8 à 16 cibles par fenêtre à l'aveugle ; une méthode parfaite est rejetée dans 84 à 96 % des cas par notre règle de verdict (M15).
- Le banc synthétique est circulaire : vérités trop proches (0,04 UA contre 0,23), même modèle de forces.
- L'itération 5 est testée sur un banc qui simule exactement le biais qu'elle suppose.

**Questions du jury.**

- **La grille est-elle meilleure que le MCMC ?** Non prouvé. À 3 h le MCMC converge mal sur le banc réel (R-hat 1,59). Mais sur le tournoi (15 objets) la grille (couverture 100 % / 100 %, 24 s / 124 s) et le MCMC (96 % / 92 %, 16 s / 43 s) ne sont pas séparés statistiquement. La règle écrite avant le calcul désigne le MCMC ; le dépôt le dit : « La grille n'est ni battue ni confirmée ».
- **Le R-hat de 1,59 est-il un R-hat de Gelman-Rubin ?** Presque. Il est calculé sur log ρ entre deux moitiés de chaînes (départ gaussien contre départ sur les nœuds du balayage), avec une variance intra pondérée et un terme inter doublé : formule maison (corps_neuf.py:296-300), pas la définition standard sur chaînes individuelles. Il signale correctement une divergence entre les deux familles de départ mais n'a pas été validé contre un R-hat standard.
- **Pourquoi les itérations 4 et 5 n'ont-elles pas amélioré la couverture à l'aveugle ?** L'itération 4 est réfutée à 24 h (75 % et 71,4 %, deux objets sur neuf en cause : ρ̇ faux d'environ 3 σ). L'itération 5 donne 92,3 % et 91,7 % sur un AUTRE tirage (O1-bis), mais rejouée sur O1 elle redonne 75 % et 71,4 % : l'amélioration vient du tirage (régions deux fois plus larges, 0,7′ contre 0,3′), pas de la méthode.
- **Avez-vous réglé la grille sur les cas de test ?** En partie : la méthode a été essayée sur 2 cas synthétiques (2025 UT12, 2025 SW) avant d'être gelée (transparence de prereg_iter4), et les 20 objets du banc ont servi au réglage (débat D3, décision D-09). Les 20 objets d'O1 n'ont pas été touchés avant le verdict. Les 5 objets de la page sont 4 objets d'O1 (UV, UQ4, SE4, RS5) et 2025 SW du banc de réglage.
- **L'itération 5 est-elle justifiée ?** Seule la cohérence interne est testée (b simulé = b supposé = 0,206″) ; le b réel par station-nuit est 0,30″ en ascension droite et 0,27″ en déclinaison (audit constat 6). Le verdict O1-bis la réfute à 24 h (cœur trop large : de trop sûr à légèrement prudent).

### Graphique « Le nuage sur le ciel » (positions prédites autour de la vraie position ; centre, cercles à 50 % et 95 %, grand cercle, vérité) et « Où ces possibilités placent l'astéroïde sur le ciel »

*pour aller plus loin (sous-bloc) ; sélecteur d'horizon J+x* · identifiant `ch3-nuage-sur-le-ciel`

**En une phrase.** On fait avancer chacune des orbites possibles jusqu'à une date future et on dessine où chacune place l'astéroïde dans le ciel, autour de la position réellement mesurée à cette date (croix) : plus le nuage est étalé, moins on sait.

**Ce qui est calculé.** On intègre les 1 200 orbites du nuage jusqu'à la date de la mesure cible (vérité), on calcule la direction vue de la station qui a fait cette mesure (temps de lumière compris), on projette ces directions sur le plan tangent centré sur la vérité (projection azimutale équidistante, en minutes d'arc : Est à droite, Nord en haut) et on en garde 500 pour le dessin.

**Formule.**

`(x, y) = θ · (e₁·U, e₂·U) / ‖(e₁·U, e₂·U)‖,  θ = arccos(U·u) en minutes d'arc ;  e₁ = (−sin α, cos α, 0) (Est), e₂ = u × e₁ (Nord) ;  U = direction prédite, u = direction mesurée`

| Symbole | Sens |
|---|---|
| u | direction de la vérité (première vraie mesure après l'horizon) |
| U | direction prédite par un tirage |
| θ | distance angulaire entre U et u, en minutes d'arc (1′ = 1/60 de degré) |
| J+x | horizon : nombre de jours après la première mesure ; le premier passage après max(h, fen + 0,5 j) et avant 1,5·h + 1 j |

**Pas à pas, avec nos valeurs.**

1. 1. Cibles de 2025 UV : 3 h : J+1,66 et J+30,85 (les horizons 3 et 7 j n'ont pas de mesure dans la fenêtre acceptée) ; 24 h : mêmes deux dates.
2. 2. 2025 UV, 3 h, J+1,66 : rang 0,664, centre à 54,11′ de la vérité, rayon à 95 % 111,57′ (= 1,86°), grand cercle à 5,11′. La vérité est dans la région à 95 %, hors du cœur à 50 % ; la méthode naïve fait dix fois mieux que le centre du nuage.
3. 3. 2025 UV, 24 h, J+1,66 : rang 0,978, centre à 0,19′ (11″), rayon à 95 % 0,15′ (9″), grand cercle 1,60′ : un nuage très fin dont la vérité est HORS de la région à 95 % ; le centre fait 8 fois mieux que le grand cercle.
4. 4. Propagation : intégrateur DOP853 (Runge-Kutta de Dormand-Prince d'ordre 8 à pas adaptatif), rtol = 10⁻⁹, 11 corps gravitants (Soleil, Mercure, Vénus, Terre, Lune, Mars, Jupiter, Saturne, Uranus, Neptune, Pluton ; positions JPL DE440s) plus le terme relativiste du Soleil ; adoucissement gravitationnel EPS = 0 pendant la propagation (2 × 10⁻⁵ UA = 2 992 km seulement pendant la grille).
5. 5. Temps de lumière : radec_nuage corrige la position de v·τ avec τ = distance/c (une correction au premier ordre) puis calcule RA, Dec vus de la station de la mesure cible.
6. 6. Le cercle plein est le rayon médian des distances au centre (calculé sur les 500 points exportés) et le cercle en tirets le 95e centile (calculé sur tous les tirages) ; le centre est la moyenne normalisée des directions ; le grand cercle (carré orange) est la méthode naïve : mouvement uniforme sur un grand cercle ajusté sur la 1re et la dernière mesure de la fenêtre.
7. 7. Pour les 5 objets du labo : 3 h : 18 cibles, 16 dans la région à 95 % (88,9 %), 6 dans le cœur à 50 % (33,3 %) ; 24 h : 18 cibles, 16 dans la région à 95 % (88,9 %), 14 dans le cœur (77,8 %). Intervalles de Clopper-Pearson à 95 % : 16/18 → [65 % ; 98,6 %], 6/18 → [13 % ; 59 %], 14/18 → [52 % ; 94 %].

**Algorithme : Propagation de Monte-Carlo : intégration numérique de chaque orbite candidate (DOP853) puis projection azimutale équidistante.** Chaque orbite est un scénario possible du mouvement de l'astéroïde. On fait tourner le calcul de la gravité pour chaque scénario jusqu'à la date voulue et on regarde dans quelle direction chacun place l'astéroïde.

*Pourquoi lui :* Propager chaque orbite évite de supposer que le nuage reste gaussien : à 3 h le nuage devient une banane de plusieurs dizaines de degrés en un mois. L'ellipse linéaire (candidat 4) est 2,6 fois plus petite à 24 h mais échoue à 3 h (tournoi).

| Alternative | Résultat | Pourquoi écartée |
|---|---|---|
| Propagation linéaire de la covariance (ellipse) | région 90″, couverture 96 % à 24 h ; 34 % d'échec à 3 h | échoue à 3 h |
| Grand cercle (méthode naïve) | erreur médiane 1 358″ contre 12 471″ (MCMC) à 3 h | aucune région annoncée ; sert de référence |

*Référence :* Intégrateur : Dormand, J. R. et Prince, P. J., « A family of embedded Runge-Kutta formulae », Journal of Computational and Applied Mathematics 6, 19-26 (1980) (DOP853 : Hairer, Nørsett et Wanner, « Solving Ordinary Differential Equations I », Springer, 1993) ; éphémérides : Park, R. S. et al., « The JPL Planetary and Lunar Ephemerides DE440 and DE441 », The Astronomical Journal 161, 105 (2021).

**Données.** source : results/labo.json, écrit par pipeline/34_labo_donnees.py (le fichier lu par la page, artifacts-pages/laboratoire/labo.json, est identique : comparaison des deux JSON faite, égalité exacte). Mesures brutes : data/raw/obs_2025_UV.json, _UQ4, _SE4, _RS5, _SW (réponses du MPC, champ OBS80). (champ cibles[] : pts, centre, grand_cercle, rang, rayon95_arcmin, err_centre_arcmin, err_grand_cercle_arcmin) ; combien : 36 cibles pour les 5 objets (18 à 3 h, 18 à 24 h) ; 500 points par cible ; periode : Mesures de septembre à décembre 2025 : 2025 UV du 16/10/2025 au 24/12/2025 ; 2025 UQ4 du 20/10/2025 au 25/12/2025 ; 2025 SE4 du 21/09/2025 au 24/10/2025 ; 2025 RS5 du 13/09/2025 au 16/12/2025 ; 2025 SW du 17/09/2025 au 03/11/2025. ; nettoyage : vérité = 1re mesure gardée au-delà de l'horizon (règle de cibles_aveugle.json) ; la mesure vérité peut venir d'une station absente de la nuit d'ajustement

**Preuve.**

- code : `pipeline/34_labo_donnees.py:108-114 — plan_tangent : projection`
- code : `pipeline/34_labo_donnees.py:130-149 — choix des cibles, propagation, rang, rayon, erreurs, 500 points`
- code : `src/trajectoires/corps_neuf.py:35-40 — radec_nuage : temps de lumière`
- code : `src/trajectoires/orbite.py:42-58 — rhs : forces ; 140-155 — integre (DOP853)`
- code : `src/trajectoires/corps_neuf.py:224-230 — grand_cercle`
- code : `index.html:647-702 — drawCiel et vueCiel`
- code : `configs/cibles_aveugle.json — règle des cibles`
- test : `tests/test_rang.py::test_rang_uniforme — calibration du rang (réussi)`
- test : `aucun test de plan_tangent ni de la propagation : le moteur est validé par Apophis (1,08″ médian sur 3 511 mesures cachées, exploratoire)`
- test : `rejeu : rangs, rayons et erreurs de centre identiques à labo.json pour 4 fenêtres`
- sceau : Export non scellé (exploratoire) : pipeline/34_labo_donnees.py rejoue l'algorithme sans toucher aux sceaux. La méthode rejouée, corps_neuf.grille_adaptative, est gelée : sha256 de src/trajectoires/corps_neuf.py = ffe88832…53ef5f5 (registry/prereg_iter4_2026-12-09.json, tag git prereg-iter4 ; empreinte revérifiée aujourd'hui, identique). Résultats scellés voisins : tag verdict-O3-iter4 (porte synthétique), tag verdict-O1 (test à l'aveugle).
- rejouer : `make labo   (équivaut à .venv/bin/python -u pipeline/34_labo_donnees.py > results/labo.log ; nécessite data/external/de440s.bsp ; environ 6 minutes avec 5 processus, labo.log note 41 s à 358 s par objet). Rejeu partiel vérifié pour ces fiches : fenetre() de 34_labo_donnees.py relancée pour 2025 UV (3 h et 24 h), 2025 RS5 (3 h) et 2025 SW (24 h) redonne exactement les nombres du JSON (balayage, ESS, nuage ρ, meilleur point, rangs, rayons).`
- résultat : `results/labo.json › fenetres[].cibles[]`

**Hypothèses.**

- La vérité est une mesure du MPC (avec son erreur de station, ≈ 0,3″ à 0,5″) : négligeable devant les rayons à 50 % de ≥ 0,02′ (1,2″) à 24 h, mais pas toujours négligeable pour le plus petit (2025 SW, J+1,51 : r95 = 0,05′ = 3″).
- Dans environ 28 % des cibles, la station de la vérité est déjà dans la nuit d'ajustement : l'erreur systématique est partagée (docs/problematique.md §3 ; T3 mesure un écart de 1,3 à 3,9 points de couverture).

**Limites.**

- Dans le labo, la propagation se fait avec EPS = 0 alors que les tests à l'aveugle O1 propagent avec EPS = 2 × 10⁻⁵ UA (corps_neuf.py:9, actif à l'import) : effet non mesuré.
- Les 500 points affichés ne sont pas les 1 200 : le rang JSON vient de tous les tirages ; un recalcul 2D sur les 500 points redonne 0,668 pour 0,664, mais peut s'écarter de ±0,1 selon la cible.
- Le cercle à 95 % est un rayon autour du centre ; la région à 95 % du rang est une région de densité : les deux peuvent se contredire (2 cas sur 36, voir fiche d'honnêteté).
- 5 objets, 36 cibles : aucune conclusion statistique.

**Questions du jury.**

- **À 24 h le centre du nuage est 8 fois plus proche de la vérité que le grand cercle mais la vérité est hors de la région à 95 % : est-ce un échec ?** Oui, pour la calibration : un nuage de 9″ de rayon dont la vérité est à 11″ est trop sûr de lui (rang 0,978). C'est exactement le mode d'échec de 2025 UV à l'aveugle : ρ est juste, ρ̇ est faux d'environ 3 σ (M8). Le centre reste bien meilleur que le grand cercle (0,19′ contre 1,6′) ; le défaut est dans la largeur annoncée, pas dans le centre.
- **La vérité est-elle la vraie position ?** C'est la première mesure du MPC après l'horizon, bruitée (≈ 0,3″ à 0,5″, avec l'erreur systématique de sa station). Pour des rayons de 3″ (2025 SW J+1,51) ce bruit n'est plus négligeable ; le dépôt ne retire pas l'erreur de la vérité sur l'affichage (les tests du tournoi montrent qu'elle ne change aucun rang).
- **Avez-vous retenu les cibles les plus favorables ?** La règle est mécanique et écrite dans cibles_aveugle.json (J+1, 3, 7, 30 ; premier passage après max(h, fen + 0,5 j) et avant 1,5 h + 1 j). Aucune cible n'est choisie à la main ; en revanche, les objets qui n'ont pas de mesure dans cette fenêtre n'ont pas de cible : 2025 UV n'en a que 2 par fenêtre.
- **Pourquoi montrer 500 points et pas 1 200 ?** Pour la taille du fichier (661 Ko pour labo.json) ; configs/labo.json : echantillon_ciel = 500, graine_ciel = 1. Les rayons à 95 % et les rangs sont calculés sur la totalité.
- **La propagation à 30 jours est-elle fiable ?** Sur 30 jours, l'erreur numérique d'intégration est négligeable devant l'incertitude de la fibre (rtol 10⁻⁹ ; l'erreur de l'intégrateur n'est pas négligeable sur plusieurs années : 1,2 km en 2021 pour rtol 10⁻¹¹ contre 10⁻¹³, M16). Les rencontres proches de la Terre ou de la Lune sont adoucies par EPS pendant la grille.

### Tuile « Rang de la vérité » (ex. 0,66 · dans la région à 95 % ; 0 : centre du nuage, 1 : bord)

*tuile (sous le graphique du nuage sur le ciel)* · identifiant `ch3-tuile-rang-de-la-verite`

**En une phrase.** Un nombre entre 0 et 1 qui dit où tombe la vraie position par rapport au nuage : près de 0 si elle est au cœur, près de 1 si elle est à la périphérie, comme le classement d'un point selon sa densité parmi les points du nuage.

**Ce qui est calculé.** On estime la densité du nuage en chaque tirage et à la position de la vérité avec un noyau gaussien ; le rang est la fraction des tirages plus denses que la vérité. Un rang de 0,5 veut dire : la vérité est aussi « centrale » que la médiane des tirages.

**Formule.**

`rang = (1/n) · #{ i : d̂(Uᵢ) > d̂(u) } ;  d̂(x) = (1/n) Σⱼ exp(−‖x − Uⱼ‖² / (2h²)) ;  h = max(1,06 · σ_d · n^(−0,2) ; 10⁻⁹) ;  σ_d = écart type des distances ‖Uⱼ − c‖, c = moyenne normalisée des tirages`

| Symbole | Sens |
|---|---|
| U | les n tirages, directions unitaires vues du ciel (n ≤ 1 200) |
| u | direction de la vérité |
| d̂ | densité estimée par noyau gaussien ; pour les tirages elle exclut le point lui-même |
| h | largeur du noyau |

**Pas à pas, avec nos valeurs.**

1. 1. 2025 UV, 3 h, J+1,66 : rang = 0,664 → rang ≤ 0,5 ? non ; ≤ 0,95 ? oui → texte « dans la région à 95 %, hors du cœur ».
2. 2. 2025 UV, 24 h, J+1,66 : rang 0,978 > 0,95 → « hors de la région à 95 % » ; J+30,85 : 0,994.
3. 3. Les 36 rangs des 5 objets (triés, 3 h) : 0,181 ; 0,309 ; 0,373 ; 0,395 ; 0,468 ; 0,472 ; 0,643 ; 0,664 ; 0,701 ; 0,815 ; 0,832 ; 0,879 ; 0,89 ; 0,902 ; 0,923 ; 0,934 ; 0,968 ; 0,975. (24 h) : 0,007 ; 0,072 ; 0,077 ; 0,08 ; 0,083 ; 0,083 ; 0,104 ; 0,13 ; 0,147 ; 0,218 ; 0,235 ; 0,287 ; 0,305 ; 0,463 ; 0,531 ; 0,887 ; 0,978 ; 0,994.
4. 4. Recalcul indépendant pour cette fiche en deux dimensions sur les 500 points exportés (même formule, plan tangent) : 2025 UV 3 h J+1,66 : 0,668 contre 0,664 ; 24 h J+1,66 : 0,972 contre 0,978 ; 2025 SE4 3 h J+1,93 : 0,98 contre 0,975 ; 2025 UQ4 24 h J+1,74 : 0,242 contre 0,305. Le rang est un estimateur bruité : un écart de ±0,1 est possible selon l'échantillon.
5. 5. Les rangs de la même fenêtre calculés dans le test à l'aveugle O1 (autre graine, EPS = 2 × 10⁻⁵ pendant la propagation) : 2025 UV 24 h : 0,988 et 0,998 (page : 0,978 et 0,994) ; 2025 UQ4 24 h J+1,74 : 0,407 (page : 0,305).
6. 6. Calibration : si la vérité vient de la même loi que le nuage, le rang est uniforme sur [0 ; 1] (transformation intégrale de probabilité). Vérifié par pipeline/00_thermometre_rang.py, rejoué aujourd'hui (300 tirages par cas) : nuage gaussien d'1′ : part ≤ 0,5 = 0,43, ≤ 0,95 = 0,95 ; « banane » de 1° : 0,53 et 0,95 ; nuage de 30° : 0,50 et 0,94 ; et par tests/test_rang.py (200 tirages, bornes [0,38 ; 0,62] et [0,89 ; 0,99]), réussi.

**Algorithme : Rang par densité de noyau gaussien (région de plus haute densité, HDR), isotrope sur la sphère.** Au lieu de demander « à quelle distance du centre est la vérité ? », on demande « parmi les tirages, quelle part est dans une zone plus dense que la vérité ? ». Cela marche pour des nuages courbés (bananes) où la distance au centre trompe.

*Pourquoi lui :* Le rang par k plus proches voisins de l'itération 2 était moins juste sur les nuages courbés ; D-03 choisit le noyau sur la sphère. Le thermomètre est uniforme sur 3 géométries (gaussien, banane, large).

| Alternative | Résultat | Pourquoi écartée |
|---|---|---|
| Rang par k plus proches voisins (rang_densite, k = 10) | itération 2 : couverture à 95 % de 84,7 % | moins juste sur nuages courbés (D-03) |
| Distance de Mahalanobis locale | non implémentée ; audit priorité 1 | à faire : le noyau isotrope ne voit pas l'excès de confiance dans le petit axe d'un nuage allongé (M12) |

*Référence :* Régions de plus haute densité : Hyndman, R. J., « Computing and graphing highest density regions », The American Statistician 50(2), 120-126 (1996) ; noyau et largeur de bande : Silverman, B. W., « Density Estimation for Statistics and Data Analysis », Chapman & Hall (1986) ; Scott, D. W., « Multivariate Density Estimation », Wiley (1992).

**Données.** source : results/labo.json, écrit par pipeline/34_labo_donnees.py (le fichier lu par la page, artifacts-pages/laboratoire/labo.json, est identique : comparaison des deux JSON faite, égalité exacte). Mesures brutes : data/raw/obs_2025_UV.json, _UQ4, _SE4, _RS5, _SW (réponses du MPC, champ OBS80). (champ cibles[].rang) ; combien : 36 cibles ; periode : Mesures de septembre à décembre 2025 : 2025 UV du 16/10/2025 au 24/12/2025 ; 2025 UQ4 du 20/10/2025 au 25/12/2025 ; 2025 SE4 du 21/09/2025 au 24/10/2025 ; 2025 RS5 du 13/09/2025 au 16/12/2025 ; 2025 SW du 17/09/2025 au 03/11/2025. ; nettoyage : Voir la fiche « Mesures reçues » du chapitre 2 : lire_obs80 (src/trajectoires/orbite.py:80-95) écarte les lignes de type S, s, R, r, V, v, X, x et celles dont la station n'a pas de constantes de parallaxe ; les quasi-doublons sont repérés (pipeline/34_labo_donnees.py:47-52) mais PAS retirés du calcul.

**Preuve.**

- code : `src/trajectoires/corps_neuf.py:214-222 — rang_noyau`
- code : `tests/test_rang.py — thermomètre`
- code : `pipeline/00_thermometre_rang.py — 3 géométries`
- code : `pipeline/audit/rang.py et results/audit_rang.log — angle mort (M12)`
- code : `index.html:668-702 — vueCiel : in50 = rang ≤ 0,5, in95 = rang ≤ 0,95`
- test : `tests/test_rang.py::test_rang_uniforme — rang uniforme pour une vérité tirée du nuage : part ≤ 0,5 dans [0,38 ; 0,62] et part ≤ 0,95 dans [0,89 ; 0,99] (réussi aujourd'hui)`
- sceau : le calcul du rang appartient à corps_neuf.py, gelé (sha256 ffe88832…, tag prereg-iter4) ; le thermomètre n'est pas scellé
- rejouer : `.venv/bin/python -m pytest tests/test_rang.py ; .venv/bin/python pipeline/00_thermometre_rang.py (≈ 90 s)`
- résultat : `console (00_thermometre_rang) ; results/audit_rang.log`

**Hypothèses.**

- La vérité et les tirages sont exchangeables si la méthode est calibrée : c'est l'hypothèse testée, pas une donnée.
- Le noyau isotrope est adapté à la forme du nuage : faux pour un nuage allongé de 100:1 (M12).

**Limites.**

- Angle mort : un nuage allongé 100 fois plus que large, une vérité 10 fois plus dispersée dans le petit axe, couverture à 95 % affichée 93 % au lieu de 25 % (results/audit_rang.log) : toutes nos couvertures peuvent être des bornes hautes.
- La largeur de bande h n'est pas celle de la règle de Scott annoncée dans la docstring : elle suit 1,06 σ_d n⁻⁰ᐟ² avec σ_d l'écart type des distances au centre, ≈ 55 % de la valeur de Scott en dimension 2 (σ n⁻¹ᐟ⁶) pour un nuage rond de 1 200 points : non optimisée.
- Le glossaire de la page écrit « plus de 1 en dehors » : le rang est dans [0 ; 1] par construction, jamais supérieur à 1.

**Questions du jury.**

- **Que veut dire « rang 0,66 » : 66 % de probabilité que ce soit la vraie position ?** Non. Cela veut dire que 66 % des tirages du nuage sont plus denses que la position de la vérité, donc la vérité est dans la queue du nuage, dans la région à 95 % mais hors du cœur à 50 %. Ce n'est pas une probabilité d'être la bonne position.
- **Le rang est-il calibré ?** Si la vérité est tirée de la même loi que le nuage, le rang est uniforme : testé sur trois géométries (0,43 / 0,95, 0,53 / 0,95, 0,50 / 0,94 pour les parts ≤ 0,5 et ≤ 0,95) et par test_rang.py. En revanche, sur un nuage allongé 100:1, il ne détecte pas un excès de confiance dans le petit axe (93 % affiché au lieu de 25 % pour une vérité 10 fois plus dispersée).
- **Pourquoi la page affiche-t-elle 3 chiffres alors que l'estimateur est bruité à ±0,1 ?** Précision d'affichage : le JSON arrondit à 3 décimales. Le recalcul à partir de 500 points sur 2025 UQ4 24 h donne 0,242 pour 0,305 ; le bruit de l'estimateur dépend du nombre de tirages et de la largeur du noyau.
- **Pourquoi le rang n'est-il pas plus grand que 1 comme le dit le glossaire ?** Par construction il compte une fraction de tirages : il est dans [0 ; 1]. Un rang de 1 veut dire que tous les tirages sont plus denses que la vérité : elle est dans la zone la moins dense, à l'extérieur du nuage. « Plus de 1 » n'existe pas : divergence du glossaire.

### Tuile « Rayon de la région à 95 % » (ex. 1,86° ; cœur à 50 % : 47,4′ calculé sur les tirages)

*tuile (sous le graphique du nuage sur le ciel) ; cercle en tirets du graphique* · identifiant `ch3-tuile-rayon-region-95`

**En une phrase.** La taille du nuage sur le ciel : un cercle autour de son centre qui contient 95 tirages sur 100 ; plus il est grand, moins on sait où chercher l'astéroïde.

**Ce qui est calculé.** Pour chaque tirage, on calcule l'angle entre sa direction prédite et le centre du nuage (moyenne normalisée des directions). Le rayon à 95 % est le 95e centile de ces angles, calculé sur tous les tirages ; le rayon du cœur à 50 % est la médiane, calculée par la page sur les 500 points affichés.

**Formule.**

`r₉₅ = percentile₉₅ ( arccos(Uᵢ · c) ) en minutes d'arc ;  r₅₀ = médiane de la distance au centre (500 points exportés) ;  c = Σ Uᵢ / ‖Σ Uᵢ‖`

| Symbole | Sens |
|---|---|
| Uᵢ | direction prédite par le tirage i |
| c | centre du nuage |

**Pas à pas, avec nos valeurs.**

1. 1. 2025 UV, 3 h, J+1,66 : r₉₅ = 111,57′ = 1,859° ; r₅₀ = 47,40′ (médiane des 500 distances au centre) ; avec les unités de la page : « 1,86° » et « 47,4′ ».
2. 2. Aire : un cercle de 111,6′ de rayon couvre π × 111,6² = 39 105 minutes d'arc carrées = 10,9 degrés carrés, soit 0,026 % du ciel (41 253 degrés carrés).
3. 3. 2025 UV, 3 h, J+30,85 : r₉₅ = 6 595,65′ = 109,9° : un cercle de 110° de rayon couvre (1 − cos 110°)/2 = 67 % de la sphère : la région à 95 % ne dit plus rien.
4. 4. 2025 UV, 24 h : J+1,66 : r₉₅ = 0,15′ = 9″ ; J+30,85 : 53,49′.
5. 5. Rayons à 95 % de l'ensemble des 36 cibles : de 0,05′ (2025 SW, 24 h, J+1,51) à 10 717′ (2025 RS5, 24 h, J+1,94 : 178,6°). À J+30 environ en 3 h : de 975′ (2025 SE4, 16°) à 9 535′ (2025 RS5, 159°).

**Algorithme : Centile des distances angulaires au centre du nuage.** Mesure l'étalement du nuage par un seul nombre, le rayon d'un disque centré qui contient 95 % des tirages.

*Pourquoi lui :* Simple à lire ; il est proche de la définition « rayon à 95 % » du dépôt (rayon95_arcmin). Mais il suppose un nuage rond : pour une banane ou une ellipse très allongée, le disque englobe des zones vides.

| Alternative | Résultat | Pourquoi écartée |
|---|---|---|
| Ellipse de covariance à 95 % (d² ≤ 5,991) | région 90″ à 24 h (candidat 4 du tournoi), couverture 96 % | échoue à 3 h ; assez bonne à 24 h |
| Région de densité (rang ≤ 0,95) | c'est la définition utilisée pour la couverture | pas un rayon : pas affichable en un nombre |

**Données.** source : results/labo.json, écrit par pipeline/34_labo_donnees.py (le fichier lu par la page, artifacts-pages/laboratoire/labo.json, est identique : comparaison des deux JSON faite, égalité exacte). Mesures brutes : data/raw/obs_2025_UV.json, _UQ4, _SE4, _RS5, _SW (réponses du MPC, champ OBS80). (champ cibles[].rayon95_arcmin et pts) ; combien : 36 cibles ; periode : Mesures de septembre à décembre 2025 : 2025 UV du 16/10/2025 au 24/12/2025 ; 2025 UQ4 du 20/10/2025 au 25/12/2025 ; 2025 SE4 du 21/09/2025 au 24/10/2025 ; 2025 RS5 du 13/09/2025 au 16/12/2025 ; 2025 SW du 17/09/2025 au 03/11/2025. ; nettoyage : Voir la fiche « Mesures reçues » du chapitre 2 : lire_obs80 (src/trajectoires/orbite.py:80-95) écarte les lignes de type S, s, R, r, V, v, X, x et celles dont la station n'a pas de constantes de parallaxe ; les quasi-doublons sont repérés (pipeline/34_labo_donnees.py:47-52) mais PAS retirés du calcul.

**Preuve.**

- code : `pipeline/34_labo_donnees.py:140-145 — ray = angle au centre ; rayon95 = percentile 95`
- code : `index.html:668-702 — vueCiel : r50 = quant(ds, 0,5) sur les 500 points, am() convertit ′ ↔ °`
- test : `aucun test ; rejeu identique pour 4 fenêtres`
- sceau : Export non scellé (exploratoire) : pipeline/34_labo_donnees.py rejoue l'algorithme sans toucher aux sceaux. La méthode rejouée, corps_neuf.grille_adaptative, est gelée : sha256 de src/trajectoires/corps_neuf.py = ffe88832…53ef5f5 (registry/prereg_iter4_2026-12-09.json, tag git prereg-iter4 ; empreinte revérifiée aujourd'hui, identique). Résultats scellés voisins : tag verdict-O3-iter4 (porte synthétique), tag verdict-O1 (test à l'aveugle).
- rejouer : `make labo   (équivaut à .venv/bin/python -u pipeline/34_labo_donnees.py > results/labo.log ; nécessite data/external/de440s.bsp ; environ 6 minutes avec 5 processus, labo.log note 41 s à 358 s par objet). Rejeu partiel vérifié pour ces fiches : fenetre() de 34_labo_donnees.py relancée pour 2025 UV (3 h et 24 h), 2025 RS5 (3 h) et 2025 SW (24 h) redonne exactement les nombres du JSON (balayage, ESS, nuage ρ, meilleur point, rangs, rayons).`
- résultat : `results/labo.json › cibles[].rayon95_arcmin`

**Hypothèses.**

- Le nuage est approximativement rond autour du centre : faux à 3 h (banane).

**Limites.**

- r₅₀ vient de 500 points affichés et r₉₅ de tous les tirages : deux échantillons différents.
- À 3 h, un rayon de 100° couvre plus de la moitié du ciel : « couverture à 95 % » devient trivial (docs/problematique.md §3).

**Questions du jury.**

- **Pourquoi un rayon à 95 % de 110° est-il non informatif ?** Parce qu'il couvre 67 % de la sphère : n'importe quelle position y tombe presque sûrement. La couverture de 100 % à 3 h à J+30 n'a donc pas de valeur de test (audit constat 2) ; le verdict O1 la déclare « non informative ».
- **Le rayon à 95 % est-il comparable à une erreur de prédiction ?** C'est une estimation de l'incertitude annoncée. La comparaison honnête est la couverture (la vérité tombe-t-elle dedans 95 fois sur 100 ?) : 88,9 % sur les 36 cibles du labo, avec un intervalle de 65 % à 98,6 % pour 16/18.
- **Pourquoi un cercle et non une ellipse ?** Choix de présentation et de la définition du dépôt (rayon95_arcmin). L'ellipse linéaire a une couverture inférieure à 3 h ; la région de densité du rang est une définition plus fidèle mais non circulaire.

### Tuile « Erreur du centre du nuage » (ex. 54,1′ ; « le grand cercle fait aussi bien ici »)

*tuile (sous le graphique du nuage sur le ciel) ; losange noir du graphique* · identifiant `ch3-tuile-erreur-du-centre`

**En une phrase.** Si on ne devait donner qu'un point comme prédiction, le centre du nuage : cette tuile dit de combien il se trompe, en minutes d'arc.

**Ce qui est calculé.** On calcule le centre du nuage (moyenne des directions prédites, normalisée) et l'angle entre ce centre et la vérité. Le texte compare cette erreur à celle du grand cercle.

**Formule.**

`err_centre = arccos(c · u) en minutes d'arc, c = Σ Uᵢ / ‖Σ Uᵢ‖ ;  texte : si err_gc > err_centre « le nuage fait mieux », sinon « le grand cercle fait aussi bien ici »`

| Symbole | Sens |
|---|---|
| c | centre du nuage |
| u | direction de la vérité |

**Pas à pas, avec nos valeurs.**

1. 1. 2025 UV, 3 h, J+1,66 : err_centre = 54,11′ (0,90°) ; err_gc = 5,11′ → eg < ec → la page écrit « le grand cercle fait aussi bien ici » (en réalité 10,6 fois mieux).
2. 2. 2025 UV, 24 h, J+1,66 : err_centre = 0,19′ = 11,4″ ; err_gc = 1,60′ → « le nuage fait mieux que le grand cercle » (8,4 fois).
3. 3. Résumé sur les 36 cibles du labo : à 3 h le centre du nuage bat le grand cercle dans 1 cas sur 18 ; à 24 h dans 14 cas sur 18. À l'aveugle (O1, 20 objets) : 24 % à 3 h (156,9′ contre 34,9′ en médiane) et 100 % à 24 h (0,64′ contre 18,6′) ; O1-bis : 21,6 % et 97,7 %.
4. 4. Pourquoi le centre échoue à 3 h : le nuage est courbé ; la moyenne des directions tombe à l'intérieur de la courbure, là où l'objet ne peut pas être.

**Algorithme : Moyenne directionnelle normalisée (centre de gravité sur la sphère).** Additionne les directions prédites et normalise : c'est le point « moyen » du nuage sur le ciel.

*Pourquoi lui :* Simple ; à 24 h il est aussi bon que n'importe quelle méthode d'orbite (centres ex æquo, tournoi). À 3 h il est inférieur à prendre le meilleur point de la grille (÷ 4,7).

| Alternative | Résultat | Pourquoi écartée |
|---|---|---|
| Meilleur point de la grille (mode) | 2 786″ contre 13 001″ de médiane à 3 h (tournoi, tous horizons) | non affiché comme prédiction dans cette tuile ; utilisé dans le tournoi |
| Grand cercle | 1 358″ de médiane à 3 h contre 12 471″ (MCMC) et 13 001″ (grille) | référence naïve |

**Données.** source : results/labo.json, écrit par pipeline/34_labo_donnees.py (le fichier lu par la page, artifacts-pages/laboratoire/labo.json, est identique : comparaison des deux JSON faite, égalité exacte). Mesures brutes : data/raw/obs_2025_UV.json, _UQ4, _SE4, _RS5, _SW (réponses du MPC, champ OBS80). (cibles[].err_centre_arcmin) ; combien : 36 cibles ; periode : Mesures de septembre à décembre 2025 : 2025 UV du 16/10/2025 au 24/12/2025 ; 2025 UQ4 du 20/10/2025 au 25/12/2025 ; 2025 SE4 du 21/09/2025 au 24/10/2025 ; 2025 RS5 du 13/09/2025 au 16/12/2025 ; 2025 SW du 17/09/2025 au 03/11/2025. ; nettoyage : Voir la fiche « Mesures reçues » du chapitre 2 : lire_obs80 (src/trajectoires/orbite.py:80-95) écarte les lignes de type S, s, R, r, V, v, X, x et celles dont la station n'a pas de constantes de parallaxe ; les quasi-doublons sont repérés (pipeline/34_labo_donnees.py:47-52) mais PAS retirés du calcul.

**Preuve.**

- code : `pipeline/34_labo_donnees.py:140-144 — cm, err(cm)`
- code : `index.html:668-702 — vueCiel : tuile et phrase « le nuage fait mieux… »`
- code : `src/trajectoires/corps_neuf.py:224-230 — grand_cercle`
- code : `registry/verdict_O1_2026-12-09.json et verdict_O1bis — centre_meilleur_que_grand_cercle : 0,244 (3 h O1), 1,0 (24 h O1) ; 0,977 (24 h O1-bis)`
- test : `aucun test du centre ; verdicts O1/O1-bis scellés`
- sceau : Export non scellé (exploratoire) : pipeline/34_labo_donnees.py rejoue l'algorithme sans toucher aux sceaux. La méthode rejouée, corps_neuf.grille_adaptative, est gelée : sha256 de src/trajectoires/corps_neuf.py = ffe88832…53ef5f5 (registry/prereg_iter4_2026-12-09.json, tag git prereg-iter4 ; empreinte revérifiée aujourd'hui, identique). Résultats scellés voisins : tag verdict-O3-iter4 (porte synthétique), tag verdict-O1 (test à l'aveugle). Résultats à l'aveugle : tag verdict-O1 et verdict-O1bis.
- rejouer : `make labo   (équivaut à .venv/bin/python -u pipeline/34_labo_donnees.py > results/labo.log ; nécessite data/external/de440s.bsp ; environ 6 minutes avec 5 processus, labo.log note 41 s à 358 s par objet). Rejeu partiel vérifié pour ces fiches : fenetre() de 34_labo_donnees.py relancée pour 2025 UV (3 h et 24 h), 2025 RS5 (3 h) et 2025 SW (24 h) redonne exactement les nombres du JSON (balayage, ESS, nuage ρ, meilleur point, rangs, rayons).`
- résultat : `results/labo.json ; results/aveugle_O1_resultats.json`

**Hypothèses.**

- Le centre moyen est un bon estimateur ponctuel quand le nuage est étroit et symétrique.

**Limites.**

- Le texte « fait aussi bien ici » est trop doux quand le grand cercle est 10 fois meilleur.
- 5 objets seulement ; les comparaisons à l'aveugle portent sur 24 à 25 cibles.

**Questions du jury.**

- **Pourquoi publier un centre qui bat rarement la méthode naïve à 3 h ?** Parce que le résultat est publié : à 3 h il faut donner la région, pas un point (rapport §7). Le centre n'est utile qu'à 24 h où il gagne 100 % (O1) et 97,7 % (O1-bis) des cibles.
- **L'erreur de 54,1′ est-elle grande ou petite ?** 0,9° : près de deux fois la largeur de la Lune. Dans ce cas le grand cercle fait 5,1′ (0,085°) : 10 fois mieux.
- **Votre comparaison au grand cercle est-elle équitable ?** Partiellement : le grand cercle n'utilise que la 1re et la dernière mesure et un mouvement uniforme sur un grand cercle ; il est très bon sur quelques jours quand l'objet est loin et lent, très mauvais à 30 jours à 24 h (479′ contre 78′ pour 2025 UV). C'est une référence naïve, pas un adversaire optimisé.

### Tuile « Erreur du grand cercle » (ex. 5,11′ · 500 tirages dans le nuage) et carré orange « grand cercle (méthode naïve) »

*tuile (sous le graphique du nuage sur le ciel)* · identifiant `ch3-tuile-erreur-grand-cercle`

**En une phrase.** La méthode la plus simple possible, prolonger le mouvement observé sans chercher la distance, donne un point de comparaison : si le nuage ne la bat pas, il n'apporte pas grand-chose.

**Ce qui est calculé.** Avec la première et la dernière mesure de la fenêtre, on suppose que l'astéroïde tourne autour du ciel à vitesse angulaire constante sur le grand cercle qui les relie. On calcule sa position à la date de la cible et l'angle avec la vérité.

**Formule.**

`a, b = directions de la 1re et de la dernière mesure ;  axe = a × b / ‖a × b‖ ;  ω = arccos(a·b) / (t_b − t_a) ;  pos(t) = cos(ω(t − t_a)) · a + sin(ω(t − t_a)) · (axe × a) ;  err_gc = arccos(pos · u)`

| Symbole | Sens |
|---|---|
| ω | vitesse angulaire moyenne entre la 1re et la dernière mesure (rad/jour) |
| u | direction de la vérité |

**Pas à pas, avec nos valeurs.**

1. 1. 2025 UV, 3 h : la première et la dernière mesure sont séparées de 0,88 h ; le grand cercle prolongé à J+1,66 donne une erreur de 5,11′ ; à J+30,85 : 386,96′ (6,4°).
2. 2. 2025 UV, 24 h : J+1,66 : 1,60′ ; J+30,85 : 479,04′ (8°).
3. 3. Le mouvement réel d'un astéroïde proche de la Terre n'est pas sur un grand cercle : la parallaxe due au déplacement de l'observateur (la Terre tourne et orbite) courbe la trace. À 30 jours le grand cercle se trompe de degrés.

**Algorithme : Extrapolation sur un grand cercle à vitesse angulaire constante (base de comparaison).** Prolonge le mouvement observé en ligne droite sur la sphère du ciel : comme le « trait de vitesse » d'un ballon.

*Pourquoi lui :* Base naïve exigée par le protocole : « un modèle utile doit au moins battre le modèle le plus bête ». À 24 h le centre du nuage la bat dans 100 % des cibles (O1) ; à 3 h il la bat dans 24 %.

| Alternative | Résultat | Pourquoi écartée |
|---|---|---|
| Extrapolation linéaire de α et δ | 2 034″ de médiane à 3 h (contre 1 358″ pour le grand cercle) | un peu moins bonne (tournoi candidat 1) |

**Données.** source : results/labo.json, écrit par pipeline/34_labo_donnees.py (le fichier lu par la page, artifacts-pages/laboratoire/labo.json, est identique : comparaison des deux JSON faite, égalité exacte). Mesures brutes : data/raw/obs_2025_UV.json, _UQ4, _SE4, _RS5, _SW (réponses du MPC, champ OBS80). (cibles[].err_grand_cercle_arcmin, grand_cercle) ; combien : 36 cibles ; periode : Mesures de septembre à décembre 2025 : 2025 UV du 16/10/2025 au 24/12/2025 ; 2025 UQ4 du 20/10/2025 au 25/12/2025 ; 2025 SE4 du 21/09/2025 au 24/10/2025 ; 2025 RS5 du 13/09/2025 au 16/12/2025 ; 2025 SW du 17/09/2025 au 03/11/2025. ; nettoyage : Voir la fiche « Mesures reçues » du chapitre 2 : lire_obs80 (src/trajectoires/orbite.py:80-95) écarte les lignes de type S, s, R, r, V, v, X, x et celles dont la station n'a pas de constantes de parallaxe ; les quasi-doublons sont repérés (pipeline/34_labo_donnees.py:47-52) mais PAS retirés du calcul.

**Preuve.**

- code : `src/trajectoires/corps_neuf.py:224-230 — grand_cercle`
- code : `pipeline/34_labo_donnees.py:142-149 — err_grand_cercle_arcmin et position tangente`
- code : `index.html:647-666 — drawCiel : carré orange et étiquette « grand cercle »`
- test : `aucun test du grand cercle ; résultats à l'aveugle scellés (verdict_O1)`
- sceau : Export non scellé (exploratoire) : pipeline/34_labo_donnees.py rejoue l'algorithme sans toucher aux sceaux. La méthode rejouée, corps_neuf.grille_adaptative, est gelée : sha256 de src/trajectoires/corps_neuf.py = ffe88832…53ef5f5 (registry/prereg_iter4_2026-12-09.json, tag git prereg-iter4 ; empreinte revérifiée aujourd'hui, identique). Résultats scellés voisins : tag verdict-O3-iter4 (porte synthétique), tag verdict-O1 (test à l'aveugle).
- rejouer : `make labo   (équivaut à .venv/bin/python -u pipeline/34_labo_donnees.py > results/labo.log ; nécessite data/external/de440s.bsp ; environ 6 minutes avec 5 processus, labo.log note 41 s à 358 s par objet). Rejeu partiel vérifié pour ces fiches : fenetre() de 34_labo_donnees.py relancée pour 2025 UV (3 h et 24 h), 2025 RS5 (3 h) et 2025 SW (24 h) redonne exactement les nombres du JSON (balayage, ESS, nuage ρ, meilleur point, rangs, rayons).`
- résultat : `results/labo.json ; results/aveugle_O1_resultats.json`

**Hypothèses.**

- Vitesse angulaire constante sur le grand cercle : bon à court terme pour un objet loin ; mauvais près de la Terre.

**Limites.**

- Utilise deux mesures seulement et ignore les autres : un bruit de 0,5″ sur chacune d'elles, séparées de 0,88 h, donne à lui seul une erreur de vitesse angulaire d'environ 0,8″/h, soit ≈ 10′ après 30 jours (estimation mienne) ; l'erreur observée (387′) vient surtout de la courbure du mouvement.
- Le libellé « (méthode naïve) » est bien dans la légende mais la tuile le nomme « grand cercle ».

**Questions du jury.**

- **Pourquoi la méthode naïve gagne-t-elle à 3 h ?** Parce que le nuage est courbé : son centre tombe à l'intérieur de la courbure, loin du chemin réel, tandis que le grand cercle suit la direction de mouvement observée (rapport §7). Le dépôt en tire : « à 3 h il faut publier la région, pas un point ».
- **Pourquoi le grand cercle est-il si mauvais à 24 h et 30 jours (479′) ?** Parce que sur un arc de 17 h l'accélération apparente due à la parallaxe est mesurable : un grand cercle uniforme l'ignore et dérive de quelques degrés en un mois, le nuage la contient.
- **Est-ce l'unique référence naïve ?** Non : le tournoi ajoute l'extrapolation linéaire de α et δ (2 034″ de médiane à 3 h contre 1 358″ pour le grand cercle). La page ne montre que le grand cercle.

### Comment on juge si l'incertitude annoncée est honnête : rang de la vérité dans le nuage, couverture à 50 % et 95 % (explication de fond, absente de la page actuelle)

*complément proposé au graphique « Le nuage sur le ciel » et à la tuile « Rang de la vérité »* · identifiant `ch3-honnetete-de-l-incertitude`

**En une phrase.** Un nuage est honnête si la vraie position tombe dans sa région à 95 % environ 95 fois sur 100 et dans son cœur à 50 % environ 50 fois sur 100 : il faut le vérifier sur beaucoup d'objets, en cachant la réponse jusqu'au bout.

**Ce qui est calculé.** Pour chaque cible on calcule un rang entre 0 et 1. Sur l'ensemble des cibles, la couverture à p est la part des cibles dont le rang est ≤ p. On compare ces parts aux valeurs écrites d'avance : au moins 85 % à 95 % ; entre 35 et 65 % (ou 40 à 60 % pour les bancs synthétiques) à 50 %.

**Formule.**

`couverture_p = #{cibles : rang ≤ p} / #{cibles} ;  honnête si couverture_0,95 ≥ 0,85 et couverture_0,50 ∈ [0,35 ; 0,65] (test à l'aveugle) ;  intervalle de Clopper-Pearson pour une proportion k/n`

| Symbole | Sens |
|---|---|
| p | niveau nominal : 0,5 (cœur) ou 0,95 (région) |
| k/n | nombre de cibles couvertes sur le nombre de cibles |

**Pas à pas, avec nos valeurs.**

1. 1. Principe : si la méthode est exacte, la vérité est un tirage de la même loi que le nuage, donc son rang est uniforme sur [0 ; 1] : la couverture à p vaut p. C'est le « thermomètre » (pipeline/00_thermometre_rang.py).
2. 2. Thermomètre rejoué aujourd'hui (300 tirages par cas, nuage de 1 200 points) : nuage gaussien d'1′ : 0,43 et 0,95 ; « banane » d'1° : 0,53 et 0,95 ; nuage large de 30° : 0,50 et 0,94 (attendus 0,50 et 0,95) ; test_rang.py : réussi.
3. 3. Portes écrites d'avance : porte synthétique O3 (région à 50 % dans [40 ; 60], à 95 % dans [88 ; 99], 98 cibles) : itération 3 réfutée (65,3 % ; 88,8 %), itération 4 passée de justesse (40,8 % ; 93,9 %). Tests à l'aveugle : O1 24 h : 75 % et 71,4 % à 95 % (seuil 85 %) ; 3 h à J+30/60 : cœur 7,7 % ; O1-bis : 24 h 92,3 % et 91,7 % mais cœur 69,2 % à J+1/2.
4. 4. Sur les 36 cibles de cette page (5 objets) : 3 h : 16/18 dans la région à 95 % = 88,9 % [65 % ; 98,6 %] ; 6/18 dans le cœur = 33,3 % [13 % ; 59 %] ; 24 h : 16/18 = 88,9 % [65 % ; 98,6 %] ; 14/18 dans le cœur = 77,8 % [52 % ; 94 %]. Les deux manquées à 24 h sont les deux cibles de 2025 UV.
5. 5. Puissance : une méthode parfaite à 95 % réussit 16 cibles ou plus sur 18 avec une probabilité de 94,2 % ; si la couverture réelle n'était que de 80 %, la probabilité serait 27 % ; à 70 %, 6 % : 16/18 exclut à peu près 70 % mais pas 80 %. En général, notre règle de verdict rejette une méthode parfaite dans 84 à 96 % des cas à 9-13 cibles (M15).
6. 6. Biais connu : le rang isotrope ne voit pas un excès de confiance dans le petit axe d'un nuage allongé (M12 ; audit_rang.log : 93 % affiché pour une vérité 10 fois plus dispersée dans le petit axe à 100:1 au lieu de 25 %) : toutes les couvertures sont des bornes hautes.
7. 7. Autres biais : l'univers du tirage ne contient que des objets suivis plus de 31 jours (biais de survie) ; la strate 3 h ne teste rien à 95 % (régions de 95° à 104° de ciel : 100 % trivial) ; les cibles d'un même objet partagent un ajustement (à 24 h, effectif proche de 23 objets, pas de 69 cibles).

**Algorithme : Test de calibration par couverture (probability integral transform) avec règle écrite d'avance, bancs synthétiques puis tests à l'aveugle.** On cache les observations postérieures, on calcule le nuage, puis on regarde où tombe la vérité. Si le nuage ment sur son incertitude, la vérité tombe trop souvent dehors (trop sûr de lui) ou trop souvent dedans (trop prudent).

*Pourquoi lui :* Une prédiction utile se juge à l'honnêteté de son incertitude, pas seulement à son erreur ; une erreur petite avec une région fausse est dangereuse. Les critères sont préenregistrés et les sceaux protégés pour qu'on ne puisse pas les changer après avoir vu les résultats.

| Alternative | Résultat | Pourquoi écartée |
|---|---|---|
| Score de Mahalanobis local (prévu, non implémenté) | priorité 1 de l'audit | à faire : doit voir l'allongement des nuages |
| Erreur seule, sans région | non retenue | ne dit rien de l'honnêteté de l'incertitude |
| Scores propres (NLL, CRPS) | NLL utilisée pour les ellipses de la tâche B du tournoi (médiane 7,8 pour la formelle, 13,4 pour le bootstrap) | pas appliquée aux nuages de la tâche A |

*Référence :* Calibration probabiliste : Dawid, A. P., « Statistical theory: the prequential approach », Journal of the Royal Statistical Society A 147, 278-292 (1984) ; Gneiting, T., Balabdaoui, F. et Raftery, A. E., « Probabilistic forecasts, calibration and sharpness », Journal of the Royal Statistical Society B 69, 243-268 (2007) ; intervalle de proportion : Clopper, C. J. et Pearson, E. S., Biometrika 26, 404-413 (1934).

**Données.** source : results/synth_*_resultats.json, aveugle_O1_resultats.json, aveugle_O1bis_resultats.json, registry/verdict_*.json, results/labo.json (36 cibles de la page) ; combien : 98 cibles (32 cas) par banc ; 8 à 16 cibles par fenêtre à l'aveugle ; 36 cibles sur la page ; periode : 09/12/2026 pour les verdicts ; nettoyage : exclusions déclarées : arc < 12 h (strate 24 h), moins de 3 mesures ; cibles de la règle cibles_aveugle.json

**Preuve.**

- code : `src/trajectoires/corps_neuf.py:214-222 — rang_noyau`
- code : `pipeline/08_calibrer.py — couverture avec bootstrap sur les objets`
- code : `pipeline/24_verdicts.py — règle de lecture (versionnée avant les résultats)`
- code : `registry/prereg_2026-12-09.json — critères et tirage O1`
- code : `pipeline/audit/rang.py ; results/audit_rang.log — angle mort`
- test : `tests/test_rang.py::test_rang_uniforme (réussi)`
- test : `tests/test_verdicts.py — la règle de lecture des verdicts`
- test : `tests/test_registre.py et tests/test_gel.py — les empreintes du registre et du code gelé`
- sceau : registry/verdict_O3_2026-12-09.json, verdict_O3_iter4, verdict_iter5_T5ab, verdict_O1, verdict_O1bis (tags git verdict-O3, verdict-O3-iter4, verdict-iter5-porte, verdict-O1, verdict-O1bis) ; additif d'audit registry/additif_audit_2026-12-09.json (tag audit-2026-12-09) corrige la lecture de O1 à 3 h (« non corroboré ») ; horodatage local seulement (audit constat 3)
- rejouer : `make calibration ; make verdicts ; make audit`
- résultat : `registry/verdict_*.json ; results/audit_rang.log`

**Hypothèses.**

- Un banc tiré de l'a priori est un bon test de cohérence interne de l'algorithme ; il ne teste pas le monde réel (bruit blanc, mêmes forces, vérités trop proches).
- La vérité de la cible est indépendante du calcul : mesure postérieure du MPC, partiellement indépendante (T3 : écart de 1,3 point à 3 h et 3,9 points à 24 h entre cibles vues par une station de la nuit d'ajustement et les autres).

**Limites.**

- Aucun résultat n'est « validé » : il faudrait deux corroborations, une réplication et un tiers (docs/decouvertes.md).
- Puissance faible : 7 à 16 cibles par fenêtre, aucune correction de multiplicité.
- Les scellés sont horodatés par l'horloge locale ; un horodatage externe est une décision en attente.
- Les 5 objets de la page : 4 appartiennent à O1 (UV, UQ4, SE4, RS5), 1 au banc de réglage (SW) : la page ne les présente pas comme un échantillon indépendant.

**Questions du jury.**

- **Votre incertitude est-elle honnête ?** À 24 h : pas démontré. Sur O1 la région à 95 % couvre 75 % puis 71,4 % (seuil 85 %), à cause de 2 objets sur 9 dont la vitesse radiale est fausse de 3 σ ; sur O1-bis 92,3 % et 91,7 %, mais l'amélioration vient du tirage, pas de la méthode. À 3 h : le cœur à 50 % tombe à 7,7 % puis 15,4 % à J+30/60, et la région à 95 % couvre plus de 100° de ciel : l'incertitude annoncée est fausse ou vide.
- **Pourquoi un critère à 85 % et pas 95 % ?** Pour tenir compte du bruit binomial de petits échantillons : 9 cibles à 95 % passent le seuil de 85 % dans 93 % des cas pour une méthode parfaite. Mais le critère du cœur [35 ; 65] % est plus étroit que le bruit binomial : une méthode parfaite à 9 cibles n'y tombe que 49 % du temps (M15).
- **Le rang est-il le bon score ?** C'est un bon score de calibration global, mais l'audit (constat 9) montre qu'il ne voit pas l'excès de confiance dans le petit axe d'un nuage très allongé. Toutes les couvertures peuvent être des bornes hautes ; le score de Mahalanobis local est prévu.
- **Qu'est-ce qui garantit que les critères n'ont pas été truqués ?** Le préenregistrement daté (registry/prereg_2026-12-09.json), les empreintes sha256 du code gelé vérifiées au lancement de chaque test à l'aveugle (assert dans pipeline/18), tests/test_gel.py, et des additifs plutôt que des réécritures pour corriger une lecture. Limite : horodatage local seulement ; la lecture favorable du critère à 50 % de 3 h avait été retenue sans le dire jusqu'à l'audit.
- **Pourquoi votre propre jeu de 5 objets ne peut-il pas servir à valider ?** Parce que 4 de ces objets sont ceux de l'aveugle O1 et le cinquième (2025 SW) est un objet du banc de réglage : c'est une illustration, pas un test. Les rangs de la page, calculés avec d'autres graines que le test scellé, diffèrent de ±0,1 (2025 UV 24 h : 0,978 contre 0,988 ; 2025 UQ4 24 h J+1,74 : 0,305 contre 0,407).
