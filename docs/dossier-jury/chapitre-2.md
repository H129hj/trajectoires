# Chapitre 2 : Les données et leur nettoyage

9 fiches. Écrites et vérifiées contre le code par un agent en lecture seule, fusionnées par l’orchestratrice. Les corrections faites après coup sont dans [ecarts.md](ecarts.md), qui fait foi.

### La réponse du chapitre 2 : « Sur N mesures reçues pour <objet>, E sont écartées avant tout calcul » (et le format MPC 80 colonnes)

*texte « La réponse » (haut du chapitre 2)* · identifiant `ch2-mesures-recues-format-mpc80`

**En une phrase.** Les observatoires du monde envoient leurs positions au MPC dans un format ancien : une ligne de 80 caractères par mesure ; notre code lit chaque ligne colonne par colonne et en jette certaines avant tout calcul.

**Ce qui est calculé.** La page n'y calcule rien : elle lit nettoyage.total (lignes reçues) et nettoyage.gardees (lignes lues par le code) dans labo.json et affiche la différence. Ces deux nombres sortent de pipeline/34_labo_donnees.py, qui relit le fichier brut du MPC ligne par ligne. Chaque ligne donne la date, deux angles (ascension droite et déclinaison) et le code de la station qui a mesuré.

**Formule.**

`écartées = total − gardées ;  part = écartées / total  ;  date TT = date UTC + (TAI−UTC + 32,184 s) ;  RA(°) = 15·(h + min/60 + s/3600) ;  Dec(°) = ±(d + ′/60 + ″/3600)`

| Symbole | Sens |
|---|---|
| total | nombre de lignes de 80 caractères (ou plus) reçues du MPC pour l'objet |
| gardées | lignes acceptées par lire_obs80 : type de mesure autorisé et station dotée de coordonnées |
| UTC, TT | UTC : heure civile ; TT : temps terrestre, l'échelle de temps des éphémérides ; en 2025 TT − UTC = 37 s + 32,184 s = 69,184 s |
| RA, Dec | ascension droite (longitude céleste, 15° par heure) et déclinaison (latitude céleste), en degrés |

**Pas à pas, avec nos valeurs.**

1. 1. Ce que le MPC envoie : pour chaque objet, un texte (champ OBS80) avec une ligne par mesure. Première ligne de 2025 UV (80 caractères exactement) : «      K25U00V* C2025 10 16.58116103 52 41.591-06 29 28.90         21.38wX~9DOCF52 ».
2. 2. Lecture par colonnes (indices Python 0-based du code, colonnes MPC 1-based entre parenthèses) :  [5:12] (6-12) « K25U00V » = désignation provisoire empaquetée = 2025 UV ;  [12] (13) « * » = ligne de découverte ;  [14] (15) « C » = type de mesure (C = caméra CCD) ;  [15:19] (16-19) « 2025 » ;  [20:22] (21-22) « 10 » ;  [23:32] (24-32) « 16.581161 » = jour du mois avec fraction ;  [32:44] (33-44) « 03 52 41.591 » = ascension droite ;  [44:56] (45-56) « -06 29 28.90 » = déclinaison ;  [65:70] (66-70) « 21.38 » magnitude, [70] « w » bande, [71] « X » code du catalogue de référence ;  [77:80] (78-80) « F52 » = station.
3. 3. Date : jd_cal(2025, 10, 16,58116103) = 2460965,08116103 (jour julien UTC). On y ajoute (37 + 32,184) / 86 400 = 0,000800741 j → 2460965,081962 = labo.json › objets[0].t0_jd (2460965,081962 : identique).
4. 4. Angles : RA = (3 + 52/60 + 41,591/3600) × 15 = 58,173296° ; Dec = −(6 + 29/60 + 28,90/3600) = −6,491361°. Le JSON porte obs[0] = [0.0, 58.1733, −6.49136, 'F52', 'ok'] : identique (arrondi à 5 décimales).
5. 5. Types de ligne présents dans les 5 fichiers : 2025 UV : C 54, B 3 ; 2025 UQ4 : C 81 ; 2025 SE4 : C 42, B 4 ; 2025 RS5 : C 83 ; 2025 SW : C 174, B 116, V 24, v 24 (recompté pour cette fiche à partir de data/raw/obs_2025_*.json).
6. 6. Règle d'écartement (src/trajectoires/orbite.py:83) : une ligne est écartée si son type [14] est l'un de s S r R v V x X, ou si la station [77:80] n'a pas de constantes de parallaxe dans ObsCodes.html (2 712 codes sur 2 743 en ont). Si les angles ne se lisent pas (ValueError), elle est aussi ignorée.
7. 7. Résultat par objet (total / gardées / écartées) : 2025 UV 57 / 57 / 0 ; 2025 UQ4 81 / 81 / 0 ; 2025 SE4 46 / 46 / 0 ; 2025 RS5 83 / 83 / 0 ; 2025 SW 338 / 290 / 48. Pour l'objet affiché par défaut, 2025 UV : « Les 57 mesures reçues pour 2025 UV sont toutes gardées pour le calcul ».

**Algorithme : Lecture à colonnes fixes du format MPC 80 colonnes, conversion d'échelle de temps UTC → TT, filtrage par type de ligne et par station.** Le format 80 colonnes date des cartes perforées : chaque information occupe des colonnes précises, donc il suffit de découper la ligne aux bons endroits. Le code découpe, convertit la date (en jour julien, un simple compteur de jours) et les angles (en radians), puis écarte les lignes dont le type signale une mesure qu'il ne sait pas exploiter.

*Pourquoi lui :* C'est le seul champ rempli par l'interface du MPC : ADES_DF, OBS_DF et XML valent null dans tous les fichiers, donc le format ADES (qui porte les incertitudes) n'était pas disponible (docs/eda.md §1). Le découpage à colonnes fixes est exact pour ces fichiers : 0 ligne illisible parmi les 10 891 d'Apophis, aucune ligne de moins de 80 caractères.

| Alternative | Résultat | Pourquoi écartée |
|---|---|---|
| Format ADES (Astrometry Data Exchange Standard) | champ vide (null) dans les 21 fichiers testés ; taux de remplissage 0 % | non disponible via l'interface utilisée ; il aurait porté des incertitudes par mesure |
| Bibliothèque astropy / astroquery pour lire le MPC | non mesuré dans le dépôt | le projet reconstruit la lecture de zéro (décision D-01) |

*Référence :* Documentation du format : « MPC 80-column Observation Format », Minor Planet Center. Le dépôt n'a pas pu télécharger la page du MPC (HTTP 403, docs/eda.md) : les libellés des types de ligne sont repris de mémoire par l'EDA, non vérifiés à la source.

**Données.** source : data/raw/obs_2025_<objet>.json (champ OBS80), réponse de l'API get-obs du MPC (https://data.minorplanetcenter.net/api/get-obs), téléchargée puis figée par obs_objet (src/trajectoires/corps_neuf.py:16-25) ; stations : data/raw/ObsCodes.html ; combien : 605 lignes pour 5 objets ; 57, 81, 46, 83, 338 lignes ; periode : septembre à décembre 2025 ; nettoyage : écartement des types s S r R v V x X et des stations sans parallaxe ; aucune ligne de moins de 80 caractères n'a été rencontrée

**Preuve.**

- code : `src/trajectoires/orbite.py:80-95 — lire_obs80 : découpage des colonnes et écartement (ligne 83)`
- code : `src/trajectoires/orbite.py:67-71 — jd_cal : date calendaire → jour julien`
- code : `src/trajectoires/orbite.py:60-66 — tt_moins_utc : secondes intercalaires puis + 32,184 s`
- code : `pipeline/34_labo_donnees.py:28-60 — nettoyage() : total, gardées, rejets par motif`
- code : `index.html:1336-1352 — chDonnees : phrase de réponse (rep) et « Raisons des mesures écartées »`
- test : `tests/test_temps.py::test_j2000 — jd_cal(2000, 1, 1,5) = 2451545,0 (exécuté : réussi)`
- test : `tests/test_temps.py::test_tt_moins_utc_depuis_2017 — TT − UTC = 69,184 s en 2021 (idem en 2025)`
- test : `aucun test de lire_obs80 ni de nettoyage() : recompte fait à la main pour cette fiche (lignes ≥ 80 caractères, types, lignes lues = 57, 81, 46, 83, 290 ; identique au JSON)`
- sceau : non scellé (exploratoire) pour labo.json ; la lecture lire_obs80 appartient à src/trajectoires/orbite.py, gelé (sha256 7294318b…dee828bf, tag prereg-iter4)
- rejouer : `make labo (labo.json) ; make eda pour les statistiques de lignes d'Apophis et des 20 objets du banc`
- résultat : `results/labo.json ; results/eda/eda_resume.json`

**Hypothèses.**

- Une ligne = une mesure : vrai pour les types C et B, faux pour V/v, S/s, R/r où une mesure occupe deux lignes. Le comptage « total » est donc un nombre de lignes.
- UTC − UT1 est négligé (moins de 0,9 s) : sur la position de la station, moins d'un demi-kilomètre, négligeable devant les distances en jeu (≥ 150 000 km) ; effet non mesuré dans le dépôt.

**Limites.**

- Le total n'est pas le nombre de mesures : 2025 SW compte 338 lignes pour 314 mesures distinctes (24 mesures d'observateur mobile sur deux lignes).
- Aucune incertitude par mesure n'est fournie : le modèle de bruit (σ = 0,5″) est une hypothèse du code, pas une donnée.
- Les 605 lignes sont ce que le MPC avait en décembre 2025 ; les objets continuent d'être observés.

**Questions du jury.**

- **Comment savez-vous que la lecture par colonnes est correcte ?** Par un contrôle de bout en bout fait pour cette fiche : la ligne 1 de 2025 UV, lue à la main, donne RA 58,173296° et Dec −6,491361° et le jour julien TT 2460965,081962, exactement les valeurs de labo.json (obs[0] et t0_jd). L'EDA a de plus vérifié sur Apophis que 0 ligne n'est illisible. En revanche il n'existe pas de test unitaire de lire_obs80 : non prouvé par test.
- **Pourquoi TT et pas UTC ?** Les éphémérides du JPL (DE440s) sont tabulées en temps dynamique, proche de TT. Un décalage de 69 s sur un astéroïde qui bouge de 1,8°/jour fausserait la position de 5,2″ (1,8° × 3 600 / 86 400 × 69) : plus de dix fois le bruit de mesure.
- **Les secondes intercalaires sont-elles à jour ?** La table du code s'arrête au 01/01/2017 (37 s). Aucune seconde intercalaire n'a été ajoutée depuis, à la connaissance de l'EDA (docs/eda.md, anomalies) ; si une l'était, toutes les dates postérieures seraient décalées d'une seconde. Test : test_tt_moins_utc_depuis_2017.
- **Le MPC garantit-il que toutes les lignes sont des mesures de qualité ?** Non. L'EDA a trouvé un biais de +1,39″ en ascension droite sur 122 mesures de la station 217 qui passent tous les filtres (docs/eda.md §3), 31 stations sur 61 ont un biais moyen à plus de 5 erreurs types, et 16 % des écarts entre mesures d'une même station font moins d'une minute. Le nettoyage de cette fiche ne traite que le format, pas la qualité.

### Tuile « Mesures gardées » (ex. 57 sur 57 reçues · 100,0 %)

*tuile (en haut du chapitre 2, dans « Pour aller plus loin »)* · identifiant `ch2-tuile-mesures-gardees`

**En une phrase.** Le nombre de lignes de mesure que le code accepte pour calculer, avec sa part des lignes reçues.

**Ce qui est calculé.** La page prend nettoyage.gardees pour l'objet choisi et le compare à nettoyage.total. Ce n'est pas un recomptage de la page : c'est le nombre de lignes renvoyées par lire_obs80, écrit dans le JSON.

**Formule.**

`gardées = nombre de lignes acceptées par lire_obs80 ;  part = gardées / total`

| Symbole | Sens |
|---|---|
| gardées | lignes qui servent réellement aux calculs (grille, ajustement) |
| total | lignes de 80 caractères reçues |

**Pas à pas, avec nos valeurs.**

1. Valeurs par objet (gardées / total · part) : 2025 UV 57 / 57 · 100,0 % ; 2025 UQ4 81 / 81 · 100,0 % ; 2025 SE4 46 / 46 · 100,0 % ; 2025 RS5 83 / 83 · 100,0 % ; 2025 SW 290 / 338 · 85,8 %.
2. 1. Objet par défaut 2025 UV : 57 / 57 = 100,0 %.
3. 2. 2025 SW : 290 / 338 = 85,8 % (338 − 48 lignes de type V ou v).
4. 3. Attention : pour 2025 SW la frise et le ciel montrent 289 mesures bleues, pas 290 : une mesure est marquée « quasi-doublon » dans obs mais reste comptée dans gardées (voir fiche des motifs).

**Algorithme : Comptage après lire_obs80.** Compte les lignes qui passent le filtre de format. Voir la fiche « Mesures reçues ».

*Pourquoi lui :* Le filtre n'écarte que ce que le code ne sait pas lire correctement : il n'évalue pas la qualité d'une mesure.

| Alternative | Résultat | Pourquoi écartée |
|---|---|---|
| Rejet de mesures aberrantes par la statistique (résidus) | fait plus tard, pendant l'ajustement : règle χ > 3 × max(1 ; 1,4826 × médiane) (pipeline/34_labo_donnees.py:169) | n'est pas du nettoyage de format ; pas appliqué avant la grille |

**Données.** source : results/labo.json, écrit par pipeline/34_labo_donnees.py (le fichier lu par la page, artifacts-pages/laboratoire/labo.json, est identique : comparaison des deux JSON faite, égalité exacte). Mesures brutes : data/raw/obs_2025_UV.json, _UQ4, _SE4, _RS5, _SW (réponses du MPC, champ OBS80). ; combien : 5 objets (2025 UV, 2025 UQ4, 2025 SE4, 2025 RS5, 2025 SW) ; 605 lignes MPC reçues au total, 557 lues par le code. ; periode : Mesures de septembre à décembre 2025 : 2025 UV du 16/10/2025 au 24/12/2025 ; 2025 UQ4 du 20/10/2025 au 25/12/2025 ; 2025 SE4 du 21/09/2025 au 24/10/2025 ; 2025 RS5 du 13/09/2025 au 16/12/2025 ; 2025 SW du 17/09/2025 au 03/11/2025. ; nettoyage : Voir la fiche « Mesures reçues » du chapitre 2 : lire_obs80 (src/trajectoires/orbite.py:80-95) écarte les lignes de type S, s, R, r, V, v, X, x et celles dont la station n'a pas de constantes de parallaxe ; les quasi-doublons sont repérés (pipeline/34_labo_donnees.py:47-52) mais PAS retirés du calcul.

**Preuve.**

- code : `index.html:529-552 — vueDonnees : tuile « Mesures gardées » (gar = n.gardees si numérique, sinon ok.length)`
- code : `pipeline/34_labo_donnees.py:59-60 — gardees = len(o), o = sortie de obs_objet`
- test : `aucun test de ce comptage ; recompte indépendant fait pour cette fiche sur data/raw : 57, 81, 46, 83, 290 lignes lues, égales au JSON`
- sceau : non scellé (exploratoire)
- rejouer : `make labo`
- résultat : `results/labo.json › objets[].nettoyage.gardees`

**Hypothèses.**

- Une ligne acceptée est une mesure utilisable : vrai au sens du format, pas de la qualité (biais de station, voir EDA).

**Limites.**

- Le chiffre ne dit rien de la qualité des mesures ni de leur indépendance : 8 118 mesures d'Apophis forment environ 1 076 paquets (sessions) (docs/eda.md §2).
- Pour 2025 SW, la tuile (290) et le graphique (289 points bleus) ne coïncident pas.

**Questions du jury.**

- **Pourquoi 100 % de mesures gardées pour 2025 UV : n'y a-t-il aucune mauvaise mesure ?** Aucune ligne n'est écartée PAR LE FORMAT ; les erreurs réelles restent dans les données. L'EDA montre que des biais de station de plusieurs erreurs types traversent tous les filtres (station 217 : +1,39″ sur 122 mesures d'Apophis).
- **Gardée signifie-t-elle utilisée par l'orbite ?** Presque : les fenêtres de 3 h et 24 h utilisent les mesures dont t ≤ t₀ + fenêtre ; l'ajustement 8 jours applique en plus un rejet statistique (résidus χ > 3 × l'écart robuste). Pour 2025 SW, 95 mesures entrent dans l'ajustement de 8 jours.
- **La part gardée dépend-elle de l'objet choisi ?** Oui : 100 % pour quatre objets, 85,8 % pour 2025 SW. Le chiffre par défaut (100 %) donne une image trop rose du nettoyage ; il faut changer d'objet pour voir un rejet.

### Tuile « Mesures écartées » (ex. 0 écartées · aucun motif de rejet ; ou 48 : autre mobile : 48 · quasi-doublons : 1)

*tuile (chapitre 2, dans « Pour aller plus loin »)* · identifiant `ch2-tuile-mesures-ecartees`

**En une phrase.** Le nombre de lignes que le code jette avant tout calcul, avec la liste des raisons.

**Ce qui est calculé.** écartées = total − gardées. La liste des raisons reprend les compteurs nettoyage.rejets (satellite, mobile, supprimée) et quasi_doublons, triés du plus grand au plus petit, ceux à zéro étant masqués.

**Formule.**

`écartées = total − gardées ;  raisons : rejets.satellite, rejets.mobile, rejets.supprimee, quasi_doublons`

| Symbole | Sens |
|---|---|
| satellite | lignes de type S ou s : mesures faites depuis un engin spatial |
| mobile | lignes de type V ou v : observateur qui se déplace |
| supprimée | lignes de type X ou x : mesure marquée comme supprimée |
| quasi-doublon | deux mesures de la même station à moins de 60 s et 5″ l'une de l'autre |

**Pas à pas, avec nos valeurs.**

1. Écartées (total − gardées) par objet : 2025 UV 0 ; 2025 UQ4 0 ; 2025 SE4 0 ; 2025 RS5 0 ; 2025 SW 48.
2. 1. 2025 SW : 338 − 290 = 48 ; rejets = {mobile : 48, satellite : 0, supprimée : 0} ; quasi_doublons = 1 → la tuile écrit « autre mobile : 48 · quasi-doublons : 1 ».
3. 2. 48 + 1 = 49 ≠ 48 : le quasi-doublon (mesure M32 au jour 6,76259) n'est pas retiré, il reste dans les 290 gardées. La tuile met donc côte à côte deux choses de nature différente (voir divergences).
4. 3. Les 48 lignes mobiles = 24 mesures V + 24 lignes v de position d'observateur : 24 mesures réelles perdues, pas 48.
5. 4. Sur les quatre autres objets : 0 écartée, la tuile affiche « aucun motif de rejet ».

**Algorithme : Filtrage par type de ligne (lire_obs80) et repérage de quasi-doublons par seuils de temps et d'angle.** Voir la fiche « Gardées et écartées, par motif » : elle détaille satellite, mobile, supprimée et quasi-doublon.

*Pourquoi lui :* Les mêmes raisons que dans la fiche des motifs.

**Données.** source : results/labo.json, écrit par pipeline/34_labo_donnees.py (le fichier lu par la page, artifacts-pages/laboratoire/labo.json, est identique : comparaison des deux JSON faite, égalité exacte). Mesures brutes : data/raw/obs_2025_UV.json, _UQ4, _SE4, _RS5, _SW (réponses du MPC, champ OBS80). ; combien : 5 objets (2025 UV, 2025 UQ4, 2025 SE4, 2025 RS5, 2025 SW) ; 605 lignes MPC reçues au total, 557 lues par le code. ; periode : Mesures de septembre à décembre 2025 : 2025 UV du 16/10/2025 au 24/12/2025 ; 2025 UQ4 du 20/10/2025 au 25/12/2025 ; 2025 SE4 du 21/09/2025 au 24/10/2025 ; 2025 RS5 du 13/09/2025 au 16/12/2025 ; 2025 SW du 17/09/2025 au 03/11/2025. ; nettoyage : Voir la fiche « Mesures reçues » du chapitre 2 : lire_obs80 (src/trajectoires/orbite.py:80-95) écarte les lignes de type S, s, R, r, V, v, X, x et celles dont la station n'a pas de constantes de parallaxe ; les quasi-doublons sont repérés (pipeline/34_labo_donnees.py:47-52) mais PAS retirés du calcul.

**Preuve.**

- code : `index.html:529-552 — vueDonnees : motifs = [['Satellite artificiel', rej.satellite], ['Autre mobile', rej.mobile], …] puis tuile « Mesures écartées »`
- code : `pipeline/34_labo_donnees.py:36-46 — motifs et compteurs de rejets`
- code : `pipeline/34_labo_donnees.py:47-52 — quasi-doublons : même station, Δt < 60 s, séparation < 5″`
- code : `configs/labo.json:5-8 — doublon_s = 60, doublon_arcsec = 5`
- test : `aucun test ; recompte indépendant fait pour cette fiche (types de ligne de data/raw/obs_2025_SW.json : V 24, v 24)`
- sceau : non scellé (exploratoire)
- rejouer : `make labo`
- résultat : `results/labo.json › nettoyage`

**Hypothèses.**

- Écarter les lignes V/v/S/s coûte peu : on en perd 24 sur 314 dans le seul objet touché.

**Limites.**

- Le libellé « Satellite artificiel » de la page prête à confusion : il s'agit de mesures faites DEPUIS un satellite (ex. TESS, WISE, NEOSSat), pas d'un satellite qui passerait dans l'image.
- radar (R/r) et « station inconnue » seraient comptés dans rejets mais n'apparaissent pas dans la liste des raisons de la page.

**Questions du jury.**

- **Pourquoi 48 + 1 ≠ 48 ?** Parce que le quasi-doublon n'est pas écarté : il est signalé (statut quasi_doublon dans obs) et conservé dans gardées. La tuile somme des raisons qui n'ont pas la même nature. Le chiffre fiable des écartées est 48 lignes (24 mesures).
- **Pourquoi écarter ces mesures plutôt que les lire ?** Pour les lire il faudrait la 2e ligne (position de l'observateur mobile : ex. 254,05° E, +35,52°, 0 m) que lire_obs80 ne traite pas. Le JPL en utilise 309 pour 2025 SW, nous 290 (docs/eda.md §1). Coût mesuré : 24 mesures ; effet sur l'orbite non mesuré.
- **Un biais de sélection est-il introduit ?** Les mesures mobiles de 2025 SW (station 270, réseau de télescopes de particuliers) sont écartées au profit des stations fixes : biais possible vers les observatoires professionnels, non mesuré. Dans les fenêtres de 3 h et 24 h de 2025 SW, aucune mesure mobile n'entre (la première est au jour 6,13).

### Tuile « Stations » (ex. 8 · la station F52 fournit 25 % des mesures) et notion de station

*tuile (chapitre 2, dans « Pour aller plus loin »)* · identifiant `ch2-tuile-stations`

**En une phrase.** Une station est un observatoire identifié par un code de trois caractères ; la tuile compte combien de stations différentes ont mesuré l'astéroïde et quelle part a fournie la plus active.

**Ce qui est calculé.** La page lit nettoyage.stations (un dictionnaire code → nombre de mesures gardées), compte les clés, trie par nombre de mesures et divise la première par la somme.

**Formule.**

`N_stations = nombre de clés de nettoyage.stations ;  part_max = n(station la plus active) / Σ n ;  position de la station : r = RT·(ρcosφ′·cos(GMST + λ), ρcosφ′·sin(GMST + λ), ρsinφ′), puis précession vers J2000`

| Symbole | Sens |
|---|---|
| λ | longitude Est de la station, en degrés (colonne 2 de ObsCodes.html) |
| ρcosφ′, ρsinφ′ | constantes de parallaxe : distance au centre de la Terre en rayons terrestres, projetée dans le plan de l'équateur et sur l'axe des pôles |
| RT | rayon terrestre équatorial 6 378,137 km (orbite.py:13) |
| GMST | angle de rotation de la Terre par rapport aux étoiles, calculé depuis la date UTC |

**Pas à pas, avec nos valeurs.**

1. Stations par objet (nombre ; station la plus active et sa part) : 2025 UV 8 ; F52 24,6 % ; 2025 UQ4 9 ; G96 23,5 % ; 2025 SE4 11 ; G96 26,1 % ; 2025 RS5 8 ; F52 31,3 % ; 2025 SW 48 ; G34 6,6 %.
2. 1. 2025 UV : F52 14, F51 14, 807 11, H21 5, G96 4, L01 3, I93 3, I52 3 → 8 stations, somme 57. F52 = 14/57 = 24,6 % → « 25 % » (le tri place F52 devant F51 à égalité, ordre stable).
3. 2. Qui est F52 ? ObsCodes.html : « F52 203.74409 0.936239 +0.351545 Pan-STARRS 2, Haleakala ». Longitude 203,744° Est ; ρcosφ′ = 0,936239 ; ρsinφ′ = 0,351545.
4. 3. Distance au centre de la Terre : √(0,936239² + 0,351545²) = 1,000064 rayon terrestre = 6 378,5 km. Latitude géocentrique = arctan(0,351545 / 0,936239) = 20,57°.
5. 4. Pourquoi cela compte : à ρ = 0,0675 UA (meilleur point de 2025 UV à 3 h, soit 10,1 millions de km), un décalage de 6 378 km de l'observateur change la direction vue de 6 378 / 10 100 000 = 6,3 × 10⁻⁴ rad = 130″, soit 260 fois le bruit de mesure de 0,5″. Deux stations à 12 000 km l'une de l'autre voient donc le même astéroïde sous des directions différentes de plusieurs minutes d'arc : c'est la parallaxe, d'où le besoin de la position exacte de chaque station.
6. 5. Le code ajoute la position barycentrique de la Terre (éphéméride DE440s) à ce vecteur station : observateurs() = terre(TT) + station(UTC, code) (orbite.py:114-115).

**Algorithme : Position d'une station à partir de constantes de parallaxe (MPC), rotation de la Terre (GMST) et précession vers J2000.** Chaque station est un point fixe sur la Terre, donné par sa longitude et deux constantes (parallaxe). Le code calcule où ce point se trouve dans l'espace à l'instant de la mesure, en tenant compte de la rotation de la Terre, puis l'additionne à la position de la Terre autour du Soleil.

*Pourquoi lui :* Le MPC fournit exactement ces trois nombres par station ; c'est la méthode standard. Seule la précession est appliquée, pas la nutation ni UT1 − UTC : effet inférieur à 1 km sur la station (estimation, non mesurée dans le dépôt), négligeable devant les distances ≥ 150 000 km du labo.

| Alternative | Résultat | Pourquoi écartée |
|---|---|---|
| Prendre le centre de la Terre pour tous les observateurs (géocentrique) | erreur de parallaxe jusqu'à 130″ à 0,07 UA (calcul ci-dessus) | de plusieurs fois à plusieurs centaines de fois le bruit de mesure |

*Référence :* Constantes d'observatoire : « Observatory Codes », Minor Planet Center (ObsCodes.html) ; formule du GMST : Meeus, J., « Astronomical Algorithms », Willmann-Bell, 2e éd. (1998), chap. 12.

**Données.** source : results/labo.json, écrit par pipeline/34_labo_donnees.py (le fichier lu par la page, artifacts-pages/laboratoire/labo.json, est identique : comparaison des deux JSON faite, égalité exacte). Mesures brutes : data/raw/obs_2025_UV.json, _UQ4, _SE4, _RS5, _SW (réponses du MPC, champ OBS80). ; coordonnées : data/raw/ObsCodes.html (2 743 codes, dont 2 712 avec constantes de parallaxe) ; combien : 5 objets (2025 UV, 2025 UQ4, 2025 SE4, 2025 RS5, 2025 SW) ; 605 lignes MPC reçues au total, 557 lues par le code. ; periode : Mesures de septembre à décembre 2025 : 2025 UV du 16/10/2025 au 24/12/2025 ; 2025 UQ4 du 20/10/2025 au 25/12/2025 ; 2025 SE4 du 21/09/2025 au 24/10/2025 ; 2025 RS5 du 13/09/2025 au 16/12/2025 ; 2025 SW du 17/09/2025 au 03/11/2025. ; nettoyage : Voir la fiche « Mesures reçues » du chapitre 2 : lire_obs80 (src/trajectoires/orbite.py:80-95) écarte les lignes de type S, s, R, r, V, v, X, x et celles dont la station n'a pas de constantes de parallaxe ; les quasi-doublons sont repérés (pipeline/34_labo_donnees.py:47-52) mais PAS retirés du calcul.

**Preuve.**

- code : `index.html:529-552 — vueDonnees : st = Object.entries(n.stations) trié, tuile « Stations »`
- code : `src/trajectoires/orbite.py:72-78 — lire_obscodes : lit longitude, ρcosφ′, ρsinφ′ aux colonnes fixes`
- code : `src/trajectoires/orbite.py:106-112 — station() : GMST, rotation, précession`
- code : `src/trajectoires/orbite.py:114-115 — observateurs() : Terre + station`
- code : `pipeline/34_labo_donnees.py:53-57 — comptage des stations parmi les lignes lues`
- test : `aucun test de station() ni de lire_obscodes() ; le moteur complet est validé par la prédiction d'Apophis (1,08″ médian sur 3 511 mesures cachées, docs/decouvertes.md A7, exploratoire)`
- sceau : non scellé (exploratoire) pour le comptage ; orbite.py est gelé (tag prereg-iter4)
- rejouer : `make labo`
- résultat : `results/labo.json › nettoyage.stations`

**Hypothèses.**

- Chaque station est fixe pendant la mesure : faux pour le code 270 (observateurs mobiles), d'où leur rejet.
- Les constantes de parallaxe du MPC sont exactes : l'EDA montre cependant qu'une station (217) a un biais de +1,39″ en ascension droite, qui peut venir d'une position ou d'un chronométrage erronés (cause non établie).

**Limites.**

- Le nombre de stations est un compte de codes, pas une mesure de diversité : 2025 SW en compte 48 mais la plus active n'en fournit que 6,6 % ; 2025 UV 8 dont deux (F51, F52) sont des télescopes jumeaux de Haleakalā, au même endroit à 0,0001 près.
- Station ≠ télescope : un code peut regrouper plusieurs instruments ou changer de matériel.

**Questions du jury.**

- **Pourquoi se soucier du nombre de stations pour une prédiction ?** Parce que l'erreur d'une station est commune à ses mesures d'une nuit (EDA : 0,30″ en AD par bloc station × nuit) ; peu de stations = peu de blocs indépendants. À 3 h, 14 objets sur 20 n'ont qu'une station (docs/eda.md §4), et le sandwich par blocs n'est honnête qu'avec au moins 20 blocs (M21).
- **Avez-vous vérifié les positions de stations ?** Pas station par station. La chaîne complète reproduit les mesures d'Apophis à 1,08″ en médiane (A7), ce qui limite l'erreur globale, et l'EDA a trouvé une station aberrante (217). Aucun test ne vise station().
- **Deux stations différentes à Hawaï (F51 et F52) comptent pour deux : est-ce honnête ?** Pour le comptage affiché, oui, ce sont deux codes. Pour la parallaxe, leurs constantes diffèrent de 2 × 10⁻⁶ rayon terrestre (≈ 13 m) : indiscernables. Le nombre de stations indépendantes géographiquement est plus petit que le nombre de codes.

### Tuile « Durée couverte » (ex. 68,6 jours · 13 nuits de mesures gardées)

*tuile (chapitre 2, dans « Pour aller plus loin »)* · identifiant `ch2-tuile-duree-couverte`

**En une phrase.** Le temps écoulé entre la première et la dernière mesure gardée, et le nombre de « nuits » (groupes de mesures séparés d'au moins 0,4 jour).

**Ce qui est calculé.** La page prend les instants des mesures dont le statut est « ok », calcule max − min (en jours) puis regroupe les instants : une nouvelle « nuit » commence quand l'écart avec la mesure précédente atteint 0,4 jour (9,6 heures).

**Formule.**

`durée = max(t_ok) − min(t_ok) ;  nuits = regroupement des t triés, coupure si t_i − t_(i−1) ≥ 0,4 j`

| Symbole | Sens |
|---|---|
| t | jours depuis la première mesure (TT) |
| 0,4 j | seuil de coupure fixé dans la page (nights(), index.html:354), sans lien avec le jour ou la nuit astronomique |

**Pas à pas, avec nos valeurs.**

1. Durées et nuits par objet : 2025 UV 68,6 j, 13 nuits ; 2025 UQ4 65,9 j, 19 nuits ; 2025 SE4 32,9 j, 9 nuits ; 2025 RS5 93,6 j, 20 nuits ; 2025 SW 47,2 j, 20 nuits.
2. 1. 2025 UV : t_min = 0, t_max = 68,59 j → durée 68,6 jours ; 13 groupes.
3. 2. Durée du 1er groupe : 17.2 h pour 2025 UV : une « nuit » regroupe ici des mesures de plusieurs stations réparties sur la Terre, bien plus qu'une nuit à un endroit.
4. 3. 2025 SW : 289 mesures « ok » (le quasi-doublon exclu) → durée 47,24 j, 20 groupes.
5. 4. Ces nuits n'ont aucun rôle dans le calcul de la grille ; elles servent à l'affichage et à la discussion sur la répartition des mesures.

**Algorithme : Regroupement à seuil sur l'axe du temps (clustering à une dimension).** On parcourt les instants triés ; tant que l'écart avec le précédent reste sous 0,4 jour, c'est le même groupe, sinon un nouveau groupe commence.

*Pourquoi lui :* Simple et sans paramètre à apprendre ; 0,4 j est un choix d'affichage, comme le seuil de session de 0,3 j de l'EDA, jugé « arbitraire » (docs/eda.md, limites).

| Alternative | Résultat | Pourquoi écartée |
|---|---|---|
| Nuit astronomique locale (coucher/lever du Soleil par station) | non mesuré dans le dépôt | complexe, dépend de la station ; la coupure à midi UTC est aussi utilisée par corps_neuf5.blocs (nuit = jour julien entier) |

**Données.** source : results/labo.json, écrit par pipeline/34_labo_donnees.py (le fichier lu par la page, artifacts-pages/laboratoire/labo.json, est identique : comparaison des deux JSON faite, égalité exacte). Mesures brutes : data/raw/obs_2025_UV.json, _UQ4, _SE4, _RS5, _SW (réponses du MPC, champ OBS80). (champ obs : instants relatifs en jours) ; combien : 5 objets (2025 UV, 2025 UQ4, 2025 SE4, 2025 RS5, 2025 SW) ; 605 lignes MPC reçues au total, 557 lues par le code. ; periode : Mesures de septembre à décembre 2025 : 2025 UV du 16/10/2025 au 24/12/2025 ; 2025 UQ4 du 20/10/2025 au 25/12/2025 ; 2025 SE4 du 21/09/2025 au 24/10/2025 ; 2025 RS5 du 13/09/2025 au 16/12/2025 ; 2025 SW du 17/09/2025 au 03/11/2025. ; nettoyage : les mesures au statut quasi_doublon, mobile, satellite, supprimée ne comptent pas (seul « ok » compte)

**Preuve.**

- code : `index.html:354 — nights(ts) : regroupement à seuil 0,4 j`
- code : `index.html:529-552 — vueDonnees : span = max − min sur ok ; tuile « Durée couverte »`
- code : `pipeline/34_labo_donnees.py:56-57 — instants relatifs t = TT − t0, arrondis à 5 décimales`
- test : `aucun test du regroupement ni de la durée`
- sceau : non scellé (exploratoire)
- rejouer : `make labo`
- résultat : `results/labo.json › obs`

**Hypothèses.**

- Un écart de 0,4 j sépare deux nuits : plausible pour un seul observatoire, moins pour un réseau mondial où les stations se relaient.

**Limites.**

- « Nuit » est un mot d'affichage : la 1re « nuit » de 2025 UV dure 17,2 h, celle de 2025 SW 23,3 h.
- La durée est calculée sur « ok » donc sans le quasi-doublon : elle diffère de la durée sur les 290 gardées si le quasi-doublon est un extrême (ici non).

**Questions du jury.**

- **Pourquoi 0,4 jour ?** C'est un choix d'affichage. Il n'intervient dans aucun calcul de prédiction ; le chapitre 3 utilise des fenêtres de 0,125 j et 1 j depuis la première mesure, indépendantes de ce seuil.
- **Cette durée est-elle l'arc d'observation de la loi de précision ?** Pas tout à fait : la loi utilise L (la durée de l'arc ajusté) avec ses propres fenêtres (3 h, 24 h, 2, 4, 8 jours). La durée couverte ici est celle de TOUTES les mesures gardées, soit 33 à 94 jours.
- **Le nombre de « nuits » reflète-t-il la qualité des données ?** Non : 20 nuits pour 2025 RS5 (83 mesures) comme pour 2025 SW (290), alors que la répartition des mesures est très différente. La loi de précision gagnerait à utiliser ce nombre de nuits (piste « v3 » de docs/decouvertes.md M19), ce qui n'est pas fait.

### Graphique « Le ciel de l'objet » (positions mesurées sur le ciel ; points bleus et ronds barrés)

*graphique principal* · identifiant `ch2-ciel-objet`

**En une phrase.** La carte du ciel où l'astéroïde a été vu : chaque point bleu est une mesure gardée, chaque rond barré gris une ligne écartée ; la trace dessine le chemin parcouru.

**Ce qui est calculé.** Pour chaque mesure, la page place un point à (ascension droite, déclinaison) dans un repère local : décalage en ascension droite multiplié par cos(déclinaison moyenne), décalage en déclinaison. L'axe horizontal est inversé (l'ascension droite croît vers la gauche, comme sur le ciel). Les échelles horizontale et verticale sont rendues égales.

**Formule.**

`x = −wrap(RA − RA₀)·cos(δ₀) ;  y = Dec − δ₀ ;  wrap(d) = ((d + 540) mod 360) − 180 ;  RA₀ = RA de la 1re mesure gardée, δ₀ = déclinaison moyenne des gardées`

| Symbole | Sens |
|---|---|
| wrap | ramène un écart d'angle dans [−180°, 180°) : évite le saut quand l'objet franchit RA = 0°/360° (cas de 2025 SW) |
| cos δ₀ | les méridiens se resserrent vers les pôles : 1° d'ascension droite vaut cos δ degrés d'arc réel |

**Pas à pas, avec nos valeurs.**

1. Étendues des mesures gardées : 2025 UV RA 58,17° → 76,56°, Dec −6,56° → +10,84° ; 2025 UQ4 RA 48,17° → 77,70°, Dec −13,03° → +33,49° ; 2025 SE4 RA 316,53° → 346,66°, Dec −3,19° → +14,28° ; 2025 RS5 RA 22,91° → 53,46°, Dec +20,52° → +31,36° ; 2025 SW RA 1,67° → 359,57° (franchit 0°), Dec −41,52° → +49,61°.
2. 1. 2025 UV, 1re mesure : RA₀ = 58,1733°, Dec = −6,49136°. δ₀ = moyenne des déclinaisons gardées ; c₀ = cos δ₀.
3. 2. Chaque point : x = −(RA − 58,1733°)·c₀, y = Dec − δ₀. Le dernier point (RA 76,56°) est 18,4° à l'est du premier : x = −18,4° × c₀.
4. 3. Les 57 points bleus (UV) tracent un arc dont les extrémités sont à 25,2° l'une de l'autre sur 68,6 jours (séparation angulaire sphérique entre la 1re et la dernière mesure) ; aucune mesure écartée : aucun rond barré.
5. 4. 2025 SW : 289 points bleus, 49 ronds barrés (48 mobiles + 1 quasi-doublon). Parmi les 49, 24 sont des points faux (16 à RA 49,33°/Dec +3,01° et 8 à RA 201,15°/Dec +3,15°) : la 2e ligne « v » (longitude et latitude de l'observateur, ex. 254,05° et +35,52°) est lue comme des coordonnées célestes.

**Algorithme : Projection plane locale (équirectangulaire corrigée par cos δ₀) pour de petits champs.** On dessine le ciel comme une feuille plate centrée sur la région observée, en resserrant l'axe horizontal selon la latitude céleste.

*Pourquoi lui :* Pour un champ de quelques dizaines de degrés, l'erreur est faible et le calcul trivial ; l'objectif est de montrer le trajet, pas de le mesurer.

| Alternative | Résultat | Pourquoi écartée |
|---|---|---|
| Projection azimutale ou gnomonique | non mesuré | plus exacte pour de grands champs ; non nécessaire ici |

*Référence :* Projection équirectangulaire : Snyder, J. P., « Map Projections: A Working Manual », USGS Professional Paper 1395 (1987).

**Données.** source : results/labo.json, écrit par pipeline/34_labo_donnees.py (le fichier lu par la page, artifacts-pages/laboratoire/labo.json, est identique : comparaison des deux JSON faite, égalité exacte). Mesures brutes : data/raw/obs_2025_UV.json, _UQ4, _SE4, _RS5, _SW (réponses du MPC, champ OBS80). (champ obs : [t, RA°, Dec°, station, statut]) ; combien : 57, 81, 46, 83, 338 points ; periode : Mesures de septembre à décembre 2025 : 2025 UV du 16/10/2025 au 24/12/2025 ; 2025 UQ4 du 20/10/2025 au 25/12/2025 ; 2025 SE4 du 21/09/2025 au 24/10/2025 ; 2025 RS5 du 13/09/2025 au 16/12/2025 ; 2025 SW du 17/09/2025 au 03/11/2025. ; nettoyage : mesures gardées = statut « ok » ; les écartées sont tracées en gris

**Preuve.**

- code : `index.html:505-518 — drawSky : projection, axes, points`
- code : `index.html:420-424 — equalRanges : échelles égales`
- code : `pipeline/34_labo_donnees.py:40-46 — position en gris des lignes écartées (« lecture minimale, sans correction »)`
- code : `index.html:353 — skyObs : garde toutes les lignes dont t, RA, Dec sont numériques`
- test : `aucun test du dessin`
- sceau : non scellé (exploratoire)
- rejouer : `make labo puis ouvrir la page`
- résultat : `results/labo.json › objets[].obs`

**Hypothèses.**

- Le champ est assez petit pour qu'une projection plane soit lisible : faux pour 2025 SW (Dec −41° à +50°, 91° de haut), où cos δ₀ unique déforme (la page s'en sert comme repère visuel, pas pour mesurer).

**Limites.**

- Les ronds barrés de 2025 SW incluent 24 positions artificielles (lecture de la 2e ligne d'observateur mobile comme des coordonnées célestes) : à ne pas interpréter.
- La carte ne porte pas les incertitudes de mesure (≈ 0,5″, invisibles à cette échelle).

**Questions du jury.**

- **Ces points sont-ils des positions « vraies » ?** Ce sont les positions MESURÉES, avec leur bruit (≈ 0,5″ ou moins, invisible sur une carte de plusieurs dizaines de degrés). Les points écartés sont tracés pour montrer ce qu'on jette, pas pour les utiliser.
- **Pourquoi un point écarté se trouve-t-il à un endroit où l'astéroïde n'a jamais été (ex. RA 49,33° pour 2025 SW) ?** Parce que 24 des 48 lignes « mobile » sont des lignes « v » : elles portent la longitude et la latitude de l'observateur, que la fonction de lecture minimale transforme en coordonnées célestes. C'est un défaut de l'affichage (pipeline/34_labo_donnees.py:40-46), pas des données.
- **La projection est-elle correcte pour 2025 SW, qui franchit RA = 0° ?** Le franchissement est géré par wrap(). La déformation due à l'usage d'un seul cos δ₀ pour un champ de 91° en déclinaison n'est pas corrigée ; la carte donne l'allure du trajet, pas des distances angulaires exactes.

### Graphique « La frise du temps » (un trait par mesure, barres « nuit 1, nuit 2… »)

*graphique principal (sous le ciel)* · identifiant `ch2-frise-du-temps`

**En une phrase.** Une règle du temps où chaque trait est une mesure : bleu si gardée, gris si écartée ; les barres du haut regroupent les mesures par « nuit ».

**Ce qui est calculé.** L'axe horizontal est le temps écoulé depuis la première mesure (jours). La page dessine un trait par mesure (haut du trait plus bas pour les écartées), puis calcule les « nuits » comme la fiche « Durée couverte » et trace une barre de la première à la dernière mesure de chacune.

**Formule.**

`x = t (jours depuis la 1re mesure) ;  nuit k = [min t, max t] du k-ième groupe (coupure à 0,4 j)`

| Symbole | Sens |
|---|---|
| t | TT − t₀ en jours, arrondi à 5 décimales dans le JSON (≈ 1 seconde) |

**Pas à pas, avec nos valeurs.**

1. 1. 2025 UV : t de 0 à 68,59 j ; 13 barres ; la 1re va de 0 à 0,71 j (17,2 h), les suivantes durent de quelques minutes à 2,2 h, séparées de 0,9 à 15,9 jours.
2. 2. Une marge de 4 % (au moins 0,05 j) est ajoutée de chaque côté de l'axe.
3. 3. Les étiquettes « nuit 1 »… sont tracées pour les 8 premières, et pour toutes si la largeur dépasse 600 px (index.html:526).
4. 4. 2025 SW : 338 traits dont 289 bleus, 49 gris ; 20 barres ; la 1re dure 23,3 h (du jour 0 à 0,97).

**Algorithme : Axe temporel linéaire, regroupement à seuil.** Montre quand les mesures ont eu lieu : les rafales (plusieurs mesures en quelques minutes) et les trous (jours sans mesure).

*Pourquoi lui :* C'est l'illustration directe du fait que les mesures ne sont pas indépendantes : 8 118 mesures d'Apophis forment environ 1 076 paquets (docs/eda.md §2).

**Données.** source : results/labo.json, écrit par pipeline/34_labo_donnees.py (le fichier lu par la page, artifacts-pages/laboratoire/labo.json, est identique : comparaison des deux JSON faite, égalité exacte). Mesures brutes : data/raw/obs_2025_UV.json, _UQ4, _SE4, _RS5, _SW (réponses du MPC, champ OBS80). ; combien : 57, 81, 46, 83, 338 traits ; periode : Mesures de septembre à décembre 2025 : 2025 UV du 16/10/2025 au 24/12/2025 ; 2025 UQ4 du 20/10/2025 au 25/12/2025 ; 2025 SE4 du 21/09/2025 au 24/10/2025 ; 2025 RS5 du 13/09/2025 au 16/12/2025 ; 2025 SW du 17/09/2025 au 03/11/2025. ; nettoyage : traits gris : lignes écartées (satellite, mobile, supprimée) et quasi-doublons

**Preuve.**

- code : `index.html:520-527 — drawFrise : traits et barres`
- code : `index.html:354 — nights()`
- test : `aucun test du dessin`
- sceau : non scellé (exploratoire)
- rejouer : `make labo`
- résultat : `results/labo.json › objets[].obs`

**Hypothèses.**

- La coupure à 0,4 j représente une nuit : discutable (voir fiche « Durée couverte »).

**Limites.**

- Les traits gris de 2025 SW incluent les 24 lignes « v » (faux instants réels mais sans position valide).

**Questions du jury.**

- **Que montre la frise que la carte ne montre pas ?** La répartition dans le temps : des rafales de mesures séparées par des trous. C'est ce qui rend la durée totale insuffisante pour juger l'information (docs/decouvertes.md M19 : les deux objets exclus de la loi avaient des mesures en paquets séparés par des trous).
- **Une barre « nuit » de 17 h est-elle une nuit ?** Non : 2025 UV est vu par 5 stations réparties sur le globe dans le premier jour ; le seuil de 0,4 j les enchaîne en un seul groupe. C'est un habillage d'affichage.
- **Les traits gris ont-ils un instant exact ?** Les 24 lignes V ont l'instant de la mesure ; les 24 lignes v portent le même instant (même ligne de mesure). Elles sont donc superposées aux V correspondantes.

### Graphique « Gardées et écartées, par motif » (barres : mesures gardées, satellite artificiel, autre mobile, mesure supprimée, quasi-doublons)

*graphique principal (dans « Pour aller plus loin »)* · identifiant `ch2-barres-gardees-ecartees-motifs`

**En une phrase.** Des barres qui montrent combien de lignes sont gardées et combien sont écartées, pour chacune des raisons : satellite, observateur mobile, mesure supprimée, quasi-doublon.

**Ce qui est calculé.** Une barre pour les gardées (nettoyage.gardees) et une par motif (nettoyage.rejets.* et nettoyage.quasi_doublons), chacune avec son nombre et sa part du total. L'échelle va de 0 au total des lignes reçues.

**Formule.**

`longueur de la barre = valeur / total ;  part = valeur / total`

| Symbole | Sens |
|---|---|
| satellite | type S/s : mesure faite depuis un engin spatial |
| mobile | type V/v : observateur mobile |
| supprimée | type X/x |
| quasi-doublon | même station, Δt < 60 s, séparation < 5″ |

**Pas à pas, avec nos valeurs.**

1. 1. 2025 SW : gardées 290 (85,8 %) ; satellite 0 ; autre mobile 48 (14,2 %) ; supprimée 0 ; quasi-doublon 1 (0,3 %). Somme des barres : 290 + 48 + 1 = 339 > 338 : un quasi-doublon est compté à la fois dans les gardées et à part.
2. 2. Pourquoi satellite (S/s) ? Une mesure faite depuis un satellite est une direction vue de la position du satellite, pas de celle d'un observatoire au sol. La 2e ligne « s » donne cette position, que le code ne lit pas. Ordre de grandeur de l'erreur si on l'ignorait : un satellite à 500 km d'altitude, vu d'un astéroïde à 0,1 UA (15 millions de km) : 500 / 15 000 000 = 3,3 × 10⁻⁵ rad ≈ 6,9″, soit 14 fois le bruit de mesure ; pour un satellite sur orbite lointaine (TESS), cela devient des degrés. Sur Apophis : 1 364 mesures satellites (2 728 lignes S + s) écartées, dont 1 322 de TESS (C57), 18 de WISE (C51), 17 de NEOSSat (C53) et 7 du code 275 (docs/eda.md §1).
3. 3. Pourquoi mobile (V/v) ? Un observateur qui se déplace n'a pas de position fixe : la 2e ligne « v » donne sa longitude, sa latitude et son altitude (ex. 254,05° E, +35,52°, 0 m) ; le code ne la lit pas. 2025 SW : 24 mesures V + 24 lignes v = 48 lignes.
4. 4. Pourquoi supprimée (X/x) ? Une ligne marquée X est, selon l'EDA, « découverte remplacée » : une mesure que le MPC n'utilise plus. 1 ligne chez Apophis, 0 dans les 5 objets du labo (libellé repris de mémoire).
5. 5. Pourquoi des quasi-doublons ? Deux lignes presque identiques envoyées pour le même instant compteraient double dans l'ajustement, donc sous-estimeraient l'incertitude. La règle du labo : même station, moins de 60 s et 5″ d'écart. Résultat : 1 quasi-doublon repéré dans les 605 lignes (2025 SW, station M32, jour 6,76259 : 8,64 s et 4,95″ de la mesure précédente).
6. 6. Mais le code ne retire PAS les quasi-doublons : gardees = len(o) (obs_objet) ne les enlève pas. Le doublon est marqué dans obs (statut quasi_doublon), tracé en gris, mais il reste dans les 290 lignes gardées et dans le calcul. L'EDA le dit pour Apophis : « Elles comptent double dans l'ajustement » (docs/eda.md, doublons).

**Algorithme : Écartement par type (S, s, V, v, R, r, X, x) ; repérage de quasi-doublons par seuils (60 s, 5″).** Les types écartés sont ceux dont la position de l'observateur n'est pas celle d'une station fixe lisible dans la table des observatoires. Les quasi-doublons sont repérés par comparaison de deux mesures consécutives de la même station.

*Pourquoi lui :* Satellites et mobiles : le code n'a pas de lecteur de la 2e ligne (docs/eda.md §7 : « écartées à juste titre, faute de lecteur pour la seconde ligne »). Quasi-doublons : seuils 60 s et 5″ choisis dans configs/labo.json ; pour Apophis l'EDA a utilisé un seuil plus strict (1 s). Ni l'un ni l'autre n'est optimisé : aucun test de sensibilité dans le dépôt.

| Alternative | Résultat | Pourquoi écartée |
|---|---|---|
| Lire la 2e ligne S/s et V/v | non implémenté ; JPL : 309 mesures de 2025 SW contre 290 chez nous | priorité plus basse ; effet non mesuré |
| Retirer les quasi-doublons | non fait ; sensibilité non mesurée | aucune décision écrite ; la page affirme pourtant « on n'en garde qu'une » (glossaire) |

*Référence :* Format et types de ligne : documentation du format 80 colonnes du MPC (non téléchargeable par le dépôt, HTTP 403 : libellés repris de mémoire par l'EDA).

**Données.** source : results/labo.json, écrit par pipeline/34_labo_donnees.py (le fichier lu par la page, artifacts-pages/laboratoire/labo.json, est identique : comparaison des deux JSON faite, égalité exacte). Mesures brutes : data/raw/obs_2025_UV.json, _UQ4, _SE4, _RS5, _SW (réponses du MPC, champ OBS80). ; combien : 5 objets (2025 UV, 2025 UQ4, 2025 SE4, 2025 RS5, 2025 SW) ; 605 lignes MPC reçues au total, 557 lues par le code. ; periode : Mesures de septembre à décembre 2025 : 2025 UV du 16/10/2025 au 24/12/2025 ; 2025 UQ4 du 20/10/2025 au 25/12/2025 ; 2025 SE4 du 21/09/2025 au 24/10/2025 ; 2025 RS5 du 13/09/2025 au 16/12/2025 ; 2025 SW du 17/09/2025 au 03/11/2025. ; nettoyage : Voir la fiche « Mesures reçues » du chapitre 2 : lire_obs80 (src/trajectoires/orbite.py:80-95) écarte les lignes de type S, s, R, r, V, v, X, x et celles dont la station n'a pas de constantes de parallaxe ; les quasi-doublons sont repérés (pipeline/34_labo_donnees.py:47-52) mais PAS retirés du calcul.

**Preuve.**

- code : `src/trajectoires/orbite.py:83 — if len(l) < 80 or l[14] in 'sSrRvVxX' or l[77:80] not in oc: continue`
- code : `pipeline/34_labo_donnees.py:31-39 — table des motifs et comptage`
- code : `pipeline/34_labo_donnees.py:47-52 — quasi-doublons (marqués, pas retirés) ; ligne 59 : gardees = len(o)`
- code : `configs/labo.json:5-8 — seuils 60 s et 5″`
- code : `index.html:529-552 — vueDonnees : barres() avec max = total`
- code : `pipeline/00_eda.py:90-122 — quasi-doublons d'Apophis (même station, < 1 s) et types de lignes`
- test : `aucun test de lire_obs80 ni des doublons (grep « doublon », « lire_obs80 » dans tests/ : aucune occurrence) ; recomptes de types de ligne faits pour cette fiche : 2025 SW V 24, v 24, C 174, B 116`
- sceau : non scellé (exploratoire)
- rejouer : `make labo ; make eda`
- résultat : `results/labo.json ; results/eda/eda_resume.json`

**Hypothèses.**

- Écarter 24 mesures sur 314 ne biaise pas l'orbite de 2025 SW : non testé.
- Un quasi-doublon vrai doublon : non établi : les deux lignes peuvent être deux mesures distinctes du même instant (EDA : B67 à 0 s et 0,18″, B72 à 0,86 s et 0,50″).

**Limites.**

- Les libellés de la page (« Satellite artificiel ») et du glossaire (« on n'en garde qu'une ») ne correspondent pas au code.
- Les barres additionnent des lignes, pas des mesures ; 339 > 338.
- Seuil de 60 s : pour un objet qui se déplace de 4,5″ en 60 s (2025 SW, 1,8°/jour), le critère de 5″ ne trie rien de plus que le critère de temps.

**Questions du jury.**

- **Pourquoi écarter les satellites alors que ce sont des mesures valides ?** Elles sont valides, mais inutilisables par NOTRE code : il place l'observateur à partir d'une station fixe (constantes de parallaxe). Pour un satellite, la position est donnée par la 2e ligne, non lue. Mal placer l'observateur de 500 km fausse la direction de ≈ 7″ à 0,1 UA, 14 fois le bruit.
- **Les quasi-doublons sont-ils vraiment écartés ?** Non. Ils sont repérés (statut quasi_doublon dans obs, tracés comme écartés sur le ciel et la frise) mais restent dans gardées et dans tous les calculs. Pour 2025 SW, 1 ligne sur 338. Le glossaire de la page dit le contraire (« on n'en garde qu'une ») : divergence.
- **Pourquoi deux seuils différents (60 s et 5″ ici, 1 s dans l'EDA) ?** Les deux scripts ont des objectifs distincts : l'EDA détecte les doublons exacts sur Apophis (0 s) ; le labo a ajouté un seuil de 60 s et 5″ pour le montrer. Aucun des deux n'a été calibré. Sur 2025 SW, la mesure flaguée est à 8,64 s et 4,95″ de sa voisine : juste sous 5″.
- **Un biais de sélection peut-il venir de l'écartement ?** Les mesures V/v viennent du réseau d'observateurs de terrain (station 270) ; les écarter privilégie les stations fixes. L'effet sur la prédiction n'est pas mesuré dans le dépôt : non prouvé.

### Graphique « Mesures par station » (barres par code de station, au plus 10)

*graphique principal (dans « Pour aller plus loin »)* · identifiant `ch2-barres-mesures-par-station`

**En une phrase.** Qui a mesuré l'astéroïde : une barre par observatoire (code à trois caractères), longueur proportionnelle au nombre de mesures gardées, au plus dix observatoires, les autres résumés dans une phrase.

**Ce qui est calculé.** La page trie nettoyage.stations par nombre décroissant, garde les 10 premières et écrit pour chacune le nombre et sa part de la somme des mesures gardées ; la plus active est en couleur.

**Formule.**

`part_s = n_s / Σ n ;  Σ n = somme des valeurs de nettoyage.stations (= gardées, quasi-doublon inclus)`

| Symbole | Sens |
|---|---|
| n_s | nombre de mesures gardées de la station s |

**Pas à pas, avec nos valeurs.**

1. 2025 UV (8 stations, Σ = 57) : F52 14 (24,6 %), F51 14 (24,6 %), 807 11 (19,3 %), H21 5 (8,8 %), G96 4 (7,0 %), L01 3, I93 3, I52 3 (5,3 % chacune).
2. Noms (ObsCodes.html) : F52 et F51 = Pan-STARRS 2 et 1 (Haleakalā) ; 807 = Cerro Tololo ; H21 = Astronomical Research Observatory (Westfield) ; G96 = Mt. Lemmon Survey ; L01 = Visnjan ; I93 = St Pardon de Conques ; I52 = Steward Observatory, Mt. Lemmon.
3. 2025 SW (48 stations, Σ = 290) : G34 19 (6,6 %), T12 18, L99 15, W63 15, M32 13, R17 12, M22 11, Z80 9, C23 9, G02 9 ; la page affiche ces 10 et « et 38 autres stations ».
4. Σ = gardées (290) y compris le quasi-doublon, d'où 6,6 % pour G34 : 19 / 290.

**Algorithme : Histogramme trié, tronqué à 10.** Compte les mesures par station et les trie.

*Pourquoi lui :* Montre à quel point le travail repose sur quelques observatoires ; pour Apophis (237 stations) l'indice de Gini des mesures est 0,689 (docs/eda.md §2).

**Données.** source : results/labo.json, écrit par pipeline/34_labo_donnees.py (le fichier lu par la page, artifacts-pages/laboratoire/labo.json, est identique : comparaison des deux JSON faite, égalité exacte). Mesures brutes : data/raw/obs_2025_UV.json, _UQ4, _SE4, _RS5, _SW (réponses du MPC, champ OBS80). ; combien : 5 objets (2025 UV, 2025 UQ4, 2025 SE4, 2025 RS5, 2025 SW) ; 605 lignes MPC reçues au total, 557 lues par le code. ; periode : Mesures de septembre à décembre 2025 : 2025 UV du 16/10/2025 au 24/12/2025 ; 2025 UQ4 du 20/10/2025 au 25/12/2025 ; 2025 SE4 du 21/09/2025 au 24/10/2025 ; 2025 RS5 du 13/09/2025 au 16/12/2025 ; 2025 SW du 17/09/2025 au 03/11/2025. ; nettoyage : Voir la fiche « Mesures reçues » du chapitre 2 : lire_obs80 (src/trajectoires/orbite.py:80-95) écarte les lignes de type S, s, R, r, V, v, X, x et celles dont la station n'a pas de constantes de parallaxe ; les quasi-doublons sont repérés (pipeline/34_labo_donnees.py:47-52) mais PAS retirés du calcul.

**Preuve.**

- code : `index.html:529-552 — vueDonnees : st trié, slice(0, 10), part = n / ssum`
- code : `pipeline/34_labo_donnees.py:53-57 — st = comptage par station`
- code : `data/raw/ObsCodes.html — noms des stations`
- test : `aucun test`
- sceau : non scellé (exploratoire)
- rejouer : `make labo`
- résultat : `results/labo.json › nettoyage.stations`

**Hypothèses.**

- Le code de station suffit à identifier un instrument : vrai en général, mais un même code peut changer de matériel.

**Limites.**

- Le nombre de mesures ne dit pas la qualité : l'EDA trouve un facteur 17 entre le meilleur et le pire RMS de station sur Apophis (0,061″ à 1,018″) et des biais à plus de 5 erreurs types dans 31 stations sur 61.
- Les mesures d'une même station et d'une même nuit sont corrélées : 14 mesures de F52 ne valent pas 14 informations.

**Questions du jury.**

- **Une station dominante est-elle un problème ?** Pour la prédiction, oui si ses biais ne sont pas modélisés : 3 h = une seule station pour 14 objets sur 20 (EDA §4). L'itération 5 modélise un décalage commun par bloc station × nuit (b = 0,206″), sans effet mesurable à l'aveugle sur O1.
- **Pourquoi se limiter à 10 stations ?** Lisibilité : 2025 SW en a 48. La page ajoute « et 38 autres stations ». Le total de la somme est celui des 48.
- **Le tri place F52 devant F51 à égalité (14 chacune) : arbitraire ?** Oui : tri par nombre décroissant, ordre d'origine du dictionnaire à égalité (le dict de labo.json a F52 avant F51). L'ordre n'a pas de signification.
