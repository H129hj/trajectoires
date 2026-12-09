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
- **Essai 1, fait le 09/12, sur un champ de développement** (`pipeline/35_essai_images.py`, `results/images_essai1.json`).
  ZTF champ 520, CCD 11, quadrant 4, trois poses de décembre 2025 sur l'écliptique, une pose pesant 38 Mo **[M]**.
  Ce qu'on a appris, dans l'ordre où on l'a appris :
  1. Le détecteur par défaut de SEP ne descend qu'à G ≈ 19 : moins de 25 % des étoiles Gaia de G 19 à 20 sont trouvées,
     et 3 astéroïdes sur 18 sont manqués. Le catalogue ZTF fait mieux, avec 71 % de complétude.
  2. Le détecteur de manuel fait mieux que ZTF : 80 % de complétude, mesurée sur les étoiles Gaia de G 19 à 20.
     Il convolue l'image par la PSF, la divise par le bruit filtré et garde les maxima locaux de la carte S/N.
  3. Le seuil est fixé sans regarder les astéroïdes. On passe le détecteur sur l'image inversée, où toute détection est
     du bruit. À 4,5 σ, on compte de 13 à 16 fausses détections par pose, environ 0,5 %.
  4. La calibration se fait par régression des pixels vers le plan tangent, contre Gaia DR3 propagé à la date de la pose.
     Le degré est choisi par validation croisée à 5 blocs. Sur des étoiles jamais vues, l'erreur médiane est de 0,033
     à 0,055″, contre 0,07 à 0,12″ pour la calibration livrée par ZTF.
  5. Résultat contre JPL Horizons : 18 objets sur 18 trouvés. Notre erreur médiane est de 0,040″, celle du catalogue
     ZTF de 0,145″. Nos positions sont meilleures dans 78 % des paires (Wilcoxon p = 0,048).
  6. Le décalage d'horloge estimé par les données vaut −11 s (IC −30 à +9 s), donc compatible avec zéro. Le milieu de
     pose lu sur l'obturateur est le bon instant.
  7. Défaut : l'incertitude annoncée est trop petite d'un facteur 1,56, comme pour les orbites (T2).
- **Test, préenregistré** (`registry/prereg_test_images_2026-12-09.json`, tag `prereg-test-images`) : 8 quadrants-nuits
  jamais vus, tirés par une règle à graine fixe sur l'écliptique, de décembre 2025 à février 2026. Quatre hypothèses :
  justesse ≤ 0,08″, meilleur que ZTF, rappel ≥ 90 %, incertitude honnête une fois multipliée par 1,56.
  La règle de lecture (`pipeline/37_verdict_images.py`) a été poussée avant les résultats.
- **Essai 2 :** le même champ sur trois nuits, pour tester la liaison et nourrir notre chaîne d'orbite avec nos propres positions.

## Ce qu'on ne fera pas

Découvrir un géocroiseur inconnu pour de vrai. Il faudrait une cadence de plusieurs passages par nuit et un suivi rapide.
Il faudrait aussi un code d'observatoire du MPC, et battre des relevés qui trient déjà tout en temps réel.
Notre finalité est de **mesurer nous-mêmes, et de prouver la justesse de nos mesures** sur des objets connus.

## Résultat du test (T12), scellé le 09/12

`registry/verdict_test_images_2026-12-09.json`, tag `verdict-test-images`. Six quadrants-nuits sur huit, soit 14 poses.
Les deux autres ont échoué au téléchargement (HTTP 408), avant tout calcul sur leurs pixels. La règle de lecture
d'origine et sa version refactorisée rendent une sortie identique, octet pour octet.

| Hypothèse | Seuil | Mesuré | Verdict |
|---|---|---|---|
| H1, justesse | ≤ 0,08″ | 0,087″ (IC 0,076 à 0,111) | réfutée, de peu |
| H2, meilleur que ZTF | p < 0,05 | meilleur dans 81,7 % de 93 paires ; 0,087″ contre 0,176″ | **tenue**, p < 10⁻⁶ |
| H3, rappel | ≥ 90 % | 82,2 % (97 sur 118) | réfutée |
| H4, honnêteté | écart type dans [0,8 ; 1,25] | 2,87 | réfutée |

**Diagnostic, exploratoire, fait après le verdict :**
- **Les 21 objets manqués viennent tous d'un seul quadrant-nuit, le 10/02/2026.** Sa profondeur limite est de 16,7 à
  18,1 mag au lieu d'environ 20,5 : il y avait des nuages ou la lune. Le catalogue ZTF en manque 19 sur 21. Notre règle
  de tirage filtrait le seeing mais pas la profondeur : c'est **un défaut du protocole, pas de la chaîne**. Une fois
  retirés les objets plus faibles que la profondeur de leur image, on trouve 94 objets sur 95 (98,9 %), et ZTF 91.
- **H4 échoue à cause des queues, pas du cœur.** L'écart type robuste (MAD) des résidus normalisés vaut 0,67, mais
  2 % dépassent 5 σ. La cause : quelques objets mêlés à une étoile ou très faibles, comme 2000 CA86, à 2,0 et 2,3″ sur
  deux poses, où ZTF se trompe aussi sur l'une. Une incertitude honnête demande un modèle à queues épaisses (loi de
  Student ou mélange) et un drapeau « source contaminée », pas un facteur d'inflation unique.
- **Le transport du développement au test coûte un peu de justesse :** 0,040″ sur le champ de développement contre
  0,087″ en test. Une partie vient d'objets plus rapides, jusqu'à 44″/h, qui laissent une traînée de 0,4″ en 30 s.

**À corriger avant un second test :** la règle de tirage doit exiger une profondeur limite au moins 1 mag au-dessus des
objets éligibles. Le modèle d'erreur doit avoir des queues épaisses. Le centroïde doit être adapté aux traînées.

## Des pixels à l'orbite : premier essai, un objet (exploratoire)

`pipeline/42_orbite_depuis_pixels.py`, `configs/orbite_pixels.json`, `results/orbite_pixels.json`.

On suit (7605) Cindygraber, un astéroïde de la ceinture principale (V ≈ 17), sur **toutes** les poses ZTF qui le
contiennent du 26/11/2025 au 08/02/2026. Il y en a 30, dont 28 assez profondes, soit plus d'une magnitude au-delà de V.
Chaque position est mesurée **par nous** sur une découpe de 15′ de la pose : filtre adapté, calibration Gaia de degré
choisi par validation croisée. Puis on ajuste l'orbite avec notre chaîne, sur nos positions des 6 premiers jours
seulement, et on prédit toutes les poses suivantes.

| | Nos pixels | Positions du MPC, même fenêtre, même chaîne |
|---|---|---|
| Mesures sur 6 jours | 6 (une station, ZTF) | 23 (5 stations) |
| Justesse des mesures contre JPL | 0,032″ en médiane (26 poses) | — |
| Erreur de prédiction médiane jusqu'à J+74 | **27″** | **123″** |
| Pire erreur | 82″ | 385″ |

- **Croissance de l'erreur :** 0,2″ à J+9, 1,1″ à J+16, 3,7″ à J+25, 25″ à J+49. C'est une croissance en puissance de
  l'horizon, comme M20.
- **Comparaison à la loi v2 :** pour L = 6 j et H ≈ 74 j, la loi annonce environ 120″. Les positions du MPC tombent dessus.
  Nos positions font environ 4,6 fois mieux, ce qui est cohérent avec une erreur de prédiction proportionnelle au bruit
  des mesures.
- **Ce que ça ne prouve pas :** un seul objet. 6 positions donnent 12 coordonnées (ascension droite et déclinaison)
  pour 6 paramètres d'orbite : 6 degrés de liberté, c'est peu. Le rms de l'ajustement (0,013″) dit seulement que
  l'orbite passe par ces points, et la différence peut tenir à la chance. (Corrigé le 09/12 : nous avions écrit
  « aucun degré de liberté », ce qui confondait positions et coordonnées ; zéro degré, ce serait 3 positions.) Il faut le refaire sur une dizaine
  d'objets, avec préenregistrement : comparaison appariée « nos pixels contre MPC » et bootstrap sur les objets.

## Des pixels à l'orbite : réplication préenregistrée sur 10 objets (M28)

`pipeline/43_replication_orbite_pixels.py`, puis `pipeline/46_reprise_orbite_pixels.py`. Préenregistrement, verdict,
additif et résultat de reprise dans `registry/` (tags `prereg-orbite-pixels`, `verdict-orbite-pixels`,
`additif-orbite-pixels-reprise`).

| Objet | Issue | Nos pixels | MPC |
|---|---|---|---|
| Quintenmatsijs | suivi complet (6 positions à nous, 26 au MPC) | **117″** | 230″ |
| Vaasa | suivi complet après reprise réseau | 33,5″ | **13,6″** |
| 1995 UX5, 1989 KF, 2001 OV60, Boyan | 3 ou 4 positions ZTF dans la fenêtre de 7 jours (6 exigées) | — | — |
| 1999 NN11, Sveta, Starr | ajustement numériquement instable (valeurs infinies) | — | — |
| Davidvito | aucune racine de Gauss ne converge | — | — |

- **Verdict :** H1 non concluante (2 objets retenus, 6 exigés). H2 tenue : nos mesures sont justes à 0,048″.
- **Le défaut de protocole découvert, puis corrigé :** la règle ne distinguait pas panne réseau et échec de méthode.
  La reprise, déclarée avant d'être lancée, montre que ce n'était pas le vrai goulot.
- **Le vrai goulot, en deux parts (lecture corrigée) :** la cadence de ZTF, et des pannes **par pose** que la chaîne
  avale. Boyan et 2001 OV60 manquaient vraiment de poses dans la fenêtre. Mais 1995 UX5 et 1989 KF ont perdu 4 poses de
  leur fenêtre (sur 8 et sur 7) en HTTP 503 : `pipeline/42` les range en « non trouvée » sans nouvelle tentative, et
  l'additif de reprise ne retentait que les objets entièrement en échec. Quintenmatsijs a aussi perdu 4 de ses 10 poses.
  Quand la chaîne a juste assez de positions, l'ajustement diverge 4 fois sur 10.
- **Ce que ça change :** Cindygraber était favorable (6 poses en 6 jours). Sur les 3 objets suivis jusqu'au bout, nos
  pixels prédisent mieux 2 fois sur 3. C'est un indice, pas une preuve. La justesse des mesures, elle, se réplique.
- **Suite :** fixer la fenêtre en nombre de poses plutôt qu'en jours, ou joindre nos positions à celles du MPC, avec un
  nouveau préenregistrement. Rendre l'ajustement robuste aux arcs pauvres : un départ par la grille de la nuit unique
  plutôt que par Gauss.

