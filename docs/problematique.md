# Problématique, et données à réunir

Ce document pose la question du projet, la découpe en sous-questions réfutables, puis dit pour chacune quelles données il faut pour la trancher : celles qu'on a, celles qu'on doit obtenir, et celles qu'on peut ajouter. Il a été construit le 09/12/2026 par quatre analyses indépendantes, en lecture seule : problématique, inventaire des sources publiques, revue critique de nos données, puissance statistique. Les chiffres viennent des fichiers du dépôt ; ceux qui viennent d'un recomptage de la revue sont marqués « (revue) », à rejouer en script.

## 1. La problématique

> **Dans quelle mesure peut-on prédire avec précision la trajectoire future d'un astéroïde à partir de données brutes d'observation astronomique ?**

C'est la problématique de l'équipe. Notre réponse chiffrée est en tête du [rapport](rapport.md).

Pour y répondre, on l'a rendue testable sous deux angles :
- **un astéroïde très observé** (Apophis, 17 ans de mesures) : jusqu'où va la précision quand les données abondent ?
- **un astéroïde vu une seule nuit** : la question la plus dure, reformulée ainsi : *une seule nuit d'observations suffit-elle à annoncer où sera l'astéroïde dans un mois, avec une zone d'incertitude dont le taux de couverture annoncé est réellement tenu ?*

Pourquoi c'est difficile :
- une nuit mesure bien la direction de l'objet, mal sa distance ρ et sa vitesse le long de la ligne de visée ρ̇ ;
- l'équation de Gauss n'a pas de formule par radicaux (groupe S₈, `docs/preuves/E6.md`) : on cherche un nuage de solutions, pas une réponse ;
- ce nuage s'étire en banane, et les erreurs des télescopes sont corrélées par station et par nuit (`docs/decouvertes.md`, A5).

Pourquoi ça compte : la découverte et le suivi des géocroiseurs reposent sur ces arcs courts. Une région fausse mais annoncée sûre fait perdre l'objet ou lance une fausse alerte.

## 2. Sous-questions réfutables

| N° | Question | Ce qui la réfuterait | État |
| --- | --- | --- | --- |
| Q1 | À 24 h, la région à 95 % tient-elle son taux ? | couverture sous 85 % sur des objets jamais vus, mesurée avec un score qui voit l'allongement | O1 : 75 % ; O1-bis : 92 % ; écart dû au tirage (M14) ; puissance insuffisante |
| Q2 | À 3 h, existe-t-il un horizon où la région à 95 % reste utile (quelques degrés) ? | rayon médian au-delà de quelques degrés dès quelques jours | rayon médian de 6 262′ à J+30/60 : non informatif |
| Q3 | L'échec à 24 h vient-il de la direction faible ρ̇ ou des biais de station ? | des queues épaisses sur ρ̇ ne changent rien, ou la couverture bouge autant entre méthodes qu'entre tirages | indice : erreur d'environ 3 σ sur ρ̇ (M8) ; modéliser les biais ne change rien sur O1 |
| Q4 | Notre score de couverture surestime-t-il nos résultats ? | un rang de Mahalanobis local redonne les mêmes couvertures | angle mort démontré (M12) ; non corrigé |
| Q5 | À 3 h, un point estimé adapté à la banane bat-il le grand cercle ? | il ne le bat pas dans plus de 50 % des cas | notre centre perd dans 76 à 78 % des cas |
| Q6 | La frontière 3 h / 24 h est-elle une marche ou un continuum (stations, durée d'arc) ? | la couverture ne dépend ni du nombre de stations ni de la durée réelle | non testé : les arcs de 3 à 12 h sont exclus |

Q1 et Q4 sont liées : tant que Q4 n'est pas corrigée, toutes les couvertures sont des maxima.

## 3. Ce que nos tests peuvent et ne peuvent pas trancher

**Notre règle de verdict rejette une méthode parfaite presque à coup sûr.** C'est la découverte de méthode la plus importante de cette analyse (M15).
- La bande [35 ; 65] % du cœur est plus étroite que le bruit binomial. Avec 9 cibles, une méthode parfaite à 50 % n'a que 49 % de chances d'y tomber (seuls 4 ou 5 succès sur 9 passent).
- À 95 %, 9 cibles : une méthode parfaite passe le seuil de 85 % dans 93 % des cas.
- « Réfuté si un critère est manqué », sur 8 critères : une méthode parfaite est rejetée dans environ 96 % des cas à 9 cibles, 84 % à 13.
- À l'inverse, pour détecter une méthode à 80 % de couverture réelle contre 95 %, la puissance n'est que de 42 à 77 %.

Conséquence : nos « réfuté » à 3 h et à 24 h disent surtout que l'échantillon est trop petit pour cette règle. Seul le cœur à 3 h à un mois (7,7 % puis 15,4 %, sur deux tirages) est assez loin du critère pour être un vrai signal.

**Autres angles morts.**
- **La vérité est une observation.** C'est la première mesure MPC après l'horizon, avec l'erreur de sa station. Dans environ 28 % des cibles, la station de vérité est déjà dans la nuit d'ajustement : l'erreur systématique est partagée (revue).
- **Biais de survie.** L'univers de tirage (`neo_recents.json`, 80 objets SBDB) ne contient que des objets suivis au moins 31 jours. Les objets perdus après une nuit, cœur de la question, sont absents. La requête SBDB d'origine n'est pas conservée.
- **Univers étroit.** Trois mois d'automne 2025 ; 35 Amor, 24 Apollo, 1 Aten, aucun Atira (revue).
- **La strate 3 h ne teste rien à 95 %.** Les régions couvrent 95 à 104° de ciel : 100 % de couverture est trivial.
- **Effectif réel.** Les cibles d'un même objet partagent un ajustement : à 24 h, l'effectif est proche de 23 objets, pas de 69 cibles.

## 4. Données : ce qu'on a, ce qu'on n'exploite pas, ce qui manque

### Ce qu'on a (mesuré)

| Donnée | Volume | Remarque |
| --- | --- | --- |
| Apophis, OBS80 | 10 891 lignes, 2004-2021 au sol | `data/raw/apophis_obs.json` |
| Apophis, ADES | 9 527 lignes, dont 2 013 avec `rmsra` (864 utiles au sol, 2020-2021) | `data/raw/apophis_ades_2026-12-09.json` ; absent de la fiche des données |
| 60 géocroiseurs de 2025 (banc, O1, O1-bis) | 4 805 lignes, 148 stations, OBS80 seul | aucun ADES, aucune incertitude par mesure |
| Pré-découvertes | 26 objets sur 60 (revue) | variable de strate |

### Ce qu'on a mais qu'on n'exploite pas

- **Catalogue d'étoiles** (colonne 72) : jamais utilisé, alors que l'EDA voit un biais Gaia / non-Gaia de 0,16″.
- **Incertitudes ADES `rmsra` / `rmsdec`** : ignorées, σ = 0,5″ partout.
- **Mode CCD / CMOS** (758 lignes CMOS, 16 %), **notes** (images empilées), **magnitudes** : ignorés.
- **b = 0,206″** : mesuré sur 61 stations d'Apophis, appliqué tel quel aux 148 stations des corps neufs, sans vérification.

### Ce qu'on DOIT obtenir (sans quoi une conclusion reste fragile)

| Priorité | Donnée | D'où | Pour quelle question | Effort |
| --- | --- | --- | --- | --- |
| 1 | Les nuages entiers de chaque cible (au moins 200 points) | dérivé : `data/interim/`, à garder systématiquement (≈ 3 Mo pour 270 objets) | Q4, scores propres, rejouer sans recalcul | 0,5 j |
| 2 | Environ 270 objets tirés à l'aveugle, pour 100 évaluables à la cellule la plus rare (24 h × J+30/60) | API MPC `get-obs` + SBDB, univers élargi à 2024-2026 | Q1, Q6 | 1 à 2 j + calcul |
| 3 | La requête SBDB de l'univers, enregistrée avec ses paramètres | SBDB Query API | représentativité | 0,5 j |
| 4 | Des objets perdus après une nuit (biais de survie) | MPC (NEOCP, objets à une seule nuit) | Q1 sur le vrai cas visé | à évaluer |
| 5 | ADES des corps neufs : `trksub`, `mode`, `prog`, `rmsra` / `rmsdec` | API MPC `get-obs` au format ADES | blocs station-nuit, indépendance de la vérité | 2 h |
| 6 | Drapeau « station de vérité déjà dans la nuit d'ajustement » | dérivé des fichiers OBS80 | indépendance de la vérité | 0,5 j |

### Ce qu'on PEUT ajouter (enrichit)

- **Métadonnées de nuit** dérivées de DE440s et des positions de stations : hauteur du Soleil, phase et distance de la Lune, masse d'air. Pour voir si les échecs suivent la géométrie de la nuit (1 j).
- **b par survey** mesuré sur les résidus des corps neufs contre l'orbite JPL (1 j).
- **Arcs de 2 nuits** pour Q2 : une seconde nuit ramène-t-elle la région sous quelques degrés ?
- **Orbite JPL par objet, avec son incertitude**, comme vérité indépendante de nos propres ajustements.
- **Mesures d'Apophis de 2029**, pour juger le sceau.

L'inventaire des sources publiques (API, formats, licences) est en section 6.

## 5. Plan de mesure pour la prochaine série

1. **Score principal : uniformité des rangs** (Kolmogorov-Smirnov ou Cramér-von Mises). Il agrège toute la distribution : 40 à 60 cibles par cellule donnent au moins 80 % de puissance contre une région 1,36 fois trop étroite, contre 91 à 107 objets pour la couverture à 95 %.
2. **Rang de Mahalanobis local** à la place du rang isotrope ; couverture à 95 % en critère secondaire.
3. **Scores propres** pour comparer à la méthode naïve : log-score, score d'énergie sur la sphère, test apparié par objet.
4. **Multiplicité.** Holm pour « réfuté » ; « corroboré » exige que tous les critères passent, avec une puissance conjointe de 80 % (93 objets par cellule).
5. **Strates figées d'avance** : nombre de stations (1, 2-3, plus de 3), distance à la découverte (terciles), magnitude H (3 classes), pré-découverte, arc réel (3 h, 3-12 h, au moins 12 h). Les arcs de 3 à 12 h sont comptés et publiés, pas exclus en silence.
6. **Une graine par objet** (`SeedSequence.spawn`) ; exclusions écrites d'avance et comptées par motif ; aucune lecture avant la fin.

## 6. Sources publiques

Inventaire vérifié le 09/12/2026 sur la documentation officielle. Accès libre et sans clé, sauf mention contraire. Aucune licence n'est indiquée par le MPC ; les limites de débit ne sont pas documentées, ce qui ne veut pas dire qu'il n'y en a pas.

### À obtenir (DOIT)

| Source | Accès | Ce qu'elle apporte | Question |
| --- | --- | --- | --- |
| MPC, observations [`get-obs`](https://docs.minorplanetcenter.net/mpc-ops-docs/apis/get-obs/) au format **ADES** | API JSON | `rmsra` / `rmsdec`, catalogue (`astcat`), programme, `trkid` / `trksub` (tracklets), drapeau de découverte | incertitudes réelles, blocs station-nuit, indépendance de la vérité |
| MPC, [`query-identifier`](https://docs.minorplanetcenter.net/mpc-ops-docs/apis/query-identifier/) | API, 100 désignations par requête | lignées de désignations (provisoire → numérotée) | dédoublonner, relier une nuit à l'objet retrouvé |
| JPL [SBDB](https://ssd-api.jpl.nasa.gov/doc/sbdb.html) et [SBDB Query](https://ssd-api.jpl.nasa.gov/doc/sbdb_query.html) | API JSON | orbite et covariance JPL par objet ; population de tirage reproductible | vérité indépendante, univers élargi |
| JPL [Scout](https://ssd-api.jpl.nasa.gov/doc/scout.html) | API JSON, objets de la NEOCP, fenêtre de 30 jours | orbites échantillonnées d'un arc court, `sigma-pos` | **le concurrent direct** : notre méthode contre celle du JPL, sur les mêmes nuits |
| JPL [Horizons](https://ssd-api.jpl.nasa.gov/doc/horizons.html) | API | éphémérides de tout objet numéroté | contrôler la propagation |
| [Tables de débiaisage d'Eggl et al. 2020](https://ssd.jpl.nasa.gov/ftp/ssd/debias/) | archive de 9,4 Mo | correction du biais de chaque catalogue d'étoiles | biais systématiques (Q3) |
| Schéma de poids de [Vereš et al. 2017](https://arxiv.org/abs/1703.03479) | article ; implémentation dans [layup](https://layup.readthedocs.io/) | poids par station, date, magnitude | pondérer quand l'ADES n'a pas d'incertitude |

### Utile (PEUT)

| Source | Ce qu'elle apporte |
| --- | --- |
| Archives de la NEOCP (`neocp_obs_archive`, `neocp_prev_des`, tables répliquées du MPC) et [`get-obs-neocp`](https://docs.minorplanetcenter.net/mpc-ops-docs/apis/get-obs-neocp/) | des tracklets d'une seule nuit, y compris d'objets jamais retrouvés : la réponse au biais de survie |
| ESA [NEOCC](https://neo.ssa.esa.int/computer-access) (interface expérimentale) | orbites, covariances et résidus `.rwo` indépendants du JPL |
| MPC [`get-orb`](https://docs.minorplanetcenter.net/mpc-ops-docs/apis/get-orb/), [`cnd`](https://docs.minorplanetcenter.net/mpc-ops-docs/apis/cnd/) (quasi-doublons), [`obscodes`](https://docs.minorplanetcenter.net/mpc-ops-docs/apis/obscodes/) (types de station) | orbite MPC de référence, nettoyage, géométrie des stations à jour |
| [Gaia DR3, objets du système solaire](https://www.cosmos.esa.int/web/gaia/dr3) | 23 millions de positions sans biais de catalogue, pour mesurer nos vraies erreurs |
| [digest2](https://arxiv.org/abs/1904.09188) du MPC | score « est-ce un géocroiseur ? » d'un tracklet : une méthode naïve de plus |
| Rubin / LSST (station X05) | astrométrie de relevé moderne, déjà dans `get-obs` |
| [Find_Orb, `sigma.txt`](https://projectpluto.com/sigma.txt) | incertitudes de repli par station |

**Inutiles ici** : Sentry (risque d'impact), radar (sauf pour Apophis), NEO Surveyor (pas de données avant 2027), météo de nuit (aucune source publique liée aux observations : on la dérive de la géométrie, section 4).

### Pièges

- **Temps.** L'ADES est en UTC, CAD en TDB, Horizons au choix ; le format 80 colonnes arrondit le temps à environ 0,9 s.
- **Une API qui répond 200 peut être vide ou en erreur** (CAD, Scout, Horizons, et le MPC, comme vu sur O1-bis) : contrôler le contenu avant de le mettre en cache.
- **Ne pas pénaliser deux fois** les mesures d'une même nuit : certains résidus publiés sont déjà corrigés de √N.
- **Débiaisage.** Les tables d'Eggl corrigent l'astrométrie publiée, selon le champ `astcat`.
- **Désignations.** Formes packées et non packées coexistent ; les observations d'une désignation secondaire sont rattachées à la primaire.

## 7. Ordre de marche proposé

1. Garder les nuages et rejouer O3, O1 et O1-bis avec un rang de Mahalanobis (Q4) : tout le reste en dépend.
2. Télécharger l'ADES des 60 corps neufs, et calculer le drapeau « station de vérité partagée ».
3. Préenregistrer la série suivante (section 5) ; tirer environ 270 objets d'un univers SBDB enregistré.
4. Ajouter Scout comme second concurrent, à côté du grand cercle.
5. Construire un jeu NEOCP « une seule nuit, dont des objets perdus » pour mesurer le biais de survie.
