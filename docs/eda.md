# EDA des données brutes : ce que les mesures permettent, et ce qu'elles ne permettent pas

Date : 09/12/2026. Script : `pipeline/00_eda.py` (≈ 7 s). Résumé chiffré : `results/eda/eda_resume.json`.
Tous les chiffres ci-dessous sont mesurés par ce script. Aucun n'est repris d'un autre document.

## Règle d'aveugle appliquée

Les 20 désignations du tirage O1 sont lues dans `registry/prereg_2026-12-09.json` et retirées au chargement.

| Source | Lignes retirées |
| --- | --- |
| `neo_recents.json` | 20 sur 80 (60 gardées) |
| fichiers `obs_2025_*.json` | 0 fichier, 0 ligne (aucun objet du tirage n'y figure) |

## 1. Qualité et schéma : aucune incertitude annoncée, seul le format 80 colonnes est rempli

### Les tables riches sont vides

Dans `apophis_obs.json` et dans les 20 fichiers `obs_2025_*`, `ADES_DF`, `OBS_DF` et `XML` valent `null`.
Seul `OBS80` est rempli (882 171 caractères pour Apophis). Le taux de remplissage des colonnes ADES est donc de 0 %.
Il n'y a ni rmsRA, ni rmsDec, ni mode, ni programme au sens ADES.

### Il y a 20 objets 2025, pas 23

Le dossier contient 20 fichiers `obs_2025_*.json`. Ce sont exactement les 20 objets du banc de réglage. Tous figurent dans `neo_recents.json`.

### Types de lignes MPC (Apophis)

| Type (colonne 15) | Lignes | Sort dans `lire_obs80` |
| --- | --- | --- |
| C (CCD) | 8 162 | lues |
| S (satellite, 1re ligne) | 1 364 | écartées |
| s (satellite, 2e ligne) | 1 364 | écartées |
| X (découverte remplacée) | 1 | écartée |
| **Total** | **10 891** | **8 162 lues** |

- Les 1 364 mesures depuis l'espace viennent de C57 TESS (1 322), C51 WISE (18), C53 NEOSSat (17) et du code 275 (7).
- Aucune ligne radar (R/r) ni roving (V/v) chez Apophis.
- Aucune ligne n'est écartée pour une longueur inférieure à 80, pour une station sans parallaxe ou pour un champ illisible.
- Toutes les stations des lignes lues sont présentes dans `ObsCodes.html`. Ce fichier compte 2 743 codes, dont 2 712 avec constantes de parallaxe.
- Corps neufs : 1 966 lignes, 1 918 lues. Les 48 lignes écartées sont toutes des lignes roving (V/v, 24 mesures), toutes sur 2025 SW. Le JPL en utilise 309, nous en lisons 290.

Colonne 14 (note 1) des lignes lues d'Apophis :
- vide : 5 558 ;
- `K` : 956 (images empilées, selon la table MPC, de mémoire) ;
- 24 autres codes de programme (`2` : 703, `1` : 474, `5` : 211, etc.).

Colonnes 57-65, qui doivent être vides : 1 398 lignes ne le sont pas.
- 1 364 sont les secondes lignes satellite (coordonnées), ce qui est normal.
- 33 lignes C portent une référence de publication à cet endroit : `MPS451674` (28, station C20, 2013) et `MPS123345` (5, station 691, 2004).
- S'y ajoute la ligne X.
- Sans effet sur `lire_obs80`, qui ne lit pas ces colonnes.

### Doublons

| Contrôle | Apophis | Corps neufs |
| --- | --- | --- |
| lignes strictement identiques | 0 | 0 |
| même station, même instant (10⁻⁷ j) | 1 | 0 |
| même station, moins de 1 s d'écart | 2 | 0 |

Les deux quasi-doublons d'Apophis :
- B67, 01/04/2021 : 0 s d'écart et 0,18″ de séparation ;
- B72, 06/03/2021 : 0,86 s et 0,50″.

Ce sont deux mesures distinctes d'un même instant. Elles comptent double dans l'ajustement.

### Précision affichée : elle dépend de la station, pas de l'année

| Champ | Grossier | Fin | Pas d'arrondi grossier → fin |
| --- | --- | --- | --- |
| temps (fraction de jour) | 5 décimales : 6 150 | 6 décimales : 2 012 | 0,864 s → 0,086 s |
| AD (secondes) | 2 décimales : 7 038 | 3 décimales : 1 124 | 0,15″·cos δ → 0,015″ |
| δ (secondes d'arc) | 1 décimale : 7 038 | 2 décimales : 1 124 | 0,1″ → 0,01″ |

- Trois stations portent 86 % des AD à 3 décimales : 568 Maunakea (421), O44 Lijiang (298) et C20 Kislovodsk (244).
- La part des AD fines vaut 95 à 100 % en 2006-2008 (station 568), 21 % en 2013 et 1,7 % en 2021.
- L'arrondi grossier ajoute au plus 0,15″/√12 ≈ 0,043″ en AD. C'est faible devant le RMS de 0,38″.
- Corps neufs 2025 : 82,6 % des temps à 6 décimales et 78 % des AD à 3 décimales.

![](../results/eda/fig06_precision_par_annee.png)
*Figure : `fig06_precision_par_annee.png`*

### Catalogues astrométriques (colonne 72)

| Catalogue | Mesures Apophis |
| --- | --- |
| Gaia DR2 | 2 122 |
| UCAC-4 | 1 481 |
| UCAC-3 | 974 |
| USNO-B1.0 | 854 |
| UCAC-2 | 716 |
| (vide) | 512 |
| 2MASS | 448 |
| USNO-A2.0 | 437 |
| PPMXL | 266 |
| UCAC-5 | 104 |
| 10 autres | 248 |

- Avant 2019, aucune mesure n'est réduite sur Gaia.
- Gaia représente 88,7 % des mesures en 2020 et 57,4 % en 2021.
- Corps neufs 2025 : Gaia (DR2, (E)DR3, DR1) pour 1 774 mesures sur 1 918 (92 %). ATLAS-2 en porte 126, UCAC-4 13, USNO-B1.0 5.
- Les libellés viennent de la table MPC des codes de catalogue. Elle est reprise de mémoire, car le site du MPC a renvoyé HTTP 403. Les codes W et X sont tous deux étiquetés « Gaia (E)DR3 », sans trancher.

![](../results/eda/fig07_catalogues_par_annee.png)
*Figure : `fig07_catalogues_par_annee.png`*

### Magnitudes

- Apophis : 7 125 mesures sur 8 162 ont une magnitude.
- Bandes : R 3 414, G 1 522, V 1 472, vide 1 335, puis r, o, c, L, w, I, B, z, g.
- Quantiles : minimum 13,9 ; 5 % 14,9 ; médiane 15,9 ; 95 % 18,9 ; maximum 21,7.
- Aucune magnitude hors de l'intervalle 10-26, tous fichiers confondus.

## 2. Couverture : deux apparitions, un hémisphère, des rafales de quelques minutes

### Les données sol d'Apophis s'arrêtent le 20/05/2021

- Première mesure : 15/03/2004. Dernière mesure sol : 20/05/2021.
- La dernière ligne du fichier, toutes lignes confondues, date du 09/04/2022 : c'est une ligne satellite.
- Il n'y a aucune mesure de 2022 à 2026. La consigne « 2004-2026 » ne correspond pas aux données.
- La ligne du README « observations 2021-2026 cachées » ne porte en fait que sur janvier-mai 2021.

| Année | 2004 | 2005 | 2006 | 2007 | 2008 | 2011 | 2012 | 2013 | 2014 | 2015 | 2019 | 2020 | 2021 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Mesures | 329 | 644 | 273 | 133 | 24 | 99 | 257 | 2 691 | 7 | 6 | 2 | 186 | 3 511 |

2013 et 2021 portent 76 % des mesures.

![](../results/eda/fig01_apophis_obs_par_annee.png)
*Figure : `fig01_apophis_obs_par_annee.png`*

Par mois calendaire :

| janv. | févr. | mars | avr. | mai | juin | juil. | août | sept. | oct. | nov. | déc. |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2 335 | 2 126 | 2 360 | 399 | 67 | 38 | 16 | 5 | 13 | 23 | 32 | 748 |

Décembre à mars portent 93 % des mesures. C'est la géométrie des apparitions, pas une saison d'observation.

![](../results/eda/fig02_apophis_obs_par_mois.png)
*Figure : `fig02_apophis_obs_par_mois.png`*

### Stations : forte concentration

- 237 stations au total.
- 17 stations font 50 % des mesures et 107 en font 90 %.
- Indice de Gini : 0,689. Indice de Herfindahl : 0,0223, soit l'équivalent de ≈ 45 stations égales.

| Rang | Code | Station | Mesures | Part | Cumul |
| --- | --- | --- | --- | --- | --- |
| 1 | C40 | Kuban State University | 448 | 5,5 % | 5,5 % |
| 2 | 568 | Maunakea | 445 | 5,5 % | 10,9 % |
| 3 | A84 | TUBITAK | 411 | 5,0 % | 16,0 % |
| 4 | N42 | Tien-Shan | 405 | 5,0 % | 20,9 % |
| 5 | D20 | Zadko | 391 | 4,8 % | 25,7 % |
| 6 | 071 | NAO Rozhen | 382 | 4,7 % | 30,4 % |
| 7 | O44 | Lijiang | 298 | 3,7 % | 34,1 % |
| 8 | C20 | Kislovodsk | 244 | 3,0 % | 37,1 % |
| 9 | I22 | Abbey Ridge | 154 | 1,9 % | 38,9 % |
| 10 | H45 | Arkansas Sky Obs. | 138 | 1,7 % | 40,6 % |
| 11 | 089 | Mykolaiv | 138 | 1,7 % | 42,3 % |
| 12 | T08 | ATLAS-MLO | 126 | 1,5 % | 43,9 % |
| 13 | 221 | IAS Hakos | 126 | 1,5 % | 45,4 % |
| 14 | P66 | Deokheung | 123 | 1,5 % | 46,9 % |
| 15 | 217 | Assah | 122 | 1,5 % | 48,4 % |

![](../results/eda/fig03_stations_concentration.png)
*Figure : `fig03_stations_concentration.png`*

Géographie (latitude géocentrique tirée de `ObsCodes.html`) :
- 7 360 mesures viennent du nord (90 %) et 802 du sud ;
- 214 stations au nord, 23 au sud.

![](../results/eda/fig04_stations_carte.png)
*Figure : `fig04_stations_carte.png`*

### Cadence : des sessions courtes et serrées

Une session regroupe les mesures d'une même station séparées de moins de 0,3 j.

| Mesure | Valeur |
| --- | --- |
| sessions | 1 076 (dont 5 d'une seule mesure) |
| mesures par session, médiane (10 %-90 %) | 4 (2-15) |
| durée de session, médiane (10 %-90 %) | 0,39 h (0,08-1,93 h) |
| écart entre mesures, médiane (5 %-95 %) | 2,35 min (0,49-30,1 min) |
| écarts de moins de 1 min | 16 % |

Les 8 118 mesures gardées ne sont donc pas 8 118 informations indépendantes. Elles forment environ 1 076 paquets.

![](../results/eda/fig05_cadence_intranuit.png)
*Figure : `fig05_cadence_intranuit.png`*

### Trous d'observation

Il y a 26 trous de plus de 30 jours. Les plus longs :

| De | À | Durée |
| --- | --- | --- |
| 03/01/2015 | 04/02/2019 | 1 493,6 j (4,1 ans) |
| 09/01/2008 | 04/03/2011 | 1 150,2 j |
| 04/02/2019 | 08/01/2020 | 337,9 j |
| 26/02/2014 | 03/01/2015 | 310,6 j |
| 09/03/2007 | 13/12/2007 | 279,0 j |
| 27/05/2013 | 13/01/2014 | 231,1 j |
| 08/05/2012 | 03/12/2012 | 208,8 j |

![](../results/eda/fig16_apophis_trous.png)
*Figure : `fig16_apophis_trous.png`*

## 3. Incertitudes : aucune n'est annoncée, les résidus montrent un facteur 17 entre stations

### Ce qu'on ne peut pas mesurer

Les distributions de rmsRA et rmsDec annoncés, par station et par époque, ne peuvent pas être calculées. Ces champs n'existent pas dans les données.

### Ce qu'on mesure à la place : les résidus du modèle `etat_2462000.json`

Il s'agit de l'état à 6 paramètres, sans Yarkovsky. J'ai réintégré l'orbite (`integre`), calculé les O-C (`residus`) et appliqué la règle de rejet de `ajuste.py`.

| Contrôle | Valeur |
| --- | --- |
| RMS recalculé | 0,3783″ (fichier : 0,3783″) |
| mesures gardées | 8 118 (fichier : 8 118) |
| mesures rejetées | 44, dont 24 de L28 et 5 de B04 |
| RMS AD·cos δ | 0,426″ |
| RMS δ | 0,324″ |
| résidu maximal | 7,71″ (2 mesures au-delà de 5″) |

La reproduction est exacte. Attention : la covariance de l'état suppose σ = 1″ pour chaque mesure, alors que le RMS mesuré vaut 0,378″.

### Par station (61 stations ayant au moins 30 mesures gardées)

- Le RMS combiné va de 0,061″ à 1,018″, soit un facteur 16,7. La médiane vaut 0,302″.
- 31 stations sur 61 ont un biais moyen à plus de 5 erreurs types.

| Station | n | RMS AD | RMS δ | Biais AD | Biais δ |
| --- | --- | --- | --- | --- | --- |
| O44 Lijiang | 298 | 0,063 | 0,060 | −0,020 | +0,027 |
| 221 IAS Hakos | 126 | 0,114 | 0,074 | +0,059 | −0,034 |
| D20 Zadko | 391 | 0,134 | 0,110 | −0,064 | +0,015 |
| 568 Maunakea | 445 | 0,157 | 0,097 | −0,018 | +0,019 |
| C40 Kuban | 447 | 0,324 | 0,259 | −0,048 | +0,081 |
| 071 NAO Rozhen | 382 | 0,572 | 0,330 | +0,062 | +0,017 |
| P66 Deokheung | 123 | 0,612 | 0,481 | −0,227 | +0,119 |
| **217 Assah** | **122** | **1,393** | **0,367** | **+1,390** | **+0,364** |
| L28 ISON-Castelgrande | 44 | 0,906 | 0,764 | −0,870 | −0,096 |
| L47 Piobbico | 44 | 1,018 | 0,906 | −0,113 | −0,150 |

La station 217 est un décalage pur, pas du bruit :
- 122 mesures, toutes de 2021, toutes réduites sur Gaia DR2 ;
- biais de +1,39″ en AD, soit 177 erreurs types ;
- son RMS est presque entièrement dû à ce biais ;
- elle passe le rejet, dont le seuil absolu est de 3″.

![](../results/eda/fig08_residus_par_station.png)
*Figure : `fig08_residus_par_station.png`*

### Par époque (années avec au moins 30 mesures)

- RMS en AD de 0,14″ (2007) à 0,65″ (2004).
- 2006-2008 sont dominées par la station 568.
- Biais en AD : +0,26″ en 2005 (14 erreurs types), +0,095″ en 2021 (12 erreurs types).

Dérive des résidus en 2021, sans la station 217 :

| Mois 2021 | n | Biais AD | Biais δ |
| --- | --- | --- | --- |
| janvier | 177 | +0,062 | −0,056 |
| février | 942 | +0,012 | −0,009 |
| mars | 1 882 | +0,030 | −0,023 |
| avril | 333 | +0,218 | −0,109 |
| mai | 21 | +0,435 | −0,284 |

Le biais croît en fin d'arc. C'est compatible avec un défaut du modèle, par exemple l'absence de Yarkovsky. Ce n'est pas démontré ici.

![](../results/eda/fig09_residus_par_annee.png)
*Figure : `fig09_residus_par_annee.png`*

### Par catalogue (biais confondus avec l'époque)

- Gaia DR2 : +0,186″ en AD sur 2 119 mesures, +0,11″ sans la station 217.
- 2MASS : RMS de 0,16″ / 0,09″, car ce catalogue est porté par la station 568.
- Toujours en 2021 et sans la station 217 :
  - mesures Gaia : biais AD de +0,119″, RMS de 0,307″ ;
  - autres catalogues : biais AD de −0,044″, RMS de 0,466″.
- L'écart Gaia / non-Gaia vaut 0,16″ en AD à époque égale.
- Les mesures Gaia sont plus serrées, mais décalées par rapport à une orbite ancrée surtout sur des catalogues anciens.

![](../results/eda/fig10_residus_par_catalogue.png)
*Figure : `fig10_residus_par_catalogue.png`*

Par précision affichée :
- AD à 3 décimales : RMS de 0,154″ / 0,097″ (n = 1 124) ;
- AD à 2 décimales : RMS de 0,454″ / 0,347″ (n = 6 994).

Cet écart reflète surtout les trois stations qui publient en 3 décimales, et non l'arrondi lui-même.

## 4. Corps neufs : « 3 h » veut dire une seule station, « 24 h » veut souvent dire deux nuits

| Objet | Lues | n 3 h | Arc 3 h (h) | n 24 h | Arc 24 h (h) | Stations 24 h | Mouvement (°/j) | Cibles 24 h (j) | Strate 3 h | Strate 24 h | Ligne * − 1re mesure (j) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2025 RH2 | 51 | 3 | 0,61 | 11 | 21,0 | 4 | 1,23 | 1,7 / 9,9 / 40,8 | oui | oui | 0 |
| 2025 RK1 | 279 | 3 | 0,92 | 8 | 20,7 | 3 | 0,31 | 3,0 / 10,8 / 31,8 | oui | oui | 0 |
| 2025 SJ15 | 105 | 2 | 0,01 | 4 | 23,5 | 1 | 4,88 | 7,0 / 33,6 | **non** | oui | 5,9 |
| 2025 SN3 | 60 | 3 | 0,64 | 22 | 18,1 | 6 | 1,64 | 1,5 / 8,7 / 37,7 | oui | oui | 0 |
| 2025 SV | 86 | 7 | 2,50 | 10 | 18,1 | 3 | 0,59 | 2,0 / 4,0 / 9,0 / 30,0 | oui | oui | 0 |
| 2025 SW | 290 | 4 | 0,48 | 34 | 23,3 | 9 | 1,80 | 1,5 / 3,3 / 7,0 / 30,1 | oui | oui | 0 |
| 2025 SX14 | 62 | 3 | 0,86 | 7 | 13,3 | 2 | 1,07 | 3,7 / 10,8 / 30,9 | oui | oui | 0 |
| 2025 TO8 | 125 | 4 | 1,02 | 15 | 20,8 | 4 | 4,03 | 1,8 / 3,2 / 7,7 / 31,0 | oui | oui | 0 |
| 2025 TZ2 | 148 | 3 | 0,92 | 3 | 0,92 | 1 | 0,35 | 1,6 / 4,9 / 38,8 | oui | **non** | 0 |
| 2025 UE12 | 43 | 2 | 0,22 | 3 | 23,1 | 1 | 0,19 | 2,0 / 10,1 / 39,4 | **non** | oui | 10,1 |
| 2025 UF4 | 102 | 9 | 2,51 | 20 | 23,7 | 5 | 3,06 | 1,6 / 3,6 / 9,9 / 37,3 | oui | oui | 0 |
| 2025 UG2 | 59 | 2 | 0,47 | 2 | 0,47 | 1 | 2,74 | 10,9 / 32,4 | **non** | **non** | 10,9 |
| 2025 UG5 | 57 | 8 | 2,18 | 13 | 23,3 | 3 | 0,15 | 1,9 / 3,8 / 7,9 / 34,9 | oui | oui | 0 |
| 2025 UO6 | 49 | 6 | 2,44 | 8 | 19,5 | 3 | 0,78 | 2,0 / 4,2 / 30,9 | oui | oui | 0 |
| 2025 UT12 | 52 | 8 | 2,34 | 15 | 22,3 | 4 | 1,17 | 1,7 / 9,6 / 31,7 | oui | oui | 0 |
| 2025 VA4 | 41 | 4 | 0,41 | 4 | 0,41 | 1 | 2,25 | 5,0 / 30,0 | oui | **non** | 5,0 |
| 2025 VB7 | 75 | 3 | 0,27 | 3 | 0,27 | 1 | 0,72 | 35,9 | oui | **non** | 20,9 |
| 2025 VP | 112 | 2 | 0,16 | 2 | 0,16 | 1 | 2,19 | 5,0 / 7,0 / 41,9 | **non** | **non** | 7,0 |
| 2025 VU2 | 55 | 3 | 0,88 | 3 | 0,88 | 1 | 0,40 | 10,9 / 39,0 | oui | **non** | 22,9 |
| 2025 XH3 | 67 | 3 | 0,43 | 3 | 0,43 | 1 | 1,22 | aucune | **non** | **non** | 84,0 |

Comment lire ce tableau :
- Le mouvement est calculé sur la fenêtre de 24 h.
- Les cibles appliquent la règle de `teste_grille` : premier horizon à J+1, 3, 7 ou 30, accepté avant 1,5·h + 1 j.
- Strate 3 h : au moins 3 mesures et au moins une cible.
- Strate 24 h : au moins 3 mesures, arc ≥ 12 h et au moins une cible.

| Variable | Médiane | Min-max |
| --- | --- | --- |
| mesures dans les 3 premières heures | 3 | 2-9 |
| arc dans les 3 premières heures | 0,75 h | 0,01-2,51 h |
| stations dans les 3 premières heures | 1 | 1-3 |
| mesures dans les 24 premières heures | 7,5 | 2-34 |
| arc dans les 24 premières heures | 18,8 h | 0,16-23,7 h |
| stations dans les 24 premières heures | 2,5 | 1-9 |
| mouvement apparent (24 h) | 1,2 °/j (≈ 3″/min) | 0,15-4,9 °/j |

Ce qui ressort :
- **Strate 3 h** : 15 objets sur 20.
  - 4 objets ont moins de 3 mesures : SJ15, UE12, UG2, VP.
  - XH3 n'a aucune cible.
  - Dans 14 cas sur 20, les 3 premières heures viennent d'une seule station.
- **Strate 24 h** : 13 objets sur 20. Les 7 autres ont moins de 12 h d'arc : TZ2, UG2, VA4, VB7, VP, VU2, XH3.
- Quand l'arc atteint 12 h, c'est qu'une deuxième nuit tombe dans la fenêtre. Elle arrive 0,53 à 0,96 j après la première mesure.
- n et arc sur 24 h ont une corrélation de Spearman de 0,676.
- **Pour 8 objets sur 20, la première mesure précède la ligne de découverte `*`** de 5 à 84 jours : SJ15, UE12, UG2, VA4, VB7, VP, VU2, XH3.
  - Pour 5 d'entre eux, cette première nuit est isolée : la suite arrive 5 à 84 jours plus tard.
  - Exemple : XH3, dont la première nuit (17/09/2025, F51) précède de 84 jours la découverte (10/12/2025, F52).
  - Ces fenêtres ne décrivent pas la nuit de la découverte.
- Stations de découverte : F51 Pan-STARRS 1 (6), G96 Mt. Lemmon (4), F52 Pan-STARRS 2 (3), V00 Kitt Peak-Bok (2), puis W94, W68, R17, N94 et W16 (1 chacune). Pan-STARRS découvre 9 objets sur 20.
- Fichiers et table SBDB concordent : l'arc complet de chaque fichier tombe à ±1 j du `data_arc` SBDB.
  - Écarts de nombre de mesures : SW −19 (mesures roving écartées), TO8 +6, RH2 +3, RK1 +2, TZ2 +1, UF4 +1.

![](../results/eda/fig11_corps_neufs_premieres_heures.png)
*Figure : `fig11_corps_neufs_premieres_heures.png`*

![](../results/eda/fig12_corps_neufs_mouvement.png)
*Figure : `fig12_corps_neufs_mouvement.png`*

## 5. Population : le banc ressemble aux 40 autres, mais la population entière est filtrée

`neo_recents.json` hors aveugle compte 60 objets. Premières observations entre le 02/09/2025 et le 10/11/2025.

| Variable | Médiane | Min | Max | Banc (médiane) | Autres (médiane) | p Mann-Whitney | p KS |
| --- | --- | --- | --- | --- | --- | --- | --- |
| q (UA) | 1,047 | 0,240 | 1,300 | 1,052 | 1,045 | 0,68 | 0,36 |
| e | 0,510 | 0,188 | 0,926 | 0,522 | 0,495 | 0,47 | 0,64 |
| i (°) | 7,7 | 0,97 | 134,0 | 6,1 | 8,7 | 0,34 | 0,36 |
| H | 22,67 | 17,57 | 25,04 | 22,97 | 22,52 | 0,51 | 0,92 |
| data_arc (j) | 68 | 31 | 406 | 56,5 | 79,5 | 0,064 | 0,25 |
| n_obs_used | 72 | 41 | 309 | 64,5 | 73,5 | 0,97 | 0,64 |

Classes (a = q/(1−e)) :
- population : Amor 35, Apollo 24, Aten 1 ;
- banc : Amor 14, Apollo 6, Aten 0.

Autres repères :
- 8 objets ont H < 20 et 12 ont H > 24.
- Un objet est rétrograde : 2025 VP, i = 134°. Il fait partie du banc.

![](../results/eda/fig13_population_distributions.png)
*Figure : `fig13_population_distributions.png`*

Corrélations de Spearman significatives (p < 0,05, n = 60) :
- i et H : ρ = −0,63. Les petits objets se trouvent à faible inclinaison, ce qui est compatible avec un biais de détection.
- H et data_arc : ρ = −0,34. Les objets faibles ont des arcs plus courts.
- q et e : ρ = −0,32.

Sur le banc seul, H et mouvement apparent ont ρ = 0,32 (n = 20, non testé), et H et magnitude des 24 premières heures ont ρ = −0,05.

![](../results/eda/fig14_population_correlations.png)
*Figure : `fig14_population_correlations.png`*

Ce que cela dit de la représentativité :
- Sur ces 6 variables, aucun test ne sépare le banc des 40 autres. data_arc est le plus proche du seuil (p = 0,064).
- Mais les 60 objets ont tous au moins 31 jours d'arc et 41 mesures. La table ne contient que des objets bien suivis.
- Un corps neuf réel peut être perdu après une nuit. Le banc ne représente pas ce cas.
- Ces tests sont peu puissants avec 20 objets contre 40.

## 6. Biais et pièges

- **Saisonnalité** : 93 % des mesures d'Apophis tombent de décembre à mars. C'est la géométrie, pas le climat.
- **Soleil** : aucune mesure sous 39,0° d'élongation solaire. 1 % sont sous 49,0°, 5 % sous 65,3°. Médiane : 133,6°.
- **Lune** (une valeur par session, fraction éclairée géocentrique) :
  - Lune à plus de 90 % : 15,0 % des sessions contre 20,5 % attendus si la phase était indifférente.
  - Lune à moins de 10 % : 23,9 % contre 20,5 %.
  - Test du khi² sur les quartiles : p = 6,5·10⁻⁷.
  - Séparation minimale Lune-objet : 6,7°. Quantile à 5 % : 33,3°.

![](../results/eda/fig15_ciel_soleil_lune.png)
*Figure : `fig15_ciel_soleil_lune.png`*

- **Survey dominant** : aucun survey ne domine Apophis (la première station fait 5,5 %). Les corps neufs, eux, sont découverts à 45 % par Pan-STARRS (9 sur 20).
- **Catalogue** : 0 % de Gaia avant 2019. Écart Gaia / non-Gaia de 0,16″ en AD en 2021.
- **Magnitude limite** : quantile à 95 % de 18,9 pour Apophis. Pour le banc, la médiane des 24 premières heures va de 18,2 à 22,7 selon l'objet. Les bandes sont mélangées et non converties.

Anomalies :

| Anomalie | Mesure |
| --- | --- |
| dates futures (après le 09/12/2026) | 0 |
| stations absentes de `ObsCodes.html` | 0 |
| stations sans parallaxe parmi les lignes C | 0 |
| magnitudes hors 10-26 | 0 |
| station 217 décalée de +1,39″ en AD | 122 mesures gardées par le rejet |
| référence MPS dans les colonnes 57-65 | 33 lignes C |
| table des secondes intercalaires | s'arrête au 01/01/2017 (à ma connaissance, aucune n'a été ajoutée depuis) |

## Ce que cela change pour la modélisation

Les recommandations sont classées par priorité.

1. **Pondérer par station.** Le poids unique (σ = 1″) ignore un facteur 17 entre stations. Il ignore aussi que le RMS vaut 0,378″, ce qui fausse la covariance. Prendre un σ par station, par exemple le RMS empirique de ce rapport, estimé hors échantillon (par apparition laissée de côté) pour éviter la circularité.
2. **Traiter les biais de station.** Exclure ou débiaiser la station 217 (+1,39″). Passer à un rejet relatif à chaque station plutôt qu'à un seuil absolu de 3″. Dans ce lot, 31 stations sur 61 ont un biais à plus de 5 erreurs types.
3. **Désépaissir les rafales.** 8 118 mesures forment 1 076 sessions, de 4 mesures médianes espacées de 2,35 min. Gonfler σ dans chaque session (par exemple √(n/4)) pour ne pas sous-estimer la covariance.
4. **Débiaiser les catalogues.** À époque égale, Gaia et les autres catalogues s'écartent de 0,16″ en AD. Il faut une table de corrections par catalogue et par zone du ciel, qui n'est pas dans le dépôt.
5. **Corps neufs : étiqueter les fenêtres.** Pour 8 objets sur 20, la première mesure précède la découverte. La strate « 24 h » contient le plus souvent deux nuits de deux stations, la strate « 3 h » une seule station. Ces trois traits doivent figurer comme variables de stratification dans les résultats du banc et du test O1, sans modifier le registre.
6. **Calibrer le bruit des corps neufs.** `nuage()` suppose σ = 0,6″. Dans les 3 premières heures, 14 objets sur 20 n'ont qu'une station : le bruit réel est celui de cette station. Par exemple, Pan-STARRS F51 a un RMS de 0,195″ / 0,131″ sur Apophis (n = 33).
7. **Lire les mesures roving.** 24 mesures de 2025 SW sont perdues, alors que le JPL les utilise. Les 1 364 mesures satellites d'Apophis sont écartées à juste titre, faute de lecteur pour la seconde ligne.
8. **Corriger les textes.** Le README parle d'observations 2021-2026, or les mesures sol s'arrêtent le 20/05/2021. La consigne parlait de 23 objets 2025, il y en a 20.
9. **Interpréter avec prudence.** La dérive des résidus en avril-mai 2021 (+0,22″ puis +0,44″ en AD) est à relire avec l'ajustement à 7 paramètres avant de conclure sur Yarkovsky.

## Limites de cette EDA

- Aucune incertitude annoncée n'existe. Les σ empiriques viennent d'une orbite ajustée sur ces mêmes mesures : ils sont optimistes et circulaires.
- L'orbite de référence n'a pas de Yarkovsky. Une partie des biais par époque et par catalogue peut venir du modèle.
- Les libellés des catalogues et des notes MPC sont repris de mémoire (site du MPC en HTTP 403). Les codes eux-mêmes sont mesurés.
- Le seuil de session (0,3 j) est arbitraire. La Lune est traitée vue du géocentre, sans hauteur ni horizon local.
- 20 objets de banc : les tests sont peu puissants. La règle de sélection de `neo_recents.json` n'est pas documentée ; les minima observés (31 j d'arc, 41 mesures) suggèrent un filtre.
- Les mesures 2025 sont figées au jour du téléchargement.
- Je n'ai pas calculé l'angle de phase de l'objet, la magnitude réduite, ni les biais par zone du ciel.
