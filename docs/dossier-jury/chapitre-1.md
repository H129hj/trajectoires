# Chapitre 1 : Accueil : la question et la réponse en bref

10 fiches. Écrites et vérifiées contre le code par un agent en lecture seule, fusionnées par l’orchestratrice. Les corrections faites après coup sont dans [ecarts.md](ecarts.md), qui fait foi.

### La réponse du chapitre 1 : les trois phrases (distance incertaine d'un facteur…, loi de précision fausse d'un facteur…, nos mesures N fois plus justes)

*texte « La réponse » (haut du chapitre 1)* · identifiant `ch1-reponse-trois-constats`

**En une phrase.** Trois phrases résument le labo : après quelques heures on connaît la direction d'un astéroïde mais sa distance reste floue d'un facteur 13,2 ; la formule d'erreur se trompe encore d'un facteur 2,7 ; nos mesures sur images sont 2,0 fois plus justes que celles du catalogue ZTF, mais rien n'est validé.

**Ce qui est calculé.** La page lit trois fichiers et fait trois calculs très simples. (1) Sur les 600 possibilités de distance tirées pour la première nuit de l'objet affiché, elle divise la valeur du 95e rang par celle du 5e rang : c'est le « facteur d'incertitude ». (2) Elle prend l'écart médian de la loi de précision v2 (en dex, une échelle où +1 multiplie par 10) et le remet en facteur. (3) Elle divise l'erreur médiane du catalogue ZTF par la nôtre. Elle ajoute le nombre d'objets qui sont allés jusqu'à la prédiction (1 + 2).

**Formule.**

`s1 = ρ₉₅ / ρ₅  ;  s2 = 10^(écart médian de la loi v2, en dex)  ;  s3 = erreur médiane ZTF / erreur médiane nôtre  ;  n_suivis = 1 + objets_retenus`

| Symbole | Sens |
|---|---|
| ρ₅, ρ₉₅ | 5e et 95e centile de la distance ρ (UA) parmi les 600 tirages de la fenêtre de 3 h ; quant(s, f) = s[round(f·(n−1))] sur les valeurs triées (index 30 et 569 pour n = 600) |
| dex | unité logarithmique : 1 dex = facteur 10 ; 0,4386 dex = facteur 2,745 |
| écart médian | médiane, sur les 1 839 cellules (objet × horizon), de \|log10(erreur prédite) − log10(erreur réelle)\|, pour la loi v2 figée |
| objets_retenus | objets de la réplication préenregistrée qui vont jusqu'à la prédiction : 2 (Quintenmatsijs, Vaasa) ; s'y ajoute Cindygraber (hors tirage) : 1 + 2 = 3 |

**Pas à pas, avec nos valeurs.**

1. 1. Objet affiché par défaut : 2025 UV (index 0), fenêtre 3 h : 600 tirages. Triés, le 31e vaut ρ₅ = 0,0274 UA et le 570e vaut ρ₉₅ = 0,3605 UA.
2. 2. s1 = 0,3605 / 0,0274 = 13,16, affiché « 13,2 ». En kilomètres : de 4,1 à 53,9 millions de km (la Lune est à 0,384 million de km).
3. 3. Le même calcul pour les 5 objets (3 h) donne : 2025 UV 13,2 ; 2025 UQ4 18,4 ; 2025 SE4 2,1 ; 2025 RS5 180,9 ; 2025 SW 112,7. Le chiffre de la phrase n'est donc valable que pour l'objet affiché.
4. 4. Loi v2 figée : écart absolu médian = 0,4386 dex (tournoi_lois.json › resultats › « loi v2 figée (scellée) »). 10^0,4386 = 2,745, affiché « 2,7 ».
5. 5. Part des cellules à un facteur 2 près : 0,3578, soit 3,578 sur 10, arrondi à « 4 fois sur 10 » par la fonction sur10 (index.html:301-305).
6. 6. Positions sur images, champs jamais vus : 0,1764 ″ (ZTF) / 0,0869 ″ (nous) = 2,030, affiché « 2,0 ».
7. 7. Objets suivis jusqu'à la prédiction : orbiteStats() non nul compte pour 1 (Cindygraber, orbite_pixels.json) + orbite_replication.json › objets_retenus = 2 → « 3 objets » ; la phrase dit « rien n'est encore validé ».

**Algorithme : Rapport de centiles (s1) ; antilogarithme d'un écart médian (s2) ; rapport de médianes (s3).** Chaque phrase condense une distribution en un seul nombre. Un rapport de centiles dit « la vraie valeur est quelque part dans un intervalle X fois plus large que sa borne basse ». Un écart médian en dex dit « la moitié des cas se trompent de moins que ça ». Un rapport de médianes compare deux erreurs typiques.

*Pourquoi lui :* Ces trois résumés ne dépendent pas de quelques valeurs extrêmes (centiles et médianes), et le facteur se lit sans connaître les logarithmes. Choix de présentation, pas un résultat : aucun test dans le dépôt ne le compare à un autre résumé.

| Alternative | Résultat | Pourquoi écartée |
|---|---|---|
| Écart type de la distance | non mesuré dans le dépôt | la distribution de ρ est très asymétrique (échelle logarithmique) : un écart type en UA serait dominé par la queue lointaine |
| Moyenne au lieu de la médiane | non mesuré dans le dépôt | la moyenne se laisse tirer par les cas extrêmes ; le glossaire de la page l'explique |

*Référence :* Rien à citer : calcul de statistique descriptive élémentaire.

**Données.** source : results/labo.json (nuage_fibre de l'objet affiché), results/tournoi_lois.json (résultat « loi v2 figée (scellée) »), results/labo_images_test.json (verdict), results/orbite_pixels.json et results/orbite_pixels_replication.json (via orbite_replication.json) ; combien : 1 objet (600 tirages) pour s1 ; 1 839 cellules et 179 objets pour s2 ; 93 paires d'astéroïdes pour s3 ; 3 objets suivis pour le décompte ; periode : Données ZTF et MPC de septembre à décembre 2025 ; nettoyage : Voir les fiches des chapitres 2 (mesures MPC), 3 (nuage), 5 à 7 (loi, images, orbite).

**Preuve.**

- code : `index.html:1309-1333 — chAccueil : calcule fac = quant(rho, .95) / quant(rho, .05), s1, s2, s3 et nSuivis`
- code : `index.html:280 — quant(s, f) : centile par index arrondi, pas d'interpolation`
- code : `index.html:349-352 — O() et FEN() : objet et fenêtre choisis (2025 UV et 3 h par défaut)`
- code : `pipeline/34_labo_donnees.py:116-154 — fenetre() : produit nuage_fibre (600 tirages) et meilleur point`
- code : `pipeline/41_tournoi_lois.py — source de tournoi_lois.json (exploratoire, non scellé)`
- test : `tests/test_rang.py::test_rang_uniforme — vérifie le « thermomètre » du rang (utile à la phrase 1 : un nuage dont le rang est uniforme annonce une incertitude honnête)`
- test : `Aucun test ne vérifie directement ces trois divisions : la page recalcule tout à l'ouverture ; non prouvé par test`
- sceau : s2 : la loi v2 est scellée (registry/loi_precision_v2_scellee_2026-12-09.json, tag git loi-precision-v2-scellee) mais le chiffre 0,4386 vient d'un tournoi exploratoire non scellé (tournoi_lois.json). s1 et s3 : non scellés (exploratoire) ; s3 vient du test préenregistré registry/verdict_test_images_2026-12-09.json (tag verdict-test-images)
- rejouer : `make labo (s1) ; make agnostique puis .venv/bin/python pipeline/41_tournoi_lois.py (s2) ; make images (s3)`
- résultat : `results/labo.json, results/tournoi_lois.json, results/test_images.json`

**Hypothèses.**

- La première nuit de 2025 UV est représentative de « quelques heures d'observation » : raisonnable pour illustrer, fausse comme loi générale (voir pas 3 : de 2,1 à 181).
- Les 600 tirages représentent la distribution complète : ils sont tirés au hasard (graine 0) parmi ≤ 1 200 tirages de la grille, donc le bruit d'échantillonnage sur un centile extrême est de quelques pour cent.

**Limites.**

- La phrase 1 vaut pour UN objet à 3 h ; sur 5 objets le facteur va de 2,1 à 181.
- La phrase 2 vient d'un tournoi exploratoire sur 179 objets qui mélange apprentissage, test et réplication ; les chiffres scellés sont autres (75,9 % à un facteur 2 en test, 65,4 % en réplication, contre 3,578 sur 10 ici).
- La phrase 3 compare à un catalogue (ZTF) sur 6 quadrants-nuits ; le critère préenregistré H1 (erreur < 0,08″) est réfuté : 0,087″.

**Questions du jury.**

- **Pourquoi 13,2 et pas 2,1 ou 181 ? Votre « facteur » dépend-il de l'objet choisi ?** Oui. À 3 h le même calcul donne 2025 UV 13,2 ; 2025 UQ4 18,4 ; 2025 SE4 2,1 ; 2025 RS5 180,9 ; 2025 SW 112,7. La page affiche l'objet 2025 UV, choisi par défaut (index 0), pas un objet typique. Un résumé honnête serait une fourchette de 2 à 181 sur 5 objets.
- **Le « facteur 2,7 » de la loi est-il celui que vous avez scellé ?** Non. Les chiffres scellés sont ceux du verdict de la loi (75,9 % des cellules à un facteur 2 en test à l'aveugle, 65,4 % en réplication, seuil 70 %, réfuté). Le 2,7 vient de tournoi_lois.json, un tournoi exploratoire sur 1 839 cellules / 179 objets qui réunit les trois phases ; il donne 35,8 % des cellules à un facteur 2. Il ne faut pas lire ces deux séries comme une seule.
- **« 2,0 fois plus justes » : sur quoi ? Avec quelle incertitude ?** Sur 93 paires (nous / catalogue ZTF) dans 6 quadrants-nuits jamais vus, contre une vérité JPL Horizons : 0,0869″ contre 0,1764″. Intervalle bootstrap par quadrant de notre erreur : 0,0758″ à 0,1111″. Le critère H1 (< 0,08″) est réfuté, H2 (plus justes que ZTF, 81,7 % des paires, p < 10⁻⁶) est tenue ; l'incertitude annoncée est trop petite d'un facteur 2,9.
- **Vous dites « rien n'est validé » : qu'est-ce qui manquerait pour valider ?** Le dépôt le dit : deux corroborations prospectives, une réplication et un tiers (docs/decouvertes.md, en-tête). Aucune des trois affirmations n'a aujourd'hui cet ensemble ; la réplication de la loi est réfutée selon la règle (65,4 % < 70 %), celle des pixels vers l'orbite est non concluante (2 objets sur 10).

### De l'image à la prédiction, en cinq étapes (la chaîne de cinq cases)

*graphique principal* · identifiant `ch1-chaine-cinq-etapes`

**En une phrase.** Cinq cases racontent le trajet complet : l'image du télescope, nos positions, les mesures des observatoires, l'orbite, la prédiction ; chacune porte un gros chiffre qui dit ce que l'étape produit.

**Ce qui est calculé.** Chaque case est remplie par noeudsChaine(), qui lit un ou plusieurs fichiers JSON et met en forme un chiffre. Rien n'est recalculé de zéro : la page affiche des résultats déjà produits par les scripts du dépôt. Deux sources nourrissent l'orbite : nos propres positions (étape 2) et celles des observatoires (étape 3).

**Formule.**

`étape 1 : côté de la vignette en pixels ; étape 2 : erreur médiane nôtre (″) ; étape 3 : écartées / reçues (%) ; étape 4 : rms médian des ajustements (″) ; étape 5 : médiane de (erreur MPC / erreur nôtre)`

| Symbole | Sens |
|---|---|
| rms | écart quadratique moyen entre les mesures et l'orbite ajustée, en secondes d'arc |
| erreur MPC / erreur nôtre | rapport, pour chaque instant prédit, de l'erreur avec les positions du MPC à l'erreur avec nos positions ; > 1 : nous faisons mieux |

**Pas à pas, avec nos valeurs.**

1. Les cinq nombres affichés sont détaillés dans les fiches suivantes : ch1-etape1-pixels, ch1-etape2-positions-nous, ch1-etape3-mesures-ecartees, ch1-etape4-orbite-rms, ch1-etape5-prediction-contre-mpc.
2. Constat de la vue d'ensemble (index.html:486-492) : rapport ZTF / nous = 0,1447 / 0,0398 = 3,636, affiché « 3,6 fois plus justes » ; rapport MPC / nous de l'orbite = 4,62 (« 4,6 fois »), « sur un seul objet ».

**Algorithme : Chaîne de traitement en cinq étapes : pixels → positions → (positions MPC) → orbite → prédiction.** Image : un télescope photographie le ciel. Positions : on repère l'astéroïde et on mesure où il est. Orbite : on cherche la trajectoire autour du Soleil qui passe au plus près de toutes les mesures. Prédiction : on la prolonge dans le futur et on compare à ce qu'on observe plus tard.

*Pourquoi lui :* La question de départ est « données brutes → trajectoire future ». Le projet a donc reconstruit chaque maillon (docs/pipeline.md, docs/chaine-images.md) au lieu de lire une orbite publiée : décision D-01 (aucune orbite publiée lue avant la validation).

| Alternative | Résultat | Pourquoi écartée |
|---|---|---|
| Prendre l'orbite publiée par le JPL en entrée | écarté par la décision D-01, jamais mesuré comme alternative | le but est de prédire à partir du brut ; le JPL ne sert que de comparaison (docs/decisions.md D-01) |

*Référence :* Principe : détermination d'orbite classique, Gauss (1809) pour la première orbite, moindres carrés pour l'affiner ; voir Milani et Gronchi, « Theory of Orbit Determination », Cambridge University Press, 2010.

**Données.** source : results/labo_images.json, labo_images_test.json, labo.json, orbite_pixels.json, orbite_pixels_replication.json (via orbite_replication.json) ; combien : voir chaque étape ; periode : septembre à décembre 2025 (mesures), nuit du 19 au 21/12/2025 pour le champ de développement ; nettoyage : étape 3 uniquement : lignes MPC écartées avant calcul

**Preuve.**

- code : `index.html:475-485 — noeudsChaine() : construit les cinq valeurs et les phrases d'appui`
- code : `index.html:1296-1308 — chaineHTML() : les cinq cases, leurs liens vers les chapitres`
- code : `index.html:361-366 — nettoyageTotal() : somme des mesures reçues et gardées sur les objets du labo`
- code : `index.html:367-373 — orbiteStats() : rapports MPC / nous par instant prédit`
- test : `aucun test automatisé de l'affichage de la page ; non prouvé par test (les chiffres sont recalculés à partir de fichiers déjà produits par les scripts)`
- sceau : non scellé (exploratoire) pour l'agrégat de la page ; chaque étape renvoie à ses propres sceaux (voir fiches)
- rejouer : `make labo images ; .venv/bin/python pipeline/38_labo_images.py puis 42_orbite_depuis_pixels.py`
- résultat : `results/labo.json, results/labo_images.json, results/orbite_pixels.json`

**Hypothèses.**

- Les cinq cases sont comparables : en réalité elles viennent de quatre échantillons différents (1 champ ZTF, 5 objets du labo, 1 objet suivi, 1 839 cellules), ce que la page dit en petit sous chaque chiffre.

**Limites.**

- Les cases ne forment pas une chaîne exécutée de bout en bout sur les mêmes objets : le champ ZTF de l'étape 2, les 5 objets des étapes 3-4 et l'objet de l'étape 5 (Cindygraber) sont différents.
- La case « orbite » affiche un rms médian sur 4 objets sur 5 : l'ajustement de 2025 RS5 échoue (« aucune racine de Gauss ne converge »).

**Questions du jury.**

- **Cette chaîne a-t-elle été exécutée de bout en bout sur au moins un objet commun aux cinq cases ?** Non. Elle l'a été sur UN objet seulement, Cindygraber (orbite_pixels.json), pour la partie pixels → orbite → prédiction ; ni ses positions ZTF ni son orbite ne sont les valeurs des cases 2 et 4, qui viennent du champ de développement (18 astéroïdes) et des 5 objets MPC du labo. La réplication sur 10 objets n'atteint la prédiction que pour 2 (docs/decouvertes.md, M28).
- **Pourquoi présenter une « chaîne » si les chiffres ne se composent pas ?** Parce que c'est l'ordre logique du travail et que chaque case renvoie à son chapitre. Les chiffres ne se multiplient pas entre eux : chacun répond à sa propre question de test. Le sous-titre de chaque case nomme son échantillon (« 18 astéroïdes sur 3 poses », « 4 objets sur 5 », « un seul objet »).
- **Quelle étape est la plus fragile ?** La dernière : 3 objets seulement ont atteint la prédiction (1 exploratoire + 2 d'une réplication non concluante, un en faveur de nos pixels, un en faveur du MPC : 117″ contre 230″ et 33,5″ contre 13,6″). Dans la réplication préenregistrée, 8 objets sur 10 sont perdus : 4 faute de poses ZTF (< 6 en 7 jours), 4 échecs numériques de l'ajustement (registry/resultat_reprise_orbite_pixels_2026-12-09.json).

### Étape 1 sur 5 · Les images du télescope (« 41 × 41 », pixels par vignette)

*graphique principal (case 1 de la chaîne)* · identifiant `ch1-etape1-pixels`

**En une phrase.** Une image du télescope est une grille de petits carrés (pixels) ; autour de chaque astéroïde on découpe une vignette de 41 pixels de côté, soit environ 41 secondes d'arc sur le ciel.

**Ce qui est calculé.** Rien n'est calculé : la page compte la longueur du tableau de pixels de la première vignette (41) et le nombre d'astéroïdes (18) et de poses (3) du champ de développement. Une pose est une image prise pendant quelques dizaines de secondes. Un pixel de ZTF couvre 1,012 seconde d'arc.

**Formule.**

`côté = longueur(pixels de la vignette) = 2 × demi_vignette + 1 = 2 × 20 + 1 = 41 ; largeur sur le ciel ≈ 41 × 1,012″ ≈ 41,5″`

| Symbole | Sens |
|---|---|
| demi_vignette | 20 pixels de part et d'autre du centre (configs/labo_images.json:3) |
| 1,012″/pixel | échelle de ZTF (configs/images_dev.json:24) ; la page la recopie en dur (const PX, index.html:267) |

**Pas à pas, avec nos valeurs.**

1. 1. labo_images.json › poses : 3 poses (filtres zg, zg, zr), toutes du champ « ZTF 520 c11 q4 ».
2. 2. Astéroïdes par pose : [6, 6, 6] → total 18.
3. 3. Première vignette (« Hoshitori ») : 41 lignes × 41 colonnes → « 41 × 41 ».
4. 4. 41 × 1,012″ = 41,49″ : la vignette couvre un carré de 41,5″ de côté, soit 1/87 de degré.

**Algorithme : Découpe de vignettes (extraction autour d'une position connue) ; ensuite détection par filtre adapté et centroïde (étape suivante).** On découpe un petit carré de l'image autour de la position où le JPL (service de la NASA) dit que l'astéroïde se trouve, pour pouvoir le regarder et mesurer son centre. Les positions « vraies » servent seulement à juger nos mesures.

*Pourquoi lui :* Un carré de 41 pixels contient l'astéroïde et assez de fond de ciel pour estimer le bruit ; la taille est un réglage d'affichage (configs/labo_images.json), pas un résultat.

| Alternative | Résultat | Pourquoi écartée |
|---|---|---|
| Vignette plus grande ou plus petite | non mesuré dans le dépôt | réglage d'affichage sans effet sur les mesures (la détection travaille sur l'image entière : pipeline/35_essai_images.py) |

*Référence :* Détection : Bertin et Arnouts, « SExtractor: Software for source extraction », Astronomy & Astrophysics Supplement 117, 393 (1996), dont dérive la bibliothèque SEP utilisée.

**Données.** source : results/labo_images.json (produit par pipeline/38_labo_images.py à partir des images ZTF en cache data/external/ztf/) ; combien : 3 poses, 18 astéroïdes connus dans le cadre, champ ZTF 520 c11 q4 ; periode : nuits du 19 et 21/12/2025 (poses 20251219…, 20251221…) ; nettoyage : astéroïdes connus (SkyBoT) plus brillants que V = 19,5 et à plus de 20 pixels du bord (configs/images_dev.json)

**Preuve.**

- code : `index.html:475-477 — noeudsChaine : côté = arr(o1.pixels).length ; nobj = somme des astéroïdes des poses`
- code : `pipeline/38_labo_images.py:1-25 — vignettes 41 × 41 autour de chaque astéroïde connu`
- code : `configs/labo_images.json:3 — demi_vignette_px = 20`
- code : `configs/images_dev.json:24 — échelle_pixel_arcsec = 1,012`
- test : `tests/test_configs.py — vérifie le chargement des configurations (dont labo_images) ; aucun test ne vérifie la taille 41 elle-même (non prouvé par test)`
- sceau : non scellé (exploratoire) ; la chaîne image est gelée par registry/prereg_test_images_2026-12-09.json (tag prereg-test-images)
- rejouer : `make images puis .venv/bin/python pipeline/38_labo_images.py`
- résultat : `results/labo_images.json`

**Hypothèses.**

- L'échelle 1,012″/pixel est constante sur le champ : raisonnable pour une caméra à champ plat, mais le JSON ne la porte pas (la page la recopie).

**Limites.**

- Le chiffre « 41 × 41 » n'est pas un résultat scientifique : il décrit la taille d'un extrait affiché.
- Un seul champ ZTF (développement) : le nombre d'astéroïdes (18) n'est pas représentatif du ciel.

**Questions du jury.**

- **À quoi sert ce chiffre dans une démonstration ?** À rien en soi : il donne l'échelle de l'objet traité (une vignette de 41,5″, dans laquelle un astéroïde occupe quelques pixels). Les résultats scientifiques de l'étape 1 sont la complétude et l'erreur, étapes suivantes.
- **L'échelle de pixel est-elle mesurée ou supposée ?** Elle vient de configs/images_dev.json (1,012″/pixel) ; la calibration astrométrique (régression contre Gaia DR3) corrige ensuite les distorsions pose par pose, donc l'erreur d'échelle n'entre pas dans les positions.
- **Pourquoi 3 poses et 18 astéroïdes seulement ?** C'est le champ de développement (un quadrant de ZTF, deux nuits) ; le test sur champs jamais vus porte sur 6 quadrants-nuits et 93 paires (étape 2).

### Étape 2 sur 5 · Nos positions (« 0,040″ ») et tuile « Notre erreur de position »

*graphique principal (case 2) et pour aller plus loin (tuile)* · identifiant `ch1-etape2-positions-nous`

**En une phrase.** Sur un champ du ciel, nos positions d'astéroïdes mesurées sur les pixels se trompent en médiane de 0,040 seconde d'arc, contre 0,145 pour le catalogue livré par ZTF ; c'est le champ qui a servi à régler la méthode.

**Ce qui est calculé.** Pour chaque astéroïde connu, on compare notre position mesurée à la position donnée par JPL Horizons (la vérité) et on calcule l'écart en secondes d'arc. La médiane des 18 écarts donne le chiffre. On fait la même chose avec la position du catalogue de ZTF pour avoir un point de comparaison.

**Formule.**

`err_i = distance angulaire entre (position mesurée) et (position JPL Horizons) ; chiffre = médiane(err_i) sur les 18 astéroïdes`

| Symbole | Sens |
|---|---|
| err_nous, err_ztf | écarts en secondes d'arc, nos positions et celles du catalogue ZTF, contre la vérité Horizons |
| part_nous_meilleur | part des astéroïdes où notre écart est plus petit que celui de ZTF : 0,778 = 14 sur 18 |

**Pas à pas, avec nos valeurs.**

1. 1. labo_images.json › synthese : objets_dans_le_cadre = 18, trouvés par nous = 18, par ZTF = 18, paires = 18.
2. 2. Erreur médiane nôtre = 0,0398″, affichée « 0,040″ » (angN : 3 décimales sous 1″). Erreur médiane ZTF = 0,1447″, affichée « 0,145″ ».
3. 3. Rapport = 0,1447 / 0,0398 = 3,636 → « 3,6 fois plus justes » dans la vue d'ensemble.
4. 4. Part où nous gagnons : 0,778 × 18 = 14,0 → 14 astéroïdes sur 18. Test de Wilcoxon appariés : p = 0,04828 (limite de significativité à 5 %).
5. 5. Échelle : 0,040″ correspond à une pièce de 2 cm vue à environ 104 km (4 125 m / 0,0398) ; 0,145″ à environ 28,5 km (4 125 m / 0,1447).

**Algorithme : Détection par filtre adapté (SEP), centroïde fenêtré, calibration astrométrique par régression polynomiale contre Gaia DR3.** On repère les taches lumineuses de l'image, on calcule le centre de chacune avec une précision très inférieure au pixel, puis on convertit ces centres en positions du ciel grâce aux étoiles dont la position est connue (Gaia). Le degré du polynôme de conversion est choisi par validation croisée.

*Pourquoi lui :* Sur le champ de développement, la chaîne bat le catalogue ZTF (0,040″ contre 0,145″). Sur champs jamais vus, l'avantage reste (0,087″ contre 0,176″ : fiche « champs jamais vus »). La comparaison complète des variantes de détection et de calibration est l'objet du tournoi des images (docs/tournoi-images.md), traité au chapitre 6.

| Alternative | Résultat | Pourquoi écartée |
|---|---|---|
| Catalogue ZTF livré avec l'image | 0,1447″ de médiane sur ce champ (mesure de référence) | c'est la référence à battre, pas un concurrent écarté |

*Référence :* Détection : Bertin et Arnouts (1996) pour SExtractor ; catalogue : Gaia Collaboration, Astronomy & Astrophysics 2023 (Gaia DR3) ; images : Bellm et al., « The Zwicky Transient Facility: System Overview », PASP 131, 018002 (2019).

**Données.** source : results/labo_images.json › synthese (pipeline/38_labo_images.py, à partir de results/images_essai1.json produit par pipeline/35_essai_images.py) ; combien : 18 astéroïdes dans le cadre, 18 trouvés par nous et par ZTF, 3 poses, 1 champ (ZTF 520 c11 q4) ; periode : nuits du 19 et 21/12/2025 ; nettoyage : astéroïdes isolés d'au moins 6″ d'une étoile, appariement à 4″, détection à 4,5 σ (configs/images_dev.json)

**Preuve.**

- code : `index.html:475-485 — noeudsChaine : positions = ang(sy.err_mediane_nous), sous-titre avec ang(sy.err_mediane_ztf)`
- code : `index.html:486-503 — vueEnsemble : tuile « Notre erreur de position » et constat 3,6 fois`
- code : `pipeline/38_labo_images.py — produit synthese`
- code : `src/trajectoires/images.py — chaîne image (extraction, calibration, vérité Horizons)`
- test : `tests/test_configs.py — vérifie les configurations (labo_images, images_dev) ; aucun test ne vérifie le chiffre 0,0398 (non prouvé par test)`
- sceau : non scellé : c'est le champ de DÉVELOPPEMENT, sur lequel la chaîne a été réglée. La chaîne est gelée avant le test sur champs neufs par registry/prereg_test_images_2026-12-09.json (tag prereg-test-images)
- rejouer : `make images ; .venv/bin/python pipeline/38_labo_images.py`
- résultat : `results/labo_images.json › synthese ; results/images_essai1.json`

**Hypothèses.**

- La position JPL Horizons est la vérité : elle est indépendante de nos calculs (SkyBoT pour la liste, Horizons pour la position) et précise à quelques centièmes de seconde d'arc (0,032″ pour Cindygraber contre nos 26 positions, docs/decouvertes.md M25).

**Limites.**

- Champ de développement : ce chiffre est optimiste, la même chaîne donne 0,087″ sur champs neufs.
- 18 astéroïdes seulement ; test de Wilcoxon p = 0,048, juste sous 5 %.
- L'incertitude annoncée par la chaîne est trop petite : écart type des résidus normalisés 1,56 sur le développement, 2,87 sur les champs neufs.

**Questions du jury.**

- **Ce 0,040″ est-il un résultat honnête ou un résultat réglé ?** Réglé : c'est le champ sur lequel la chaîne a été mise au point (essai 1). Le résultat honnête est celui des champs jamais vus : 0,087″ (IC 0,076 à 0,111″), 2,0 fois mieux que ZTF, avec H1 (< 0,08″) réfutée.
- **Votre vérité (Horizons) n'est-elle pas elle-même une orbite ajustée sur des mesures dont les nôtres ?** Les positions Horizons viennent du JPL, qui ajuste ses orbites sur les mesures du MPC ; nos pixels ZTF ne sont pas dans ces ajustements récents au sens où nous les mesurons nous-mêmes, mais ZTF peut avoir contribué des positions au MPC. L'indépendance est donc partielle ; le dépôt ne la quantifie pas : non prouvé.
- **Pourquoi comparer à la médiane et pas à la moyenne ?** L'erreur a des queues lourdes : 2 % de valeurs extrêmes font monter l'écart type des résidus normalisés à 2,87 contre 0,67 en version robuste (docs/decouvertes.md M24). La médiane résiste à ces valeurs ; elle masque en revanche ces cas rares.
- **Wilcoxon p = 0,048 sur 18 paires : est-ce solide ?** Non, c'est limite. Sur 93 paires de champs neufs, p < 10⁻⁶ (verdict-test-images). On n'utilise pas ici le test pour conclure, seulement le champ neuf.

### Tuile « Même mesure, champs jamais vus » (0,087″ ; ZTF 0,176″ · 93 paires)

*pour aller plus loin (tuile)* · identifiant `ch1-tuile-champs-jamais-vus`

**En une phrase.** Sur des images que la méthode n'avait jamais traitées, nos positions se trompent en médiane de 0,087 seconde d'arc, contre 0,176 pour ZTF : c'est le résultat honnête de l'étape 2.

**Ce qui est calculé.** On a figé la méthode, tiré au sort d'autres quadrants du ciel, puis mesuré 93 astéroïdes connus. Pour chacun on calcule l'écart à la position JPL, pour nous et pour ZTF, puis la médiane. Le critère de réussite avait été écrit avant (préenregistrement).

**Formule.**

`chiffre = médiane des 93 écarts nôtres ; comparaison = médiane des 93 écarts ZTF ; part_gagnées = (nombre de paires où écart nôtre < écart ZTF) / 93`

| Symbole | Sens |
|---|---|
| paires | astéroïdes trouvés à la fois par nous et par ZTF : 93 (97 trouvés par nous sur 118 éligibles) |
| IC 95 % par quadrant | intervalle d'incertitude obtenu en retirant au hasard des quadrants entiers (bootstrap sur les quadrants) |

**Pas à pas, avec nos valeurs.**

1. 1. verdict : éligibles 118, trouvés 97, rappel = 97/118 = 0,822 (H3, seuil 90 % : réfutée).
2. 2. Paires = 93 ; erreur médiane nôtre 0,0869″ ; ZTF 0,1764″ ; rapport 2,030.
3. 3. Part de paires gagnées : 0,817 × 93 = 76,0 → 76 paires sur 93 ; IC 95 % bootstrap [0,756 ; 0,859].
4. 4. IC 95 % de l'erreur médiane nôtre : [0,0758 ; 0,1111] ″. Le seuil H1 était 0,08″ : 0,0869 > 0,08 → H1 réfutée.
5. 5. Hypothèses : H1 réfutée, H2 tenue, H3 réfutée, H4 réfutée (incertitude annoncée trop petite : écart type 2,87 au lieu de 1).

**Algorithme : Test préenregistré sur champs jamais vus, comparaison appariée (Wilcoxon unilatéral), intervalles par bootstrap sur les quadrants.** On écrit d'avance les critères et le tirage des champs, on gèle la méthode, on lance le test une fois et on applique la règle de lecture écrite. Les paires (nous / ZTF) sont comparées astéroïde par astéroïde.

*Pourquoi lui :* Pour éviter de régler la méthode sur le test : le champ de développement donne 0,040″, les champs neufs 0,087″, preuve que le réglage optimisait un peu trop.

| Alternative | Résultat | Pourquoi écartée |
|---|---|---|
| Rester sur le champ de développement | 0,0398″ (optimiste) | c'est le champ de réglage ; l'écart avec les champs neufs (×2,2) montre le biais |

*Référence :* Wilcoxon, F., « Individual comparisons by ranking methods », Biometrics Bulletin 1(6), 80-83 (1945) ; Efron, B., « Bootstrap methods: another look at the jackknife », Annals of Statistics 7(1), 1-26 (1979).

**Données.** source : registry/verdict_test_images_2026-12-09.json (copie dans labo_images_test.json › verdict), résultats results/test_images.json ; combien : 6 quadrants-nuits sur 8 prévus (2 en échec réseau, HTTP 408, avant tout calcul), 14 poses, 118 objets éligibles, 97 trouvés, 93 paires ; periode : 6 quadrants-nuits traités du 29/01/2026 au 26/02/2026 ; 2 autres (17/12/2025 et 05/02/2026) perdus par panne réseau ; nettoyage : astéroïdes brillants au-dessus de la profondeur de l'image, isolés, appariés à 4″ ; 1 nuit nuageuse admise par la règle de tirage fait baisser le rappel

**Preuve.**

- code : `index.html:486-503 — vueEnsemble : tuile 2 = tv.erreur_mediane_nous / tv.erreur_mediane_ztf / tv.paires`
- code : `pipeline/36_test_images.py — test sur champs neufs, empreintes vérifiées au démarrage`
- code : `pipeline/37_verdict_images.py — règle de lecture H1 à H4 (versionnée avant les résultats)`
- code : `registry/prereg_test_images_2026-12-09.json — critères écrits avant le test`
- test : `tests/test_verdicts.py — vérifie les règles de verdict ; tests/test_registre.py — empreintes du registre`
- sceau : registry/verdict_test_images_2026-12-09.json + tag git verdict-test-images (préenregistrement : tag prereg-test-images)
- rejouer : `make images (≈ 700 Mo d'images à télécharger, long)`
- résultat : `registry/verdict_test_images_2026-12-09.json ; results/test_images.json`

**Hypothèses.**

- La vérité Horizons est assez précise pour juger 0,09″ : oui à quelques centièmes près (0,032″ mesuré pour un objet).
- Les 6 quadrants représentent les champs futurs : non garanti, 2 quadrants sur 8 sont perdus par panne réseau (déclaré dans le verdict).

**Limites.**

- H1 (0,087 > 0,08″) réfutée, H3 (rappel 82,2 % < 90 %) réfutée, H4 réfutée : le verdict dit « deux fois plus juste que ZTF, mais un peu moins juste que sur le développement, manque 18 % des objets, incertitude annoncée trop petite d'un facteur ≈ 2,9 ».
- Un seul instrument (ZTF) et une seule période.
- Quadrant par quadrant, ZTF fait mieux dans 1 cas sur 6 en médiane (612-3-2 : 0,2034″ pour nous contre 0,1656″ pour ZTF) ; sur 567-11-2 (nuit nuageuse) nous ne trouvons que 12 des 33 objets éligibles.

**Questions du jury.**

- **Pourquoi H1 est-elle réfutée alors que vous annoncez « deux fois plus juste » ?** Parce que H1 est un seuil absolu écrit d'avance (< 0,08″) : 0,0869″ le dépasse. H2 (nous meilleurs que ZTF) est une autre hypothèse, tenue. Les deux verdicts sont publiés tels quels.
- **Deux quadrants sur huit sont perdus : biais ?** Perte par erreur réseau IRSA (HTTP 408), avant tout calcul sur leurs pixels, donc indépendante du résultat. Le verdict le déclare ; une sensibilité en rejouant ces deux quadrants est annoncée, le verdict ne change pas (« suite » du JSON).
- **Le rappel de 82 % ne signifie-t-il pas que 18 % des astéroïdes sont manqués, donc que l'erreur médiane est calculée sur les faciles ?** Oui, c'est une limite réelle : l'erreur est calculée sur les 93 paires trouvées. Parmi les objets plus brillants que la profondeur de leur image, 94 sur 95 sont trouvés ; le rappel réfuté vient surtout d'une nuit nuageuse (docs/decouvertes.md M24).
- **Qu'est-ce qui garantit que le seuil 0,08″ n'a pas été choisi après coup ?** Il est dans registry/prereg_test_images_2026-12-09.json, daté et sous tag git prereg-test-images avant le calcul ; test_gel.py vérifie les empreintes. L'horodatage reste local : l'audit (constat 3) note l'absence d'horodatage externe.

### Étape 3 sur 5 · Les mesures des observatoires (« 7,9 % écartées : 48 sur 605 ») et tuile « Mesures écartées au nettoyage »

*graphique principal (case 3) et pour aller plus loin (tuile)* · identifiant `ch1-etape3-mesures-ecartees`

**En une phrase.** Sur 605 lignes de mesures reçues du MPC pour 5 astéroïdes, 48 (7,9 %) sont écartées avant tout calcul ; les 48 viennent d'un seul objet, 2025 SW.

**Ce qui est calculé.** La page additionne, pour les 5 objets, le total de lignes reçues et le nombre de lignes gardées, puis donne la part écartée. Le détail du nettoyage (quelles lignes, pourquoi) est dans le chapitre 2.

**Formule.**

`part écartée = (Σ total − Σ gardées) / Σ total`

| Symbole | Sens |
|---|---|
| total | nombre de lignes de 80 caractères reçues du MPC (une ligne ≠ toujours une mesure : une mesure d'observateur mobile occupe 2 lignes) |
| gardées | lignes lues par lire_obs80 : station connue, type de mesure accepté |

**Pas à pas, avec nos valeurs.**

1. Totaux par objet (nettoyage.total / gardees) : 2025 UV 57/57 ; 2025 UQ4 81/81 ; 2025 SE4 46/46 ; 2025 RS5 83/83 ; 2025 SW 338/290.
2. 1. Σ total = 605 ; Σ gardées = 557 ; écartées = 48.
3. 2. Part = 48 / 605 = 7,934 % → « 7,9 % » (pc(…, 1)).
4. 3. Les 48 lignes sont toutes de type V ou v (observateur mobile, station 270) sur 2025 SW : 24 de type V (la mesure) + 24 de type v (la 2e ligne, position de l'observateur). Il s'agit donc de 24 mesures, pas 48 : voir divergences.
5. 4. Sur 4 objets sur 5 : 0 ligne écartée. Un zéro mesuré reste un zéro (commentaire de pipeline/34_labo_donnees.py:32).

**Algorithme : Filtrage des lignes du format MPC 80 colonnes (lire_obs80).** Chaque ligne est lue colonne par colonne. Elle est écartée si son type (colonne 15) signale un satellite, un radar, un observateur mobile ou une mesure supprimée, ou si la station n'a pas de coordonnées connues. Voir la fiche « Mesures reçues ».

*Pourquoi lui :* Notre code calcule la position de l'observateur à partir de la station fixe sur Terre ; les types écartés demandent une 2e ligne que le code ne lit pas (position du satellite ou de l'observateur mobile).

| Alternative | Résultat | Pourquoi écartée |
|---|---|---|
| Lire la 2e ligne (satellite, observateur mobile) | non implémenté ; le JPL utilise 309 mesures de 2025 SW contre 290 lues chez nous (docs/eda.md §1) | ajout de code non prioritaire ; coût : 24 mesures sur 2025 SW |

*Référence :* Format d'observation du MPC : « MPC 80-column Observation Format », Minor Planet Center (documentation en ligne). Le dépôt n'a pas pu télécharger la page (HTTP 403, docs/eda.md) : description reprise de mémoire, non vérifiée à la source.

**Données.** source : results/labo.json › objets[].nettoyage ; combien : 605 lignes MPC pour 5 objets ; periode : septembre à décembre 2025 ; nettoyage : par lire_obs80, voir fiche « Mesures reçues » (chapitre 2)

**Preuve.**

- code : `index.html:361-366 — nettoyageTotal() somme les totaux et les gardées`
- code : `index.html:475-479 — noeudsChaine : stations = pc(nl.e / nl.t, 1)`
- code : `src/trajectoires/orbite.py:80-95 — lire_obs80 : filtre à la ligne 83`
- code : `pipeline/34_labo_donnees.py:28-60 — nettoyage() : comptage des rejets par motif (lignes 36-38), repérage des quasi-doublons (47-52)`
- test : `Aucun test ne couvre lire_obs80 ni nettoyage() (grep dans tests/ : aucune occurrence) ; recompte fait pour cette fiche en relisant data/raw/obs_2025_*.json : lignes ≥ 80 caractères, types de ligne, lignes lues = 57, 81, 46, 83, 290, identiques au JSON`
- sceau : non scellé (exploratoire)
- rejouer : `make labo (ou .venv/bin/python pipeline/00_eda.py pour les chiffres d'Apophis)`
- résultat : `results/labo.json`

**Hypothèses.**

- Les 5 objets du labo sont un échantillon de démonstration, pas une population : 4 sont des objets de l'aveugle O1, 2025 SW est un objet du banc de réglage.

**Limites.**

- La part 7,9 % n'a de sens que pour ces 5 objets : un seul porte tous les rejets.
- « 605 mesures » dans la page = 605 lignes ; 24 mesures sont comptées deux fois (2 lignes chacune).

**Questions du jury.**

- **48 mesures écartées ou 24 ?** 24 mesures (24 lignes V + 24 lignes v), soit 48 lignes. La page parle de « mesures » : c'est un écart de vocabulaire (ligne contre mesure). Sur 2025 SW, 338 lignes reçues = 290 lues + 48 écartées ; 314 mesures distinctes dont 290 lues.
- **Écarter ces mesures biaise-t-il l'orbite ?** Les 24 mesures mobiles de 2025 SW sont perdues pour l'orbite (le JPL en utilise 309 de ce fichier contre 290 pour nous). L'effet n'est pas mesuré dans le dépôt : non prouvé. Pour les fenêtres de 3 h et 24 h du labo, la première mesure mobile est au jour 6,13 (hors fenêtre), donc sans effet sur nuage_fibre ; l'ajustement sur 8 jours (arc ≤ 7,9 j) peut en perdre.
- **Pourquoi une part en % alors qu'un seul objet est concerné ?** La part additionne les cinq objets. Elle est honnête arithmétiquement, trompeuse statistiquement : 14,2 % pour 2025 SW, 0 % pour les quatre autres.

### Étape 4 sur 5 · L'orbite (« rms 0,427″ ; ajustement multi-nuits, 4 objets sur 5 »)

*graphique principal (case 4)* · identifiant `ch1-etape4-orbite-rms`

**En une phrase.** Quand on ajuste une orbite sur 8 jours de mesures, elle passe à moins d'une demi-seconde d'arc des points mesurés (rms médian affiché 0,427″) ; pour 4 objets sur 5, car l'ajustement du 5e échoue.

**Ce qui est calculé.** Pour chaque objet, la méthode de Gauss donne une première orbite à partir de trois mesures, puis des moindres carrés corrigent l'orbite jusqu'à ce que l'écart quadratique moyen (rms) ne baisse plus. La page affiche la médiane des rms des objets dont l'ajustement a abouti.

**Formule.**

`rms = √( (1/(2N)) Σᵢ [ (Δα·cosδ)ᵢ² + (Δδ)ᵢ² ] ) sur les N mesures gardées ; chiffre = quant(rms de 4 objets, 0,5)`

| Symbole | Sens |
|---|---|
| quant(s, 0,5) | index round(0,5 × (n−1)) dans la liste triée : pour n = 4, c'est le 3e plus petit (le « médian haut »), pas la moyenne des deux du milieu |

**Pas à pas, avec nos valeurs.**

1. rms_final par objet : 2025 UV 0,427″ (arc 6,74 j) ; 2025 UQ4 0,231″ (arc 4,04 j) ; 2025 SE4 0,522″ (arc 8,00 j) ; 2025 RS5 échec : aucune racine de Gauss ne converge ; 2025 SW 0,257″ (arc 7,87 j).
2. 1. Triés : [0,231 ; 0,257 ; 0,427 ; 0,522].
3. 2. quant(·, 0,5) = aj[round(0,5 × 3)] = aj[round(1,5)] = aj[2] = 0,427 → affiché « rms 0,427″ ».
4. 3. La vraie médiane de 4 nombres est (aj[1] + aj[2]) / 2 = (0,257 + 0,427) / 2 = 0,342″ : la case affiche donc 0,427″, pas 0,342″ (voir divergences).
5. 4. Objet 2025 RS5 : 3 mesures dans une fenêtre de 0,15 h, aucune racine de Gauss ne converge → pas d'ajustement (ajustement.erreur).

**Algorithme : Méthode de Gauss (équation de Lagrange de degré 8) puis moindres carrés non linéaires robustes (Gauss-Newton) à 6 paramètres d'état, intégration numérique à N corps.** À partir de trois directions observées à trois instants, Gauss résout une équation de degré 8 pour la distance au Soleil, ce qui donne une première trajectoire. Puis on corrige cette trajectoire pour que l'écart aux mesures soit le plus petit possible, en recalculant à chaque essai la trajectoire sous l'attraction du Soleil et des planètes.

*Pourquoi lui :* Au-delà d'une journée, repartir d'une solution de 3 h faisait diverger l'ajustement ; Gauss sur trois mesures espacées (première, médiane, dernière) corrige ce défaut (src/trajectoires/initial.py:1-8, registry/additif_T1_2026-12-09.json).

| Alternative | Résultat | Pourquoi écartée |
|---|---|---|
| Repartir de la solution d'une fenêtre de 3 h | divergence observée (solution fausse d'environ 100°) | ajustement diverge ; test tests/test_initial.py::test_uf10_converge (2025 UF10, rms < 1″) |

*Référence :* Gauss, C. F., « Theoria motus corporum coelestium » (1809) ; Milani, A. et Gronchi, G., « Theory of Orbit Determination », Cambridge University Press (2010).

**Données.** source : results/labo.json › objets[].ajustement ; combien : 5 objets tentés, 4 aboutis ; 24 à 95 mesures par ajustement (résidus) ; periode : arc ajusté de 4,0 à 8,0 jours selon l'objet (arc_j) ; nettoyage : rejet des mesures dont χ > 3 × max(1 ; 1,4826 × médiane des χ) (pipeline/34_labo_donnees.py:169)

**Preuve.**

- code : `index.html:475-485 — noeudsChaine : orbite = 'rms ' + ang(med(aj.map(o => o.ajustement.rms_final)))`
- code : `index.html:280-281 — quant et med : med(a) = quant(tri(a), 0,5), donc le médian haut pour n pair`
- code : `pipeline/34_labo_donnees.py:156-172 — ajustement() : orbite_initiale, puis integre7, puis résidus`
- code : `src/trajectoires/initial.py:39-62 — orbite_initiale : Gauss sur trois mesures, ajuste7, garde le rms le plus bas`
- code : `src/trajectoires/orbite.py:157-185 — gauss() : équation de Lagrange de degré 8, ligne 170`
- test : `tests/test_initial.py::test_uf10_converge — l'orbite de départ par Gauss converge sur 2025 UF10 (arc de 4 jours, rms < 1″) ; exécuté pour cette fiche : réussi`
- sceau : non scellé (exploratoire) ; code de l'orbite gelé : sha256 de src/trajectoires/orbite.py = 7294318b…dee828bf (tag prereg-iter4)
- rejouer : `make labo`
- résultat : `results/labo.json`

**Hypothèses.**

- Le modèle de forces (Soleil, planètes, Lune, relativité du Soleil, pas de Yarkovsky) suffit sur 8 jours : raisonnable pour des corps de quelques centaines de mètres sur quelques jours ; l'effet de non-gravité n'est pas mesurable sur cet arc.

**Limites.**

- Un rms d'ajustement ne dit pas si la prédiction sera bonne : il mesure l'accord sur les points ajustés (docs/decouvertes.md M4 : le rms ne départage pas deux modèles proches).
- 4 objets seulement, dont un (2025 UQ4) avec un arc de 4,0 jours ; aucune statistique de dispersion n'est affichée.

**Questions du jury.**

- **Pourquoi 0,427″ et pas la médiane vraie 0,342″ ?** La fonction med() du site prend l'élément d'index round(0,5·(n−1)) de la liste triée. Pour n = 4, c'est le 3e (0,427), pas la moyenne du 2e et du 3e (0,342). La différence n'a pas de conséquence scientifique, mais le chiffre affiché n'est pas la médiane au sens usuel.
- **Un rms de 0,23 à 0,52″ est-il bon ?** Il est du niveau du bruit des mesures modernes : le rms d'Apophis sur 17 ans est 0,38″ (docs/eda.md), et le plancher σ de nos grilles est 0,5″. Un rms plus petit que le bruit annoncé peut aussi signaler un surajustement quand il y a peu de points : ici 24 à 95 résidus pour 6 paramètres libres.
- **Pourquoi 2025 RS5 est-il absent ?** Ses 3 mesures tiennent en 9 minutes (0,15 h) : l'équation de Lagrange n'a aucune racine physique utilisable (ajustement.erreur = « aucune racine de Gauss ne converge »). C'est un échec de méthode, déclaré dans la page par « 4 objets sur 5 ».
- **L'ajustement est-il fait avec ou sans les données de la prédiction (fuite) ?** Sans : l'arc ajusté est limité à 8 jours après la première mesure (L_j = 8), la vérité de la prédiction est une mesure postérieure. Le départ de l'ajustement vient de Gauss sur trois mesures de l'arc lui-même ; l'audit note une fuite négligeable si l'ajustement converge (constat 14).

### Étape 5 sur 5 · La prédiction (« 4,6 fois plus juste que le MPC en médiane sur 20 prédictions ») et tuile « Prédiction : nos pixels contre le MPC »

*graphique principal (case 5) et pour aller plus loin (tuile)* · identifiant `ch1-etape5-prediction-contre-mpc`

**En une phrase.** Pour un seul astéroïde, Cindygraber, l'orbite calculée avec nos positions prédit sa place future 4,6 fois mieux (en médiane, sur 20 instants jusqu'à 74 jours) que la même méthode nourrie des positions du MPC ; deux autres objets contredisent à moitié.

**Ce qui est calculé.** On ajuste une orbite sur 7 jours de nos positions mesurées sur les pixels, puis on la prolonge. On fait pareil avec les positions du MPC sur la même fenêtre. À chaque instant prédit, on divise l'erreur de l'orbite MPC par l'erreur de la nôtre ; la page affiche la médiane de ces 20 rapports.

**Formule.**

`r_i = err_MPC,i / err_nous,i ; chiffre = quant(r_i, 0,5), i = 1…20`

| Symbole | Sens |
|---|---|
| err_nous,i | distance (″) entre la position prédite avec nos pixels et la position JPL Horizons, à l'instant i |
| err_MPC,i | idem pour l'orbite nourrie des positions MPC |

**Pas à pas, avec nos valeurs.**

1. 1. orbite_pixels.json › prediction : 20 instants de J+8,93 à J+73,81 ; base_mpc.err_horizons : 20 valeurs.
2. 2. Premier instant : nous 0,2044″, MPC 0,7554″, rapport 3,70. Dernier : nous 82,37″, MPC 384,62″, rapport 4,67.
3. 3. 20 rapports triés ; quant(·, 0,5) = r[round(0,5 × 19)] = r[round(9,5)] = r[10] = 4,621 → « 4,6 fois ». Les 20 rapports sont > 1 (20 sur 20).
4. 4. Médianes des erreurs : nous 26,6″ contre MPC 123,0″, soit un rapport 4,62 (docs/decouvertes.md M25 : « 27″ contre 123″ »).
5. 5. Réplication préenregistrée sur 10 objets : 2 vont jusqu'au bout. Quintenmatsijs : nous 117,1″ contre MPC 230,3″ (nous meilleurs, ×1,97). Vaasa : nous 33,5″ contre MPC 13,6″ (le MPC meilleur, ×0,41). Verdict : non concluant.

**Algorithme : Ajustement d'orbite sur positions ZTF (Gauss + moindres carrés robustes) puis propagation à N corps, comparée à la même chaîne sur les positions MPC.** On construit deux orbites avec exactement la même chaîne mais deux jeux de positions : celles qu'on mesure sur les images, celles que le MPC a publiées. On compare leurs erreurs à des positions JPL Horizons.

*Pourquoi lui :* C'est la seule façon de répondre à « nos positions apportent-elles quelque chose ? » à chaîne d'orbite identique. Ici : oui sur 1 objet, ambigu sur 2.

| Alternative | Résultat | Pourquoi écartée |
|---|---|---|
| Joindre nos positions à celles du MPC | non testé dans le dépôt (proposé comme suite dans verdict_orbite_pixels) | non encore préenregistré |

*Référence :* Orbite : Milani et Gronchi (2010) ; vérité : service JPL Horizons (NASA JPL, Giorgini et al., 1996).

**Données.** source : results/orbite_pixels.json (objet Cindygraber, 7605) et results/orbite_pixels_replication.json ; combien : Cindygraber : 28 poses retenues sur 30, 6 positions ajustées, 23 positions MPC (5 stations), 20 instants prédits ; réplication : 10 objets tirés, 2 retenus ; periode : positions ZTF du 26/11/2025 (jd 2461005,96) ; ajustement sur 7 jours (jusqu'au 03/12/2025), prédictions jusqu'à J+73,8, soit le 08/02/2026 environ ; nettoyage : poses avec seeing ≤ 3″ ; détection à 4,5 σ ; au moins 6 positions exigées pour la réplication

**Preuve.**

- code : `index.html:367-373 — orbiteStats() : rows, rat, médiane, gagne`
- code : `index.html:486-503 — vueEnsemble : tuile 5`
- code : `pipeline/42_orbite_depuis_pixels.py — suivi d'un objet jusqu'à la prédiction`
- code : `pipeline/43_replication_orbite_pixels.py — réplication préenregistrée sur 10 objets`
- test : `Aucun test dédié ; tests/test_verdicts.py et test_registre.py protègent les règles de lecture et les empreintes`
- sceau : Cindygraber : non scellé (exploratoire, UN objet). Réplication : registry/verdict_orbite_pixels_2026-12-09.json (tag verdict-orbite-pixels) + registry/resultat_reprise_orbite_pixels_2026-12-09.json (tag additif-orbite-pixels-reprise)
- rejouer : `.venv/bin/python pipeline/42_orbite_depuis_pixels.py ; pipeline/43_replication_orbite_pixels.py (long, réseau)`
- résultat : `results/orbite_pixels.json ; results/orbite_pixels_replication.json`

**Hypothèses.**

- La vérité Horizons est indépendante de nos deux chaînes ; la même chaîne d'orbite est appliquée aux deux jeux de positions : le rapport isole l'effet des positions.

**Limites.**

- UN objet pour le chiffre 4,6 ; les 20 instants prédits sont fortement corrélés (une seule orbite).
- Deux autres objets : H1 non concluante (2 sur 10 vont au bout, 6 exigés). Le médian des deux est ×1,12 (orbite_replication.json).
- Le MPC n'a que 23 positions de 5 stations contre nos 6 positions d'une station : l'avantage peut venir de la répartition dans le temps.

**Questions du jury.**

- **Quelle est la probabilité que ce 4,6 soit du hasard ?** Non calculable : 20 instants d'UNE orbite ne sont pas 20 observations indépendantes. L'unité statistique serait l'objet ; avec 3 objets (×4,6, ×1,97, ×0,41) le dépôt refuse de conclure (wilcoxon_p_unilateral = null).
- **Pourquoi la tuile ne mentionne-t-elle pas Vaasa, où le MPC gagne ?** La tuile dit « un seul objet, Cindygraber » ; Vaasa est dans le texte de réponse du chapitre 1 (« 3 objets, rien n'est validé ») et dans le chapitre 7. Le chiffre 4,6 reste celui de l'objet exploratoire : à lire comme une piste.
- **Le MPC avait-il de meilleures données que vous ?** Le MPC avait 23 positions de 5 stations (rms 0,0807″) contre 6 positions chez nous (rms 0,0127″ sur l'ajustement). Notre ajustement est plus serré sur ses propres points ; la prédiction à J+74 est 4,6 fois meilleure. Avec aussi peu de points, un rms de 0,0127″ pour 6 positions est une valeur de surajustement possible : non testé hors échantillon.
- **Pourquoi la médiane des rapports et pas le rapport des médianes ?** Les deux donnent presque le même chiffre ici : 4,62 contre 4,62 (123,0 / 26,6). Le choix est de présentation.

### Tuile « Erreur de la loi de précision » (×2,7 ; écart médian de la loi v2 · 1 839 cellules, 179 objets)

*pour aller plus loin (tuile)* · identifiant `ch1-tuile-erreur-loi`

**En une phrase.** La formule qui annonce « de combien on se trompe » se trompe elle-même d'un facteur 2,7 en médiane : si elle annonce 10″, la vraie erreur est, une fois sur deux, entre 3,6″ et 27″.

**Ce qui est calculé.** La loi de précision v2 prédit l'erreur d'une prédiction à partir de la durée observée et de l'horizon. Pour chaque cas (objet × horizon, appelé cellule) on compare l'erreur prédite à l'erreur réelle en échelle logarithmique ; la médiane de ces écarts est 0,4386 dex, soit un facteur 2,745.

**Formule.**

`écart = |log10(erreur_loi) − log10(erreur_réelle)| ; médiane sur 1 839 cellules ; facteur = 10^médiane`

| Symbole | Sens |
|---|---|
| cellule | un couple (objet, classe d'horizon) avec l'erreur médiane réelle observée |
| v2 figée | loi dont les coefficients ont été gelés avant le test : erreur ≈ √(0,42″² + (2,1″ × H^1,60 / L^1,58)²) |

**Pas à pas, avec nos valeurs.**

1. 1. tournoi_lois.json : cellules = 1839, objets = 179.
2. 2. Modèle « loi v2 figée (scellée) » : écart_abs_median = 0,4386 dex, IC 95 % [0,4137 ; 0,4765], facteur_2 = 0,3578, facteur_10 = 0,8184, biais = -0,007 dex.
3. 3. 10^0,4386 = 2,745 → « ×2,7 ».
4. 4. Comparaison : modèle nul (médiane par horizon) = 1,193 dex, soit un facteur 15,6 : la loi est 2,72 fois plus juste sur l'échelle logarithmique.
5. 5. Part à un facteur 2 : 35,8 % des cellules ; à un facteur 10 : 81,8 %.

**Algorithme : Régression log-log à 3 paramètres a, b, c (loi v2) avec plancher ; tournoi de 7 modèles par validation croisée.** La loi est une formule qui relie l'erreur à H (horizon) et L (durée observée) : plus on prédit loin ou plus on a observé peu longtemps, plus l'erreur grandit, jusqu'à un plancher dû au bruit des mesures. Le tournoi compare cette formule à des variantes et à du gradient boosting.

*Pourquoi lui :* Aucun des 6 autres modèles ne fait mieux de façon prouvée : v2 figée 0,439 dex, meilleur candidat 0,418 (gain −0,008 à +0,054, non prouvé), gradient boosting 0,422, modèle nul 1,193 (docs/decouvertes.md M23). Dans le temps et en extrapolation de durée, v2 figée reste stable (0,379 à 0,464) alors que le boosting s'effondre (0,968).

| Alternative | Résultat | Pourquoi écartée |
|---|---|---|
| Gradient boosting (5 variables) | 0,422 dex (validation croisée par objet) mais 0,968 en extrapolation de durée | échoue dans le temps et en extrapolation (docs/cross-contre-temps.md) |
| v2 réajustée | 0,4549 dex | pas meilleure que la v2 figée (gain non significatif) |
| Modèle nul | 1,193 dex | référence à battre |

*Référence :* Pour l'idée du modèle log-log : régression linéaire sur les logarithmes ; pour le boosting : Friedman, J. H., « Greedy function approximation: a gradient boosting machine », Annals of Statistics 29(5), 1189-1232 (2001).

**Données.** source : results/tournoi_lois.json › resultats (produit par pipeline/41_tournoi_lois.py) ; combien : 1 839 cellules, 179 objets ; periode : objets découverts à l'automne 2025 ; mesures jusqu'à début 2026 ; nettoyage : cellules avec arc > 0 ; trois phases réunies (apprentissage, test, réplication)

**Preuve.**

- code : `index.html:486-503 — vueEnsemble : tuile 4, dex = 10^v2.ecart_abs_median`
- code : `pipeline/41_tournoi_lois.py — tournoi exploratoire (plis 10, graine 2026, bootstrap 2000)`
- code : `pipeline/26_loi_precision.py et 31_verdict_loi.py — loi v2 et verdict scellé`
- test : `tests/test_registre.py et test_gel.py — empreintes des sceaux de la loi ; aucun test du calcul de l'écart médian`
- sceau : la loi v2 est scellée (registry/loi_precision_v2_scellee_2026-12-09.json, tag loi-precision-v2-scellee) ; le chiffre 0,4386 vient d'un tournoi non scellé (« exploratoire, non scellé » dans config.source)
- rejouer : `make loi puis .venv/bin/python pipeline/41_tournoi_lois.py`
- résultat : `results/tournoi_lois.json`

**Hypothèses.**

- Les erreurs sont comparables d'un objet à l'autre : faux en partie, la moitié de la variance des résidus est entre objets (M23).

**Limites.**

- La loi est réfutée selon notre règle à la réplication (65,4 % des cellules à un facteur 2 < 70 %) ; elle donne un ordre de grandeur, pas l'erreur d'un objet.
- Le tournoi réunit apprentissage, test et réplication : la v2 figée n'y est pas « apprise », mais les 60 objets d'apprentissage ont servi à la fixer.

**Questions du jury.**

- **Un facteur 2,7 est-il une bonne loi ?** C'est un ordre de grandeur : à un facteur 10, 81,8 % des cellules sont correctes ; à un facteur 2, 35,8 %. La loi est 2,7 fois plus juste que le modèle nul (0,439 contre 1,193 dex). Le dépôt la dit « à un facteur 10 près dans trois cas sur quatre, pas à un facteur 2 ».
- **35,8 % à un facteur 2, alors que le verdict scellé parle de 75,9 % puis 65,4 % ?** Ce ne sont pas les mêmes mesures : le verdict compare les médianes de cellule d'objets du jeu de test, ce tournoi compare chaque cellule de 179 objets. Le tournoi dit 0,358 pour la v2 figée, le verdict de test 0,759, celui de réplication 0,654. Les trois ne s'additionnent pas ; la page n'explique pas cette différence.
- **Pourquoi appeler cela une « loi » ?** Parce qu'elle tient en une formule et prédit hors échantillon à l'ordre de grandeur. Une loi physique serait exacte ; celle-ci est empirique (ajustement sur 903 points, R² = 0,83) et non validée selon le critère interne de réplication.

### Quatre repères pour les unités (1″ ≈ une pièce de 2 cm à 4,1 km ; la Lune ≈ 0,5° ; « facteur 2,7 » et dex ; 80 % = 8 fois sur 10)

*graphique principal (bloc sous la chaîne)* · identifiant `ch1-reperes-unites`

**En une phrase.** Quatre traductions pour ne pas se perdre : une seconde d'arc est l'angle sous lequel on voit une pièce de 2 cm à 4 km, la Lune fait un demi-degré, un dex multiplie par 10, et 80 % veut dire 8 fois sur 10.

**Ce qui est calculé.** Ce sont des conversions d'unités. La distance de la pièce vient de la formule d'un petit angle : taille / angle (en radians). Les autres sont des définitions.

**Formule.**

`distance = taille / angle(rad) = 0,02 m / (1″ × π/648000) ; 1° = 3 600″ ; facteur = 10^dex ; p % = p/10 « fois sur 10 »`

| Symbole | Sens |
|---|---|
| 1″ (rad) | π / 648 000 = 4,8481 × 10⁻⁶ radian |
| 648 000 | nombre de secondes d'arc dans π radians (180° × 3 600″) |

**Pas à pas, avec nos valeurs.**

1. 1. 1″ = π / 648 000 = 4,848137 × 10⁻⁶ rad.
2. 2. Distance = 0,02 m / 4,848137 × 10⁻⁶ = 4 125,3 m = 4,13 km → « 4,1 km » (index.html:293-294, distPiece).
3. 3. 1° = 60′ = 3 600″ (définition) ; la Lune fait environ 0,5° (0,52° en moyenne), soit 1 800″ (index.html:296).
4. 4. Facteur 2,7 = 10^0,43 = 2,692 ; la valeur réelle 0,4386 dex donne 2,745 : arrondi identique (2,7). Le 0,43 du repère est écrit en dur dans la page.
5. 5. 80 % = 8/10 : sur10(x) = round(10 × x) « fois sur 10 » (index.html:299-305).

**Algorithme : Approximation des petits angles.** Pour un angle très petit, l'angle en radians est le rapport entre la taille de l'objet et sa distance. On l'utilise pour dire à quelle distance une pièce de 2 cm paraît aussi petite qu'1″.

*Pourquoi lui :* Pour 1″ (4,8 × 10⁻⁶ rad), tan x et x sont égaux à 10⁻¹⁷ près : l'approximation est exacte à toute précision utile.

| Alternative | Résultat | Pourquoi écartée |
|---|---|---|
| Repère sans unité (« un cheveu à 10 m ») | non mesuré | le repère de la pièce est vérifiable par calcul |

*Référence :* Trigonométrie élémentaire ; définition de l'unité astronomique (UAI 2012) : 149 597 870 700 m.

**Données.** source : constantes : π, définition de la seconde d'arc ; 0,43 dex en dur dans index.html:1326 ; combien : sans objet ; periode : sans objet ; nettoyage : sans objet

**Preuve.**

- code : `index.html:293-295 — PIECE_M = 0,02 / (π/648000) = 4 125 m ; distPiece(m)`
- code : `index.html:296-297 — piece(s) et lune(s) : traductions pour les petits et grands angles`
- code : `index.html:1323-1327 — bloc « Quatre repères pour les unités »`
- code : `index.html:1131 (glossaire arcsec) — « 1″ ≈ une pièce de 2 cm vue à 4 km »`
- test : `aucun test (constantes) ; calcul refait pour cette fiche : 4 125,3 m`
- sceau : sans objet (définitions)
- rejouer : `python3 -c "import math; print(0.02/(math.pi/648000))"`
- résultat : `4125,3 m`

**Hypothèses.**

- La pièce de 2 cm est l'euro de 2 cm (23,25 mm = 2,3 cm en réalité) : un ordre de grandeur, pas un étalon.

**Limites.**

- Le glossaire écrit « 4 km », la page calcule 4,1 km : deux arrondis du même 4 125 m.
- Le repère « 0,43 dex » est figé ; si la loi change, il ne se met pas à jour.

**Questions du jury.**

- **1″ vaut-il bien 4,8 microradians ?** Oui : π / 648 000 = 4,8481 × 10⁻⁶ rad. Une pièce de 2 cm à 4 125 m en est vue sous cet angle.
- **Pourquoi « 0,5° » pour la Lune ?** Diamètre apparent moyen 0,52° (entre 0,49° et 0,56° selon la distance Terre-Lune). La page donne un ordre de grandeur ; la fonction lune(s) calcule s/1 800, donc la Lune vaut 1 800″ dans la page.
- **Un dex, c'est bien un facteur 10 ?** Oui : 1 dex = log10 de 10. Les écarts de la loi sont donnés en facteur d'abord : 0,4386 dex = 10^0,4386 = 2,745.
