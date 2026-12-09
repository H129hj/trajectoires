# Journal de bord : ce qui a changé, qui l'a décidé, ce qu'on en retient

Ce journal sert au rapport sur le travail complet, humain et IA. Il garde trace de ce que les commits ne disent pas :
- les changements de direction et leur raison ;
- les comparaisons faites et ce qu'elles ont tranché ;
- les erreurs, les nôtres comprises, et comment on les a vues ;
- le rôle de chaque agent IA, ce qu'il a rendu, et ce qu'on en a gardé ou jeté.

Qui : **Hugo** (humain, architecte et responsable GitHub) donne la direction et tranche. **L'IA orchestratrice** (Claude Opus 5.5, session principale) code, calcule, rédige et lance les agents. **Les agents** sont des instances IA à mission étroite. Ils travaillent en lecture seule, ou dans une copie isolée du dépôt que l'orchestratrice relit avant de fusionner.

Toutes les heures sont celles du 09/12/2026, heure de Paris, lues dans `git log`. Le détail chiffré de chaque
résultat est dans `docs/decouvertes.md` et dans `registry/`.

## 1. Les changements de direction

| Quand | Décidé par | Avant | Après | Pourquoi |
|---|---|---|---|---|
| matin | Hugo | travail centré sur Apophis | « ne reste pas appliqué à un cas Apophis, il faut un truc agnostique et prouvable par la justesse réelle » | un seul objet ne prouve rien de général. Apophis devient un point de la loi, pas la réponse |
| 14:25 | Hugo | problématique floue | « Dans quelle mesure peut-on prédire avec précision la trajectoire future d'un astéroïde à partir de données brutes d'observation astronomique ? » | une question d'équipe, chiffrable |
| 14:35 | Hugo | des tests au fil de l'eau | cadrage complet avant les tests : périmètre, arbre de problèmes et de sous-problèmes, carte des données et des manques | « faire de vrais tests niveau expertise max, en premier temps scope » |
| 14:58 | IA, sur les données | réponse par cas particuliers | la loi de précision devient la réponse principale | corroborée à l'aveugle sur 20 objets ; elle couvre tout géocroiseur |
| 15:02 | Hugo | littérature seule | veille Reddit, forums et méthodes récentes, puis le fil ELI5 « pourquoi les astéroïdes et pas la météo » | voir ce que disent les gens et les chercheurs, et poser la question du chaos |
| 15:06 | IA, sur la question d'Hugo | « le chaos limite la prédiction » | M20 : sur nos horizons, l'erreur croît en puissance, pas en exponentielle | mesuré sur 119 séries. Le chaos n'apparaît qu'aux rencontres proches (Apophis 2029) |
| 15:30 | Hugo | des résultats en tableaux | un laboratoire visuel qui montre les calculs en marche : balayage de la grille, nuages | voir chaque étape pour faire nos propres trouvailles |
| 15:40 | Hugo | partir des mesures déjà réduites du MPC | faire **nos propres observations** sur des images récentes, avec une chaîne complète | remonter d'un cran vers le brut |
| 15:45 | Hugo | — | « on n'a pas une vision primaire d'astronome mais de data scientist » | chaque étape devient un problème de données : détection = classification, calibration = régression, vérité terrain, base naïve, fuite |
| 16:20 | Hugo | des méthodes comparées une itération à la fois | un **tournoi** : 5 à 10 algorithmes sur les mêmes cas, le gagnant et le pourquoi | pour le rapport, et pour choisir notre algorithme en connaissance de cause |
| 16:22 | Hugo | paramètres écrits en dur dans les scripts | une vraie architecture de configuration, et un dossier `docs/pensee-ia/` avec la transcription exacte | « il faut une vraie archi » |
| 19:40 | Hugo | des tests jugés surtout en validation croisée | « différencier largement le cross et la machine à remonter le temps, tester tous nos tests en cross puis en temps, et comparer » | une validation croisée répond « comme les points déjà vus » ; la question réelle est « demain, sur des objets neufs ». Bancs 44 et 45, `docs/cross-contre-temps.md` |

## 2. Les résultats qui ont changé ce qu'on croyait

| Résultat | Ce qu'on attendait | Ce qu'on a mesuré | Ce que ça change |
|---|---|---|---|
| T1, loi à l'aveugle (14:56) | une loi simple tient | v1 réfutée d'une cellule, v2 corroborée (76 %) | la v2, avec son plancher de bruit de 0,42″, devient la réponse |
| Additif T1 (14:59-15:01) | les exclusions sont neutres | ce ne sont pas des exclusions neutres : en réintégrant les objets exclus, on tombe à 70,0 %, pile au seuil | « corroboré à la limite », écrit tel quel |
| Intégrateur (14:40) | erreur numérique négligeable | 1,7 km de biais sur 2029 à rtol 1e-11 | critère préécrit réfuté et publié |
| T2, honnêteté (15:55) | le sandwich corrige l'ellipse formelle | formelle 72-80 %, sandwich 46-66 %, pire. Honnête seulement à partir de 20 blocs | le remède usuel est faux sur les arcs courts (biais connu des petits nombres de blocs) |
| Réplication (16:33) | la loi v2 se réplique | réfutée : 65,4 % des cellules contre 70 % exigés. Biais +0,11 dex | ordre de grandeur oui, facteur 2 non. Le premier verdict « à la limite » annonçait ce risque (probabilité 0,32) |
| Tournoi des lois (16:45) | un modèle plus riche ou du gradient boosting battrait la v2 | aucun gain prouvé ; la moitié de la variance est propre à l'objet et instable dans la durée | la v3 passera par la géométrie de l'objet, pas par plus de variables d'observation |
| Tournoi des orbites (19:00) | notre grille gagne | aucun gagnant net ; à 24 h la méthode classique la plus simple suffit ; à 3 h rien ne prédit utilement | le travail utile est la fenêtre de 3 h, et le meilleur point vaut mieux que le centre du nuage (facteur 4,7) |
| Hors boucle « employé » (19:00) | Hugo : « sors du truc employé, bosse en liberté » | rôle passé en « direct » par le CEO | la session ne reçoit plus les relances du tableau d'actions |
| Des pixels à l'orbite (18:00) | Hugo : « continu » ; l'IA choisit de boucler la problématique au sens strict | 1 objet : nos pixels prédisent à 27″ à J+74 contre 123″ avec les positions MPC | la question « à partir de données brutes » a maintenant un chemin complet, pixel → position → orbite → prédiction jugée contre JPL ; un seul objet, à répliquer |
| Image, test sur champs jamais vus (17:30) | les quatre hypothèses tiennent | deux fois plus juste que ZTF (tenu), mais 0,087″ > 0,08″, rappel 82 % et incertitude trop petite | le rappel raté vient d'une nuit nuageuse que notre règle de tirage n'excluait pas : **défaut de protocole découvert par le test lui-même** ; le cœur de l'incertitude est honnête, les queues non |
| Croisée contre temps (20:00, corrigé 22:00) | le gradient boosting, meilleur en croisée naïve, resterait devant | il perd son avance dès qu'un objet entier est tenu à l'écart, et s'effondre en extrapolation de durée (1,01 dex contre 0,40) | d'abord lu « la v2 figée est la meilleure partout » ; un agent de vérification a montré que la v2 était jugée en partie sur ses propres objets d'apprentissage. Rejugée équitablement avec intervalles par objet : aucun modèle ne gagne dans le temps. Erreur de l'IA, vue par une contre-vérification |
| Calibration dans le temps (20:05) | une calibration ne se transfère pas | brute, 9,3″ (pointage) ; distorsion gardée et affine réajustée, 0,054″ contre 0,050″ | la distorsion est stable sur deux nuits et deux filtres : piste pour les poses pauvres en étoiles |
| Réplication des pixels à l'orbite (20:30) | M25 se réplique | 5 pannes réseau sur 10 ; reprises par un additif poussé avant : rien de décisif. 2 objets suivis jusqu'au bout, un pour nous (117″ contre 230″), un pour le MPC (33,5″ contre 13,6″) | le goulot est la cadence de ZTF (3-4 poses en 7 jours) et la fragilité de l'ajustement sur arc pauvre, pas le réseau. Un second défaut de protocole découvert par le test |
| Image, développement (16:13) | notre chaîne fait aussi bien que ZTF | 0,040″ contre 0,145″, 18 objets sur 18 | les mouvements propres de Gaia et le filtre adapté font l'écart |

## 3. Les comparaisons d'algorithmes faites

Avant le tournoi, une étape à la fois :
- **Une seule nuit** : MCMC (itération 2), grille (itération 3), grille adaptative (itération 4), grille systématique (itération 5).
- **Yarkovsky** : 6 ou 7 paramètres, pondération, débiaisage du catalogue.
- **Loi** : v1, v2 et modèle nul.
- **Incertitude** : formelle contre sandwich.
- **Croissance** : puissance contre exponentielle.
- **Intégrateur** : deux tolérances.
- **Orbite initiale** : une racine de Gauss contre toutes.

Le tournoi de la chaîne image est fait (`docs/tournoi-images.md`, 16:25-16:29) :
- **Détection** : 6 candidats.
- **Centroïde** : 4 candidats.
- **Calibration** : 6 candidats et 2 ablations.

Le facteur décisif vient d'une ablation : sans mouvements propres, l'erreur est multipliée par 2,5.

Le tournoi des orbites est en cours (`docs/tournoi.md`, agent en copie isolée) :
- **Une seule nuit** : 8 candidats, dont la Line of Variations de Milani et le Monte-Carlo de VA.
- **Plusieurs nuits** : 5 façons de calculer l'incertitude.
- **Mêmes cas pour tous** : tests appariés et correction de Holm.

## 4. Nos erreurs, et comment on les a vues

| Erreur | Vue par | Correction |
|---|---|---|
| Une réponse MPC vide mise en cache (O1-bis) | l'IA, au rejeu | remplacée, traces gardées, relance déterministe |
| « Facteur un million » dans le rapport | l'audit adversarial | 50 000 à 100 000 |
| « 76 % à un facteur 2 » laissait croire point par point | l'IA, en relisant | précisé : médianes de cellule. Point par point, c'est 34 % |
| Accord avec la littérature sur Apophis surestimé | l'IA, à la veille | corrigé : aucun facteur global publié, le nôtre est maison |
| Météo « quelques jours » | l'IA, à la veille | ≈ 2 semaines (Zhang et al. 2019) |
| Défaut NoneType du script 26 | l'IA, au premier verdict | déclaré dans un additif ; sensibilité refaite ; corrigé dans un module neuf (`initial.py`), sans toucher au script scellé |
| Sérialisation de la réplication (PicklingError) | le premier lancement | correctif scellé avant tout téléchargement |
| Réplication coupée par la fin de session | le garde-fou du script, qui refuse de relancer | additif de reprise listant par empreinte les 41 fichiers déjà là |
| Export du labo sans ρ̇ | le rendu de la page | ajouté, export relancé |
| Labo : rms arrondis à « 0 ″ », zéros affichés « donnée absente » | la vérification visuelle avant publication | corrigés avant publication |
| Image : détecteur par défaut trop peu profond | les étoiles Gaia comme étiquettes (complétude non monotone = appariements au hasard) | filtre adapté, seuil fixé sur l'image inversée |
| Tournoi image : candidat « naïf » parti de positions déjà affinées | l'IA : deux candidats identiques au millième, impossible | départ au pixel brut |
| Tournoi image : base ZTF jugée sur des positions arrondies | l'IA : 0,41″, incohérent avec la mesure directe de 0,117″ | base jugée sur les mêmes centroïdes que nous |

Ce qu'on retient pour le rapport : presque toutes ces erreurs ont été vues par une **incohérence entre deux mesures**.
Une seule mesure ne se contrôle pas : deux mesures du même objet qui divergent, si. C'est l'argument central pour
tester chaque étape par au moins deux chemins.

## 5. Les agents : missions, rendus, et ce qu'on en a fait

| Agent | Mission | Rendu | Gardé ou jeté |
|---|---|---|---|
| Audit adversarial (matin) | relire tous les statuts du dépôt en cherchant la faille | constats, dont le facteur un million et le seuil du rang | appliqués : `docs/audit/2026-12-09.md`, additif scellé |
| Débats contradictoires D1 à D4 | défendre puis réfuter chaque position, avec un juge | `docs/debats/` | verdicts repris dans les décisions |
| Veille Reddit et forums (2 à 3 agents) | lire ce que disent les gens et les chercheurs, sans compte | fils publics (2024 YR4, NEOCP, Find_Orb, ELI5 chaos) | `docs/veille.md`. Des affirmations corrigées par la suite (météo, Apophis) |
| Frontend du labo des orbites | une page HTML à partir d'un schéma de données | page de 7 sections | gardée ; deux défauts corrigés au rendu ; publiée |
| Revue experte de la chaîne | complétude de la chaîne, vue par un expert | coupé par la fin de session, rien rendu | à relancer si besoin |
| Conception de la chaîne image | sources d'images, état de l'art, plan, protocole, avec sources | rapport sourcé, chaque fait marqué « lu », « mesuré » ou « estimé » | `docs/chaine-images.md`. Ses estimations de volume ont été vérifiées par nous (38 Mo par pose) |
| Architecture de configuration (copie isolée) | sortir les paramètres en dur vers `configs/`, sans toucher au scellé | 13 configs, chargeur validé (`config.py`), 9 scripts migrés, `tests/test_configs.py` qui mord dans les trois sens (config, script scellé, préenregistrement) ; a relevé que la règle de choix des cibles était recopiée dans 4 scripts | fusionné après relecture : aucun octet scellé touché (diff vide), valeurs de 37 identiques au préenregistrement ; limites dites par l'agent : 6 scripts non rejoués, quelques contrôles faibles |
| Tournoi des orbites (copie isolée) | 8 candidats pour une nuit, 5 incertitudes, mêmes cas | 51 min de calcul, 17 variantes dont 9 ablations ; a déconseillé lui-même le gagnant désigné par sa règle (écart non significatif) et signalé 3 échecs de la LOV non résolus | fusionné : aucun octet scellé touché ; schéma de config ajouté à la fusion (M26) |
| Frontend du labo des images | une page à partir des données du labo image | page de 5 sections ; l'agent a relevé une erreur dans `docs/tournoi-images.md` (degrés choisis par la validation croisée) | page publiée après vérification du rendu ; le document est corrigé |
| Refonte du Laboratoire (DA Geste) | une page unique de 10 vues, en lecture seule | page rendue dans la réponse, testée sur les vrais JSON avec un banc DOM ; a relevé une divergence entre deux pipelines (une pose « non trouvée » ici, mesurée là) et qu'un chiffre de titre ne portait que sur la dernière pose | publiée après vérification du rendu (clair, sombre, 400 px) ; titre passé à la médiane (×4,6) ; vue 11 « Croisée contre temps » ajoutée par l'orchestratrice |

Règle tenue pour tous : un agent n'écrit ni dans le registre, ni sur un fichier scellé, ni dans le dépôt partagé.
L'orchestratrice relit, et seule elle commite dans `main`.

## 6. Ce qui reste à trancher ou à faire

- Verdict du test image sur 8 quadrants jamais vus (préenregistré, tag `prereg-test-images`).
- Fusion des agents configuration et tournoi des orbites, après relecture.
- Loi v3 (biais corrigé, nombre de nuits), à apprendre puis à juger sur un tirage neuf.
- Correction jackknife (CR3) de l'incertitude, à préenregistrer.
- Décisions d'Hugo encore ouvertes : licence, dépôt public ou non, invitations GitHub de l'équipe.
