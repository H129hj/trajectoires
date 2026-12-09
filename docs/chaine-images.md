# Chaîne image : nos propres observations sur des images récentes

Aujourd'hui, la chaîne part de positions déjà mesurées par d'autres (fichiers du MPC). Cette étape remonte d'un cran :
partir des pixels d'images récentes et produire nous-mêmes les positions, puis les donner à notre chaîne d'orbite.

On pose chaque étape comme un problème de données, pas comme un geste d'astronome. Chaque étape a une entrée et
une sortie. Elle a aussi une métrique, une base naïve à battre, un jeu de validation et un piège connu.

Légende : **[S]** source lue, **[M]** mesuré par nous, **[E]** estimation à vérifier.

## Ce qu'on peut obtenir

| Source | Accès | Ce qu'elle apporte | Verdict |
|---|---|---|---|
| ZTF, images science (IRSA) | sans compte **[M]** | poses de 30 s, pixel 1″, profondeur ≈ 20,5, ciel nord tous les deux jours ; publiques jusqu'en février 2026 au moins **[M]** | **choix n°1** |
| ZTF, flux d'alertes | courtiers (ALeRCE, Fink, Lasair…) **[S]** | vignettes science, référence et différence, score real/bogus `drb`, objet connu le plus proche `ssnamenr` **[S]** | étiquettes prêtes ; accès à tester |
| SkyBoT (IMCCE), JPL SBIdent | sans compte **[M]** | astéroïdes connus dans un champ, à l'instant de la pose | **vérité terrain** |
| Gaia DR3 / DR4 | archive ESA | positions et mouvements propres des étoiles | **étiquettes de la calibration** |
| Pan-STARRS | sans compte | images de référence profondes, anciennes | gabarits |
| DECam (NOIRLab) | compte libre | profond, champ de 3 deg², rarement récent | second choix |
| TESS | sans compte | pixel de 21″ | trop grossier pour l'astrométrie |
| Rubin DP1, DP2 | réservé aux titulaires de droits **[S]** | — | hors de portée |
| NEOWISE | mission close en 2024 **[S]** | — | écarté |

Sources : `irsa.ipac.caltech.edu/docs/program_interface/ztf_api.html`, `ztf.ipac.caltech.edu/page/data-products`,
`zwickytransientfacility.github.io/ztf-avro-alert/schema.html`, `ssp.imcce.fr/webservices/skybot/`,
`ssd-api.jpl.nasa.gov/doc/sb_ident.html`, `dp1.lsst.io`.

## La chaîne, étape par étape

| # | Étape | Problème de données | Métrique | Base naïve | Piège |
|---|---|---|---|---|---|
| 1 | Choix du champ | échantillonnage, règle écrite avant tirage | objets connus de V < 19,5 dans le champ | champ au hasard | objets trop faibles : V ≈ 22 sur notre premier champ **[M]** |
| 2 | Acquisition | collecte | poses obtenues par nuit | une pose | l'instant d'une pose est son début ; le milieu vaut début + durée / 2 **[S]** |
| 3 | Fond et sources (SEP) | séparation signal / bruit | complétude contre Gaia selon la magnitude | seuil fixe à 5 σ | saturation, bords, traînées |
| 4 | Calibration astrométrique | **régression** pixels → ciel, Gaia comme étiquette | résidu RMS sur des étoiles tenues à l'écart | le WCS livré par IRSA | mouvements propres à propager à la date, réfraction différentielle |
| 5 | Détection des mobiles | soustraction d'images puis extraction | précision-rappel | seuil de signal sur bruit | fantômes de soustraction |
| 6 | Vrai objet ou artefact | **classification** (attributs puis réseau de type braai) | AUC, précision-rappel par magnitude | signal sur bruit seul | fuite entre apprentissage et test si on coupe par détection |
| 7 | Liaison | **association** entre poses, vitesse constante sur la nuit | paires correctes, pureté | voisin le plus proche | combinatoire quand les détections sont denses |
| 8 | Identification | appariement à SkyBoT / SBIdent | part des objets connus retrouvés | — | un objet inconnu faible pris pour un artefact |
| 9 | Rapport ADES | format, validation `valsubmit` | erreur contre JPL Horizons (″) | positions du MPC | champs obligatoires et incertitudes `rmsRA`, `rmsDec` |

Paquets : `sep`, `astrometry.net`, `astroquery` (Gaia, IMCCE, JPL), `sfft` (soustraction), `iau-ades`.
Méthodes récentes, lues : braai (Duev et al. 2019) pour le real/bogus. DeepStreaks (2019) et Irureta-Goyena (2025) pour les traînées.
THOR (Moeyens et al. 2021) et HelioLinC3D (`heliolinx`) pour la liaison. Stetzler et al. 2025 (`find-asteroids`) pour l'empilement.

## Protocole d'évaluation

1. **Vérité terrain par objets connus.** Pour chaque objet connu, on calcule l'erreur de notre position contre Horizons, en secondes d'arc.
   La date de comparaison est le milieu de la pose, et la station est le site de ZTF (code I41). On ne garde que les objets assez brillants pour être vus.
2. **Injection-récupération.** On injecte des astéroïdes synthétiques avec la PSF mesurée, sur une grille magnitude × vitesse.
   On en tire des courbes de complétude et de pureté. Un modèle appris sur du synthétique n'est jugé que sur du réel.
3. **Incertitudes.** Le résidu normalisé, (mesure − éphéméride) / σ annoncé, doit suivre une loi normale centrée réduite.
   On le vérifie par un QQ-plot et un test de Kolmogorov-Smirnov. C'est la même question que T2, en amont de la chaîne.
4. **Pas de fuite.** Apprentissage et test se séparent par nuit et par champ, jamais par détection. Les poses d'une même nuit sont corrélées.
5. **Préenregistrement.** Avant tout calcul, on scelle la règle de choix des champs, les seuils, les métriques et les critères d'arrêt.
   C'est le même protocole que pour le reste du dépôt.

## Premiers essais

- **Essai 0 (fait le 09/12) :** l'API ZTF et SkyBoT répondent sans compte. Il reste à mesurer la taille réelle d'une pose,
  à vérifier si les images de différence sont servies, et à écrire la règle de choix des champs.
- **Essai 1 :** une nuit, un champ avec 3 à 5 objets connus de V < 19,5, de 4 à 8 poses. Volume **[E]** : de 0,3 à 1 Go,
  beaucoup moins avec des découpes centrées sur les objets.
- **Essai 2 :** le même champ sur trois nuits, pour tester la liaison et nourrir notre chaîne d'orbite avec nos propres positions.

## Ce qu'on ne fera pas

Découvrir un géocroiseur inconnu pour de vrai. Il faudrait une cadence de plusieurs passages par nuit et un suivi rapide.
Il faudrait aussi un code d'observatoire du MPC, et battre des relevés qui trient déjà tout en temps réel.
Notre finalité est de **mesurer nous-mêmes, et de prouver la justesse de nos mesures** sur des objets connus.
