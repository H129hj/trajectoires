# Journal des décisions

Chaque décision de méthode est écrite ici avec son motif et ce qu'elle a changé. Les plus récentes sont en tête. Une décision remplacée reste dans le journal, marquée comme remplacée.

| N° | Date | Décision | Motif mesuré | Effet |
| --- | --- | --- | --- | --- |
| D-18 | 09/12/2026 | Itération 5 : covariance σ²I + b²11ᵀ par bloc station-nuit, b = 0,206″ mesuré sur Apophis ; test du mécanisme (itération 4 sur banc biaisé), porte, nouveau tirage à l'aveugle | O1 : 24 h réfuté ; l'EDA montre des biais de station (31 stations sur 61 à plus de 5 erreurs types) | Préenregistré (`registry/prereg_iter5_2026-12-09.json`) ; go d'Hugo (T16) |
| D-17 | 09/12/2026 | Verdict O1 scellé : 3 h corroboré prospectivement, 24 h réfuté. Pas d'itération 5 sans décision de l'équipe | Critères du préenregistrement appliqués tels quels ; l'observation exploratoire sur la pré-découverte n'entre pas dans le verdict | `registry/verdict_O1_2026-12-09.json` |
| D-16 | 09/12/2026 | Porte O3 de l'itération 4 passée : lancement d'O1 | 50 % : 40,8 % [27,7 ; 54,4] ; 95 % : 93,9 % [86 ; 99] ; χ²/ddl médian 0,269 à 24 h ; rayon à 95 % à J+30 (24 h) de 137′ à 15,5′ | Verdict et lancement scellés (`registry/verdict_O3_iter4_*`, `registry/lancement_O1_*`) |
| D-15 | 09/12/2026 | Itération 4 (`grille_adaptative`) : σ estimé sur la grille la plus fine, σ = max(0,5″, √(χ²/ddl)), zoom adaptatif jusqu'à une taille effective ≥ 30 | La v3 estimait σ sur la grille grossière : χ²min de 20 à 5·10¹¹ à 24 h (attendu ≈ ddl·0,25) ; sur 2 essais, χ²min retombe à 4,5 et 15,6 | Préenregistré (`registry/prereg_iter4_2026-12-09.json`) avant le banc complet ; go de l'équipe (Hugo) |
| D-14 | 09/12/2026 | Porte O3 réfutée : O1 n'est pas lancé comme résultat | Région à 50 % : 65,3 % des 98 cibles, hors de [40 ; 60] ; σ fixé à 0,8″ ou mal estimé alors que le vrai bruit vaut 0,5″ | Verdict scellé dans `registry/verdict_O3_2026-12-09.json` ; itération 4 (σ annoncé par station, convergence de la grille à 24 h) sur décision de l'équipe |
| D-13 | 09/12/2026 | Dépôt restructuré (data/src/pipeline/results/registry), sceaux protégés contre la réécriture | Un rejeu de l'étape 12 aurait changé l'horodatage, donc l'empreinte du sceau | `12_yarkovsky_sceau.py` écrit `results/apophis_2029_rejeu.json` si le sceau existe |
| D-12 | 09/12/2026 | Yarkovsky transverse A2/r² en 7e paramètre pour 2029 | Sans lui : 38 131,6 km, soit 120 km et 22 σ d'écart au JPL | 38 027,5 km ± 3,9 km ; A2 = −2,75·10⁻¹⁴ UA/j² |
| D-11 | 09/12/2026 | Le critère O3 du registre (50 % dans [40 ; 60]) remplace la première rédaction ([45 ; 55], R-hat < 1,01) | Écrite pour le MCMC, que la grille remplace | Critère scellé dans `registry/prereg_2026-12-09.json` |
| D-10 | 09/12/2026 | Méthode grille en (log ρ, ρ̇) à la place du MCMC | R-hat médian de 1,59 à 3 h ; cœur à 35 % au lieu de 50 % sur le banc synthétique | Calcul déterministe, 35 s par objet |
| D-09 | 09/12/2026 | Nouveau tirage à l'aveugle de 20 objets (graine 20261209), anciens exclus | Les 20 objets du banc ont servi au réglage (débat D3) | O1 préenregistré |
| D-08 | 09/12/2026 | Strates étiquetées par la durée réelle d'arc (3 h : ≤ 3 h ; 24 h : ≥ 12 h) | Des arcs « 24 h » ne duraient que quelques heures et contaminaient la strate | Strate 24 h épurée |
| D-07 | 09/12/2026 | Un seul a priori explicite : log ρ uniforme (équivaut à ρ⁻⁵ en cartésien) | Deux a priori incohérents coexistaient (ρ⁵ et uniforme), relevés par les agents de revue | Calibration interprétable |
| D-06 | 09/12/2026 | Vérité synthétique tirée de l'a priori (`plat=True`) | `sigma=1e6` bruitait aussi les directions : le banc testait autre chose | `synth_resultats_bug.json` gardé comme trace |
| D-05 | 09/12/2026 | Plan b recalculé avec EPS = 0 (`11_plan_b.py`, assertion) | `10_geometrie.py` héritait de l'adoucissement de `corps_neuf` : 38 176 km au lieu de 38 131,6 | Le plan b de `10_geometrie.py` ne fait pas foi |
| D-04 | 09/12/2026 | Adoucissement gravitationnel EPS = 3 000 km et ATOL 10⁻¹² pour les nuages seulement | L'intégrateur s'arrêtait sur des orbites qui frôlent la Terre | Jamais actif pour une prédiction publiée |
| D-03 | 09/12/2026 | Rang de la vérité par noyau gaussien sur la sphère | Plus juste qu'un rang par k plus proches voisins sur les nuages courbés | Thermomètre réussi (`00_thermometre_rang.py`) |
| D-02 | 09/12/2026 | Rejet robuste relatif : 3 × max(1 ; 1,4826 × médiane des χ) | Un seuil absolu rejetait toutes les observations (matrice singulière) | Ajustement stable sur 8 118 obs |
| D-01 | 09/12/2026 | Aucune orbite publiée lue avant la validation ; le JPL sert de comparaison, jamais d'entrée | Exigence de départ : tout reconstruire depuis le brut | Chaîne indépendante, écarts au JPL mesurables |
