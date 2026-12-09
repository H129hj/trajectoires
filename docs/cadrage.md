# Cadrage : périmètre, arbre de problèmes, cartes des données et des manques, plan de tests

Ce document décompose la problématique jusqu'au plus petit problème testable, puis confronte chaque sous-problème à ce qu'on a : données, méthode, validation, puissance. Il en sort la liste complète des manques et le plan des tests qui les comblent. Il complète [problematique.md](problematique.md) (questions et sources) et [rapport.md](rapport.md) (résultats).

Légende des états : ✅ fait et vérifié · 🟡 partiel ou fragile · ❌ manquant · ⏳ en cours.

## 1. Périmètre

| Dans le périmètre | Hors périmètre (assumé) | Frontière (à trancher) |
| --- | --- | --- |
| Géocroiseurs (Amor, Apollo, Aten) et Apophis | Comètes actives, objets interstellaires | Atira, astéroïdes de la ceinture principale |
| Astrométrie optique publiée par le MPC (80 colonnes, ADES) | Réduction d'images, photométrie fine | Données Gaia DR3 des petits corps |
| Prédiction de la position sur le ciel et de la distance à la Terre | Probabilité d'impact opérationnelle (Sentry, NEOCC) | Distance minimale d'orbite (MOID) dès une nuit |
| Horizons : 12 h à 8 ans | Siècles, évolution séculaire | Au-delà d'une rencontre proche (2029 et après) |
| Incertitude calibrée, tests préenregistrés à l'aveugle | Radar (sauf comme référence JPL) | Comparaison à Scout (JPL), à digest2 (MPC) |

## 2. Arbre de problèmes

### 2.1 La problématique de la problématique

Avant de répondre à « dans quelle mesure peut-on prédire avec précision la trajectoire future d'un astéroïde à partir de données brutes ? », il faut fixer le sens de chaque mot. Chaque choix ouvre un problème.

| Méta-problème | La question cachée | Notre choix | État |
| --- | --- | --- | --- |
| MP1 « mesure » | Mesurer quoi : erreur angulaire, km, couverture, probabilité, horizon ? | erreur angulaire et km, couverture des régions, horizon de prévisibilité | 🟡 pas de probabilité d'événement |
| MP2 « précision » | Exactitude (distance à la vérité), finesse (taille de la région), honnêteté (taux tenu), utilité (retrouver l'objet) ? | les quatre, mesurées séparément | 🟡 utilité seulement esquissée |
| MP3 « vérité » | Contre quoi juge-t-on ? Une observation (bruitée), le JPL (un modèle), le futur (2029) ? | les observations réelles ultérieures ; le JPL en comparaison | 🟡 28 % des vérités partagent une station avec l'ajustement |
| MP4 « un astéroïde » | Lequel ? Un cas (Apophis) ou n'importe lequel ? | loi agnostique sur 80 géocroiseurs | ⏳ apprentissage en cours |
| MP5 « données brutes » | Brutes jusqu'où ? Sans orbite publiée, sans pondération, sans débiaisage ? | astrométrie publiée, aucune orbite en entrée | ✅ (D-01) |
| MP6 « peut-on » | Comment le prouver ? Préenregistrement, aveugle, puissance, horodatage, réplication | registre scellé, tags poussés sur GitHub | 🟡 puissance insuffisante (M15) |
| MP7 « future » | Jusqu'à quand ? Où la prévisibilité s'effondre-t-elle ? | jusqu'à la prochaine rencontre proche | 🟡 mesuré sur Apophis seul (×3 260 en 2029) |

### 2.2 Problèmes et sous-problèmes

Chaque sous-problème (SP) est assez petit pour un test. La colonne « Preuve » donne le fichier qui le tranche, s'il existe.

**P1. Lire et nettoyer les données brutes**

| SP | Sous-problème | État | Preuve ou manque |
| --- | --- | --- | --- |
| 1.1 | Conversion des temps UTC → TT, secondes intercalaires | ✅ | `tests/test_temps.py` |
| 1.2 | Position des stations ; écarter satellites et stations mobiles | ✅ | `orbite.lire_obs80`, `ObsCodes.html` |
| 1.3 | Doublons et quasi-doublons | 🟡 | 2 doublons exacts (même station, < 1 s, < 0,5″) sur 12 919 mesures ; 1 229 paires sous le seuil de quasi-doublon du MPC (même station, < 60 s, < 5″) : surtout des poses successives, fortement corrélées, comptées comme indépendantes par l'ajustement |
| 1.4 | Mesures aberrantes | 🟡 | rejet robuste relatif (D-02) ; la station 217 (+1,39″) passe |
| 1.5 | Incertitude propre à chaque mesure | ❌ | σ = 0,5″ partout ; pas d'ADES pour les corps neufs |
| 1.6 | Biais des catalogues d'étoiles | ❌ | colonne 72 ignorée ; débiaisage d'Eggl non appliqué |
| 1.7 | Lignées de désignations (provisoire → numérotée) | ❌ | `query-identifier` non utilisé |

**P2. Modéliser les forces**

| SP | Sous-problème | État | Preuve ou manque |
| --- | --- | --- | --- |
| 2.1 | 12 corps, éphémérides DE440s | ✅ | Apophis 1,08″ sur 3 511 mesures cachées |
| 2.2 | Relativité du Soleil | ✅ | sans elle : 3,20″ |
| 2.3 | Yarkovsky | 🟡 | mesuré sur Apophis seul, ≈ 10 σ ; validation croisée réfutée |
| 2.4 | Masses des gros astéroïdes perturbateurs | ❌ | non modélisées ; effet non chiffré |
| 2.5 | Précision de l'intégrateur | 🟡 | testée : 1,7 km de biais sur 2029 à rtol 1e-11 (M16) ; passer à 1e-13 |
| 2.6 | Temps de lumière, aberration | ✅ | chaîne (`orbite.residus`) |

**P3. Déterminer une orbite à partir d'une nuit**

| SP | Sous-problème | État | Preuve ou manque |
| --- | --- | --- | --- |
| 3.1 | Solutions multiples de Gauss | ✅ | groupe S₈ prouvé (`docs/preuves/E6.md`) |
| 3.2 | Région admissible (lié au Soleil, pas satellite) | ✅ | `tests/test_admissible.py` |
| 3.3 | Densité des solutions sur la fibre (ρ, ρ̇) | 🟡 | grille adaptative ; erreur de 3 σ sur ρ̇ à 24 h (M8) |
| 3.6 | Orbite de départ quand l'arc s'allonge sans mesure nouvelle | ✅ | `src/trajectoires/initial.py` : Gauss sur trois mesures espacées ; 2025 UF10 converge (test `test_initial.py`) ; les pipelines gelés 26 et 28 gardent le défaut, déclaré (additif T1) |
| 3.4 | Choix du point publié | 🟡 | à 3 h, la méthode naïve gagne 76 à 78 % du temps (M10) |
| 3.5 | Apport de la magnitude pour borner la distance | ❌ | magnitudes présentes à 94 %, jamais utilisées |

**P4. Ajuster et propager sur un arc long**

| SP | Sous-problème | État | Preuve ou manque |
| --- | --- | --- | --- |
| 4.1 | Moindres carrés robustes | ✅ | `ajuste`, `yarkovsky.ajuste7` |
| 4.2 | Pondération par station ou par époque | 🟡 | testée sur Apophis : 0 km d'effet ; poids de Vereš non appliqués |
| 4.3 | Erreurs corrélées par station et par nuit | 🟡 | facteur 3,55 sur Apophis ; généralisé (T2) : ellipse formelle trop petite partout, sandwich fiable seulement à ≥ 20 blocs ; ⏳ correction jackknife |
| 4.4 | Croissance de l'erreur avec l'horizon | ✅ | erreur ∝ horizon^1,60 au-dessus du plancher (M19) |
| 4.5 | Rencontres proches et chaos | 🟡 | Apophis : ×3 260 en 2029 ; non vérifiable avant 2029 ; non généralisé |

**P5. Quantifier l'incertitude**

| SP | Sous-problème | État | Preuve ou manque |
| --- | --- | --- | --- |
| 5.1 | Score de couverture | 🟡 | rang isotrope aveugle à l'allongement (M12) |
| 5.2 | Scores propres (log-score, énergie) | ❌ | nuages non conservés |
| 5.3 | Honnêteté de l'ellipse d'un ajustement | ⏳ | préenregistré (H1, H2) |
| 5.4 | Uniformité des rangs (test global) | ❌ | plus puissant que la couverture à n égal |

**P6. Valider**

| SP | Sous-problème | État | Preuve ou manque |
| --- | --- | --- | --- |
| 6.1 | Vérité indépendante de l'ajustement | ✅ | T3 : écart de couverture à 95 % < 4 points (M17) ; effet sur le cœur à 50 % à confirmer |
| 6.2 | Préenregistrement et aveugle | ✅ | `registry/`, tags |
| 6.3 | Puissance | ❌ | une méthode parfaite échouerait 84 à 96 % du temps (M15) |
| 6.4 | Multiplicité des critères | ❌ | aucune correction |
| 6.5 | Références : méthode naïve, concurrents | 🟡 | grand cercle ✅ ; Scout (JPL) et digest2 ❌ |
| 6.6 | Horodatage externe | 🟡 | GitHub depuis le 09/12, 13 h ; pas pour les sceaux antérieurs |
| 6.7 | Reproductibilité | ✅ | `make`, 27 tests, CI verte |

**P7. Généraliser et rendre utile**

| SP | Sous-problème | État | Preuve ou manque |
| --- | --- | --- | --- |
| 7.1 | Loi de précision pour tout géocroiseur | ✅ | M19, corroborée à l'aveugle sur 20 objets |
| 7.2 | Autres familles d'objets | ❌ | univers : 35 Amor, 24 Apollo, 1 Aten, 0 Atira |
| 7.3 | Biais de survie (objets perdus) | ❌ | univers d'objets suivis au moins 31 jours |
| 7.4 | Nombre de stations contre durée | ❌ | 10 à 12 objets sur 15 à une station à 3 h |
| 7.5 | Utilité : retrouver l'objet dans un champ | 🟡 | voir 4.2 ci-dessous |
| 7.6 | Utilité : danger (MOID) dès une nuit | ❌ | fonction MOID à écrire |

## 3. Carte des données

| Source | Contenu et volume | Champs utilisés | Champs ignorés | Sert à | Limite |
| --- | --- | --- | --- | --- | --- |
| `apophis_obs.json` (MPC, 80 colonnes) | 10 891 lignes ; sol : 15/03/2004 → 20/05/2021 | temps, AD, Déc, station | catalogue, magnitude, notes, mode | P2, P4 | aucune incertitude par mesure |
| `apophis_ades_2026-12-09.json` (MPC, ADES) | 9 527 lignes | EDA seulement | `rmsra`/`rmsdec` (864 utiles au sol), `astcat`, `prog`, `trkid`, `seeing` | 1.5, 1.6, 4.2 | incertitudes surtout 2020-2021 |
| `obs_2025_*.json` (MPC, 80 colonnes) | 60 objets, 4 805 lignes, 148 stations | temps, AD, Déc, station | catalogue (92 % Gaia), mode CCD/CMOS (16 % CMOS), magnitudes (94 %) | P3, P5, P6, P7 | pas d'ADES ; 26 objets sur 60 avec pré-découverte |
| `neo_recents.json` (JPL SBDB) | 80 objets : q, e, i, H, arc, nombre de mesures | tirage | — | 6.2, 7.1 | requête d'origine non conservée ; biais de survie |
| `ObsCodes.html` (MPC) | plus de 2 500 stations | longitude, parallaxe | type de station (survey, suivi) | 1.2 | position fixe seulement |
| `de440s.bsp` (JPL) | éphémérides planétaires | positions des corps | — | P2 | sans les gros astéroïdes |
| `jpl_sbdb_apophis_*.json`, `jpl_cad_2029.json`, `horizons_2026.txt` | solution JPL d'Apophis | comparaison | covariance complète absente | référence | référence modèle, pas vérité |
| `results/eda/` | 16 figures, `eda_resume.json` | diagnostic | — | P1 | — |

## 4. Carte des manques

### 4.1 Matrice sous-problème × exigence

Une case vide veut dire que l'exigence est remplie.

| SP | Données | Méthode | Validation | Puissance | Action | Priorité |
| --- | --- | --- | --- | --- | --- | --- |
| 1.5 | ❌ ADES des corps neufs | ❌ pondération | | | télécharger l'ADES, pondérer par `rmsra` | haute |
| 1.6 | 🟡 catalogue présent | ❌ débiaisage | | | appliquer Eggl et al. 2020 | moyenne |
| 1.3 | | ❌ dédoublonnage | | | retirer les doublons exacts, mesurer l'effet | basse |
| 2.4 | ❌ masses | ❌ | | | perturber Cérès, Pallas, Vesta | basse |
| 3.4 | | 🟡 point publié | | | point de plus forte densité ; publier la région | moyenne |
| 3.5 | 🟡 magnitudes mêlées | ❌ | | | a priori sur H, borne sur ρ | basse |
| 4.3 | | 🟡 | ⏳ | | test d'honnêteté H1, H2 | **haute** |
| 4.5 | | 🟡 | ❌ invérifiable avant 2029 | | généraliser l'amplification à d'autres rencontres | moyenne |
| 5.1 | ❌ nuages non gardés | ❌ Mahalanobis | | | garder les nuages, rang local | **haute** |
| 5.2 / 5.4 | ❌ nuages | ❌ | | ✅ meilleur à n égal | scores propres, uniformité des rangs | haute |
| 6.1 | | | 🟡 | | drapeau « station partagée », couverture séparée | haute |
| 6.3 / 6.4 | ❌ 20 objets par test | | | ❌ | ≈ 270 objets, Holm, test d'uniformité | **haute** |
| 6.5 | ❌ Scout | | | | comparer sur les mêmes nuits | moyenne |
| 7.1 | | | ⏳ | 🟡 20 objets de test | loi de précision | **haute** |
| 7.2 / 7.3 | ❌ univers étroit | | | | élargir SBDB ; archives NEOCP | haute |
| 7.4 | 🟡 | | | ❌ | plan factoriel stations × durée | moyenne |
| 7.6 | | ❌ MOID | | | écrire le MOID, classer « dangereux » | moyenne |

### 4.2 Premier chiffre d'utilité (déjà mesurable)

Part des cibles dont la vraie position tombe à moins d'un demi-champ de la position prédite, pour un champ de télescope de 1° ou 3° de diamètre. Calcul exploratoire sur les résultats d'O1 et d'O1-bis.

| Nuit de départ | Horizon | Champ de 1° | Champ de 3° | Méthode naïve, champ de 3° |
| --- | --- | --- | --- | --- |
| 24 h | J+1/2 | 21/21 | 21/21 | 20/21 |
| 24 h | J+30/60 | 9/19 | 14/19 | 0/19 |
| 3 h | J+1/2 | 13/27 | 20/27 | 26/27 |
| 3 h | J+30/60 | 1/26 | 2/26 | 1/26 |

Lecture : avec 24 h d'observation, on retrouve trois objets sur quatre un mois plus tard dans un champ de 3°, la méthode naïve aucun. Avec 3 h, presque aucun.

## 5. Plan de tests

Chaque test est préenregistré avant son calcul, puis jugé contre de vraies observations. Ordre fixé par les dépendances.

| N° | Test | Sous-problèmes | Données | Critère | État |
| --- | --- | --- | --- | --- | --- |
| T1 | Loi de précision agnostique, apprise sur 60 objets, testée à l'aveugle sur 20 | 4.4, 7.1 | 80 objets | facteur 2 dans 70 % des cellules ; meilleure que le modèle nul | ✅ v1 réfutée (69 %), v2 corroborée (76 %), tag `verdict-T1` |
| T2 | Honnêteté de l'ellipse d'ajustement, formelle contre robuste | 4.3, 5.3 | 80 objets | H1 : formelle < 85 % ; H2 : robuste dans [85 ; 99] % | ✅ rendu, tag `verdict-T2-honnetete` : H1 tenue (72-80 %), H2 réfutée (46-66 %), M21 |
| T3 | Vérité indépendante : couverture et erreur avec et sans station partagée | 6.1 | O1, O1-bis | écart de couverture < 10 points | ✅ tenu (1,3 et 3,9 points), tag `verdict-T3` |
| T4 | Rang de Mahalanobis local et uniformité des rangs, nuages conservés | 5.1, 5.2, 5.4 | nuages régénérés | rangs uniformes (Cramér-von Mises) | à coder |
| T5 | Stations contre durée, plan factoriel | 7.4 | 60 objets | la durée prime si 2 stations sur 3 h < 1 station sur 24 h | à préenregistrer |
| T6 | Utilité : part retrouvée dans un champ de 1°, 3°, 7°, sur 80 objets et 7 durées | 7.5 | T1 | seuil d'usage, comparé à la méthode naïve | dérivé de T1 |
| T7 | Pondération par incertitude ADES | 1.5, 4.2 | ADES des 80 objets | gain sur l'erreur de T1 | données à télécharger |
| T8 | Amplification par rencontre proche, hors Apophis | 4.5 | objets à rencontre passée avec observations après | facteur d'amplification prédit contre mesuré | à concevoir |
| T9 | Grand tirage : ≈ 270 objets, Holm, uniformité | 6.3, 6.4, 7.2 | SBDB élargi | critères de T1 et T2 avec puissance de 80 % | à planifier |
| T10 | Concurrent : Scout (JPL) sur les mêmes nuits | 6.5 | objets NEOCP en direct | erreur appariée contre Scout | données à collecter en direct |
| T11 | Réplication de la loi v2 sur 100 objets neufs (juin-août 2025) | 6.2, 7.1 | SBDB été 2025 | critères de T1 | ✅ rendu, tag `verdict-replication` : **réfutée** (65,4 % des cellules), meilleure que le nul (C2 tenu), M22 |
| T12 | Chaîne image : nos positions sur pixels ZTF, 8 quadrants-nuits jamais vus | 1.1, 1.3 | ZTF déc. 2025-fév. 2026 | justesse ≤ 0,08″, meilleur que ZTF, rappel ≥ 90 %, incertitude honnête | ✅ rendu, tag `verdict-test-images` : H2 tenue (0,087″ contre 0,176″ pour ZTF), H1, H3 et H4 réfutées, M24 |
| T14 | Des pixels à l'orbite : nos positions contre le MPC, 10 objets tirés | 1.x, 4.x | ZTF nov. 2025-fév. 2026 | Wilcoxon apparié p < 0,05 sur ≥ 6 objets ; justesse ≤ 0,08″ | ✅ rendu, tag `verdict-orbite-pixels` : H1 non concluante (2 objets retenus, un pour chaque côté), H2 tenue (0,048″), M28 |
| T13 | Tournoi des algorithmes d'orbite, mêmes cas, tests appariés avec Holm | 3.x, 5.x | 15 objets d'apprentissage | gagnant et facteur décisif par ablation | ✅ fait (M26) : pas de gagnant net ; 24 h, Gauss + DC suffit ; 3 h, rien d'utile, meilleur point plutôt que centre |
