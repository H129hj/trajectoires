# Découvertes

Ce qu'on a appris de neuf, en astronomie et en méthode. Chaque ligne porte sa preuve, un fichier du dépôt, et son statut. Les statuts ont été **corrigés après l'audit adversarial du 09/12/2026** (`docs/audit/2026-12-09.md`) : plusieurs étaient survendus.

Statuts :
- **prouvé** : démonstration mathématique relue ;
- **corroboré** : un critère préenregistré tient sur des données jamais vues ;
- **mesuré** : un calcul du dépôt le montre, sans critère écrit d'avance ;
- **réfuté** : un critère préenregistré est manqué ;
- **ouvert** : hypothèse encore à trancher.

Aucun résultat n'est « validé » : il faudrait deux corroborations, une réplication et un tiers.

## Astronomie

| N° | Découverte | Chiffres | Preuve | Statut |
| --- | --- | --- | --- | --- |
| A1 | L'effet Yarkovsky d'Apophis se mesure depuis l'astrométrie optique brute seule, sans radar ni orbite publiée en entrée. Il faut les trois apparitions | A2 = −2,75·10⁻¹⁴ UA/j². σ robuste (erreurs groupées par station-nuit) 2,59·10⁻¹⁵, soit **≈ 10,6 σ** ; 8,9 σ si l'on groupe par station. Le σ formel (7,3·10⁻¹⁶, « 38 σ ») supposait des erreurs indépendantes et ne tient pas. JPL : −2,902·10⁻¹⁴, à 0,6 σ robuste | `registry/apophis_2029_scelle.json`, `results/audit_yark_cluster.log` | mesuré. Appui faible de la fin d'arc (A8). La validation croisée préenregistrée est réfutée (M11). Le terme a été ajouté après avoir vu l'écart au JPL (D-12) |
| A2 | Sur 2029, l'écart de 16 km au JPL n'est pas significatif | σ robuste de la distance 2029 ≈ 20,7 km (calcul de l'auditeur, rejeu en cours : `results/audit_yark2029.log`). Le σ scellé de 3,9 km est formel | `pipeline/audit/yark2.py` | mesuré. Le sceau reste tel quel et sera jugé par les mesures de 2029 |
| A3 | Les variantes de traitement déplacent 2029 de quelques kilomètres, bien en deçà du σ robuste | A2 du JPL imposé : −5,7 km. Pondération par station : 0 km. Catalogues recentrés (analyse circulaire) : +5,3 km | `results/yarkovsky_comparaison.json`, `results/yarkovsky_pondere.json`, `results/yarkovsky_debiaise.json` | mesuré. Ces écarts ne décomposent rien : ils sont dans le bruit |
| A4 | Une station biaisée traverse le rejet robuste | Station 217 : +1,39″ en AD sur 122 mesures de 2021 (177 erreurs types) | `docs/eda.md` §3 | mesuré |
| A5 | Les erreurs réelles sont corrélées par station et par nuit | b par station-nuit, sur les résidus d'Apophis : 0,30″ en AD, 0,27″ en Déc ; dispersion interne à un bloc 0,27″ | `results/audit_yark_cluster.log`, `docs/eda.md` | mesuré |
| A6 | En 2029, Apophis passe à 3,5 rayons de capture de la Terre | b = 48 424 km, rayon de capture 13 773 km, v∞ = 5,841 km/s (identique au JPL) | `results/planb-sortie.txt` | mesuré, concordant avec le JPL |
| A7 | La chaîne de zéro prédit des observations cachées d'Apophis à environ 1″ | Janv.-mai 2021 caché : 1,08″ médiane. Ajustement 2004-2007 seul : 4,2″ sur 2008-2021 | `results/valide-sortie.txt` | mesuré (aucun critère écrit d'avance) |
| A8 | Yarkovsky améliore la prédiction de la fin d'arc cachée | Avril-mai 2021 : 0,306″ avec A2 contre 0,437″ sans | `registry/verdict_yarkovsky_fin_arc_2026-12-09.json` | appui faible. Préenregistré, mais conçu après l'échec de la validation croisée, avec un intervalle choisi en connaissant A2. La fenêtre coïncide avec la dérive des résidus vue par l'EDA, que tout terme en t² absorberait |

## Méthode

| N° | Découverte | Chiffres | Preuve | Statut |
| --- | --- | --- | --- | --- |
| M1 | Le bruit d'une mesure doit s'estimer sur l'optimum raffiné, pas sur la grille d'exploration | Itération 3 à 24 h : χ²min de 20 à 5·10¹¹, σ jusqu'à 146 391″ pour un vrai bruit de 0,5″ | `registry/verdict_O3_2026-12-09.json` | mesuré |
| M2 | Ce qui fait échouer une grille fixe, c'est la largeur absolue de la postérieure dans la fibre (ρ, ρ̇), pas le conditionnement de Fisher | Conditionnement plus mauvais à 3 h (6,8·10⁶) qu'à 24 h (6,4·10³), mais échec à 24 h seulement | `results/geometrie-sortie.txt` | mesuré |
| M3 | Un zoom adaptatif (au moins 30 nœuds effectifs) répare la grille sur vérité connue | Porte O3, itération 4 : 40,8 % à 50 % (une seule cible au-dessus de la borne), 93,9 % à 95 %. Échecs persistants : SX14 et UE12 à 24 h | `registry/verdict_O3_iter4_2026-12-09.json` | passé de justesse, sur les cas qui ont servi au réglage, avec un banc non représentatif (vérités trop proches, bruit blanc) |
| M4 | Le rms d'un ajustement ne départage pas deux modèles proches | rms de 0,3633″ avec A2 = −2,75 et avec −2,90 (·10⁻¹⁴) | `results/yarkovsky_comparaison.json` | mesuré |
| M5 | Un banc « corps neuf » bâti sur les premières nuits contient des nuits de pré-découverte | 8 objets sur 20 ; une seule station dans la fenêtre 3 h pour 14 objets sur 20 | `docs/eda.md` §4 | mesuré |
| M6 | À l'aveugle, à 24 h, les régions sont trop sûres d'elles | Région à 95 % : 75 % (J+1/2) et 71,4 % (J+30/60), sous 85 %. L'échec tient à 2 objets sur 9 | `registry/verdict_O1_2026-12-09.json` | réfuté selon la règle, statistiquement peu concluant (8 et 7 cibles) |
| M7 | À l'aveugle, à 3 h, le cœur des régions est trop étroit à long terme, et les régions à 95 % n'informent pas | Région à 50 % : 36,4 % à J+1/2, **7,7 %** à J+30/60 (43,9 % toutes cibles confondues). Rayon à 95 % jusqu'à 10 730′ dès J+1/2 | `registry/additif_audit_2026-12-09.json`, `results/audit_o1.log` | **non corroboré** (réfuté en lecture stricte, par fenêtre : `pipeline/24_verdicts.py`). Le critère à 50 % était ambigu dans le préenregistrement ; la lecture favorable avait été retenue sans le dire |
| M8 | À 24 h, les échecs viennent d'une erreur d'environ 3 σ sur la vitesse radiale ρ̇, la direction la plus faible ; la distance ρ est juste | UV : ρ à −1,0 σ, ρ̇ à −2,8 σ. VH1 : −0,4 σ et +3,1 σ. UQ4 (couvert) : 0,0 σ et +0,2 σ | `pipeline/exploratoire/diag_rho_point_24h.py` | ouvert, exploratoire |
| M9 | Des biais de station peuvent, en principe, faire échouer la strate 24 h | Banc synthétique biaisé, itération 4 : 82,4 % à 95 % à 24 h, 90,9 % à 3 h | `registry/verdict_iter5_T5ab_2026-12-09.json` | prédiction préenregistrée tenue (T5a), sur un banc circulaire. Sur les objets d'O1, modéliser ces biais (itération 5) ne change rien à 24 h |
| M10 | À 3 h, le grand cercle bat notre centre comme point estimé ; à 24 h, notre centre gagne à chaque fois | 3 h : 24 % (156,9′ contre 34,9′) ; 24 h : 100 % (0,64′ contre 18,6′) | `results/aveugle_O1_resultats.json` | mesuré |
| M11 | Une validation croisée qui retire une époque entière peut rendre un paramètre non identifiable | A2 ajusté sur deux apparitions : +4,7, −16,7 et −10,3 (·10⁻¹⁴) | `registry/verdict_validation_croisee_2026-12-09.json` | réfuté (préenregistré). Lecture « identifiabilité » faite après coup |
| M12 | Notre thermomètre a un angle mort : le rang par noyau isotrope ne voit pas un excès de confiance dans le petit axe d'un nuage allongé | Vérité 10 fois plus dispersée que le nuage dans le petit axe, couverture affichée à 95 % : 22 % pour un nuage rond, 25 % à 10:1, mais **93 %** à 100:1 et 94 % à 1 000:1 (rien de détecté) | `pipeline/audit/rang.py`, `results/audit_rang.log` | mesuré. Toutes nos couvertures peuvent être optimistes |
| M13 | Le blanchiment de l'itération 5 n'est exact que si σ = 0,5″, et la valeur supposée de b (0,206″) est sous le b réel par station-nuit (0,30″ et 0,27″) | Les coefficients sont calculés à σ0, puis σ est réestimé sans les recalculer. b = 0,206″ venait des biais moyens par station, pas par station-nuit | audit, constat 6 | mesuré (défaut de code) |
| M14 | Sur O1-bis, la région à 95 % tient à 24 h, mais ce n'est pas grâce à l'itération 5 | O1-bis : 92,3 % et 91,7 %. Itération 5 rejouée sur les objets d'O1 : 75 % et 71,4 %, exactement comme l'itération 4. Rayon médian à J+1/2 : 0,7′ sur O1-bis contre 0,3′ sur O1. Cœur à 50 % à 69,2 % | `registry/verdict_O1bis_2026-12-09.json`, `results/aveugle_O1_retro_iter5.json` | réfuté selon la règle ; l'amélioration vient du tirage (objets aux régions plus larges), pas de la méthode |
| M15 | Notre règle de verdict rejette une méthode parfaite presque à coup sûr | Bande [35 ; 65] % du cœur plus étroite que le bruit binomial : à 9 cibles, une méthode parfaite y tombe 49 % du temps ; sur les 8 critères, elle est rejetée dans 96 % des cas (84 % à 13 cibles). Contre une couverture réelle de 80 %, puissance de 42 à 77 % seulement | `docs/problematique.md` §3 (binomiale exacte) | mesuré. Les « réfuté » d'O1 et d'O1-bis disent surtout que l'échantillon est trop petit, sauf le cœur à 3 h à un mois (7,7 % puis 15,4 %) |
| M16 | L'erreur numérique de l'intégrateur n'est pas négligeable sur plusieurs années | rtol 1e-11 contre 1e-13 : 1,2 km d'écart en 2021, 1,8 km en 2029 ; distance de 2029 trop grande de 1,7 km (converge à 0,08 km près entre 1e-12 et 1e-13) | `results/convergence_integrateur.json` | mesuré ; critère préécrit (< 1 km) réfuté. Sous le σ robuste de 2029 (20,7 km), mais 0,45 σ formel |
| M17 | La vérité de nos tests est indépendante de l'ajustement, au sens du critère préenregistré | Couverture à 95 % : écart de 1,3 point (3 h) et 3,9 points (24 h) entre cibles vues par une station de la nuit d'ajustement et les autres. Mais le cœur à 50 % est plus souvent atteint avec station partagée (75 % contre 56 % à 24 h) | `registry/verdict_verite_independante_2026-12-09.json` | critère tenu (T3) ; effet sur le cœur non prévu, à confirmer |
| M18 | La rencontre de 2029 rend Apophis imprévisible au-delà | σ de position : 21 km en 2028, 68 000 km en 2030 (× 3 260), 650 000 km en 2036 | `results/horizon_apophis.json` | hypothèse écrite avant lancement tenue ; ordre de grandeur cohérent avec la littérature (≥ 4 ordres, arXiv 0903.2727) ; invérifiable contre le réel avant 2029 |
| M19 | **Loi de précision agnostique** : l'erreur réelle de prédiction d'un géocroiseur ne dépend, à l'ordre de grandeur, que du rapport horizon / durée observée, au-dessus d'un plancher égal au bruit des mesures | erreur ≈ √(0,42″² + (2,1″ × H^1,60 / L^1,58)²) ; R² = 0,83 sur 903 points (60 objets) ; à l'aveugle sur 20 objets : 75,9 % des cellules à un facteur 2, biais −0,02 dex | `registry/verdict_loi_precision_2026-12-09.json` | **corroboré prospectivement** (v2). Réserves : deux lois testées, biais de survie, 20 objets, 6 exclusions non neutres (`registry/additif_T1_2026-12-09.json`) |
| E6 | L'équation de Lagrange a pour groupe de Galois S₈, y compris pour la famille physique de Gauss | Point témoin r⁸ − 3r⁶ + 2r³ − 1 ; dominance vérifiée numériquement (rang 4) | `docs/preuves/E6.md`, `results/dominance_E6.json` | prouvé (relu par des agents indépendants). Ce qui n'en découle pas : « donc il faut raisonner en régions » |

## Ce qui trancherait les questions ouvertes

| Priorité | Question | Expérience | Critère |
| --- | --- | --- | --- |
| 1 | Nos couvertures sont-elles optimistes (M12) ? | Rang par Mahalanobis local ou noyau anisotrope ; rejouer les bancs en gardant les nuages | Couvertures recalculées sur O3, O1, O1-bis |
| 2 | Les scellés précèdent-ils vraiment les calculs ? | Horodatage externe (push vers un dépôt distant, ou OpenTimestamps) avant chaque calcul | Une preuve d'antériorité indépendante de l'horloge locale |
| 3 | La méthode tient-elle à l'aveugle avec assez de puissance ? | Au moins 100 objets, une graine par cas, bruit réaliste dans le banc (b mesuré, valeurs aberrantes) | Mêmes seuils qu'O1, avec correction de multiplicité |
| 4 | D'où vient l'erreur sur ρ̇ à 24 h (M8) ? | Vraisemblance à queues épaisses ou inflation dans la direction faible, puis nouveau tirage | Couverture à 95 % ≥ 85 % à 24 h |
