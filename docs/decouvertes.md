# Découvertes

Ce qu'on a appris de neuf, en astronomie et en méthode. Chaque ligne porte sa preuve, un fichier du dépôt, et son statut. Statuts : **mesuré** (un calcul du dépôt le montre), **corroboré** (tenu face à une référence indépendante), **réfuté** (un critère écrit d'avance est manqué), **ouvert** (hypothèse encore à trancher).

## Astronomie

| N° | Découverte | Chiffres | Preuve | Statut |
| --- | --- | --- | --- | --- |
| A1 | L'effet Yarkovsky d'Apophis se re-détecte depuis l'astrométrie optique brute seule, sans radar, sans débiaisage, sans aucune orbite publiée en entrée. Il faut les trois apparitions : avec deux, A2 n'est pas identifiable (M11) | A2 = −2,75·10⁻¹⁴ ± 0,073·10⁻¹⁴ UA/j², soit un signal à 38 σ ; JPL : −2,902·10⁻¹⁴ ± 0,019·10⁻¹⁴ ; écart de 5 %, 2,0 σ combinés ; même loi A2/r² des deux côtés | `registry/apophis_2029_scelle.json`, `data/raw/jpl_sbdb_apophis_2026-12-09.json` | corroboré |
| A2 | Sur les 16 km d'écart au JPL en 2029, Yarkovsky en explique 5,7 | A2 du JPL imposé : 38 021,8 km, au lieu de 38 027,5 | `results/yarkovsky_comparaison.json` | mesuré |
| A3 | La pondération par station n'explique pas les 10,3 km restants | σ par station et séries dé-pondérées : distance inchangée (38 027,5 km), A2 = −2,674·10⁻¹⁴ | `results/yarkovsky_pondere.json` | réfuté |
| A4 | Aligner les catalogues entre eux (recentrage circulaire sur nos résidus, station 217 écartée) ne referme pas l'écart, il l'éloigne | 38 032,8 km (+5,3 km), A2 inchangé (−2,753·10⁻¹⁴), rms 0,363″ → 0,340″ | `results/yarkovsky_debiaise.json` | réfuté pour l'alignement interne ; restent le débiaisage absolu (Eggl et al. 2020) et le radar |
| A7 | Notre incertitude scellée pour 2029 est optimiste : un choix raisonnable de traitement des catalogues déplace la distance de 5,3 km, plus que σ = 3,9 km | Incertitude réaliste ≈ √(3,9² + 5,3²) ≈ 6,6 km ; écart au JPL : 2,4 σ au lieu de 4 σ | `results/yarkovsky_debiaise.json`, `registry/apophis_2029_scelle.json` | mesuré ; le sceau reste tel quel, jugé en 2029 |
| A5 | Une station biaisée traverse le rejet robuste | Station 217 : +1,39″ en AD sur 122 mesures de 2021, soit 177 erreurs types | `docs/eda.md` §3 | mesuré |
| A6 | En 2029, Apophis passe à 3,5 rayons de capture de la Terre | b = 48 424 km, rayon de capture focalisé 13 773 km, v∞ = 5,841 km/s (identique au JPL) | `results/planb-sortie.txt` | corroboré |

## Méthode

| N° | Découverte | Chiffres | Preuve | Statut |
| --- | --- | --- | --- | --- |
| M1 | Le bruit d'une mesure ne doit pas être estimé sur la grille d'exploration, mais sur l'optimum raffiné. L'erreur faisait échouer la porte O3 | À 24 h, χ²min de 20 à 5·10¹¹ sur la grille grossière, attendu ≈ ddl × 0,25 ; σ estimé jusqu'à 146 391″ pour un vrai bruit de 0,5″ | `results/synth_grille_resultats.json`, `registry/verdict_O3_2026-12-09.json` | mesuré |
| M2 | Ce qui fait échouer une grille fixe n'est pas le conditionnement de Fisher, c'est la largeur absolue de la postérieure dans la fibre (ρ, ρ̇) | Conditionnement plus mauvais à 3 h (6,8·10⁶) qu'à 24 h (6,4·10³), mais échec à 24 h seulement : la vallée y devient plus fine qu'une cellule | `results/geometrie-sortie.txt`, essais de l'itération 4 | mesuré |
| M3 | Règle de raffinement : zoomer jusqu'à au moins 30 nœuds effectifs (1/Σw²) | Porte O3 rejouée : 40,8 % à 50 %, 93,9 % à 95 % ; à 24 h, régions 9 à 35 fois plus fines | `registry/verdict_O3_iter4_2026-12-09.json` | corroboré sur vérité connue |
| M8 | À l'aveugle, la méthode est honnête à 3 h mais trop sûre d'elle à 24 h | 3 h : 90,9 % et 100 % à 95 % (J+1/2, J+30/60), 43,9 % à 50 % ; 24 h : 75 % et 71,4 % à 95 % | `registry/verdict_O1_2026-12-09.json` | 3 h corroboré prospectivement ; 24 h réfuté |
| M9 | Une région calibrée sur un bruit blanc cesse de l'être dès qu'elle devient plus fine que les erreurs systématiques réelles. C'est le même plancher que pour Apophis en 2029 (A7) | Rayon à 95 % à J+1 de 0,29′ à 24 h ; biais de station jusqu'à 1,39″, décalage de catalogue de 0,16″ (EDA) | `registry/verdict_O1_2026-12-09.json`, `docs/eda.md` | hypothèse, à tester (σ par station dans la grille) |
| M10 | À 3 h, le grand cercle bat notre centre comme point estimé, alors qu'à 24 h notre centre gagne à chaque fois | 3 h : centre meilleur dans 24 % des cas (156,9′ contre 34,9′) ; 24 h : 100 % (0,64′ contre 18,6′) | `results/aveugle_O1_resultats.json` | mesuré |
| A8 | Yarkovsky améliore la prédiction de données cachées à l'ajustement, quand les trois apparitions restent dans l'ajustement | Avril-mai 2021 caché (354 mesures) : 0,306″ avec A2 contre 0,437″ sans (−30 %) ; A2 = −2,717·10⁻¹⁴ | `registry/verdict_yarkovsky_fin_arc_2026-12-09.json` | corroboré (préenregistré, pas strictement aveugle : voir la réserve du verdict) |
| M12 | À l'aveugle, les échecs à 24 h viennent d'une erreur d'environ 3 σ sur la vitesse radiale ρ̇, la direction la plus faible de Fisher. La distance ρ, elle, est juste | 2025 UV : ρ à −1,0 σ, ρ̇ à −2,8 σ ; 2025 VH1 : −0,4 σ et +3,1 σ (arc de vérité mal ajusté, rms 3″) ; 2025 UQ4, couvert : 0,0 σ et +0,2 σ. Sur les objets d'O1, l'itération 5 (b = 0,206″) ne change rien à 24 h | `pipeline/exploratoire/diag_rho_point_24h.py`, `results/aveugle_O1_retro_iter5.json` | ouvert, exploratoire (hors registre) |
| M11 | Une validation croisée qui retire une époque entière peut rendre un paramètre non identifiable : elle teste alors l'identifiabilité, pas la réalité de l'effet | Apparition cachée : A2 ajusté sur deux apparitions = +4,7, −16,7 et −10,3 (·10⁻¹⁴) au lieu de −2,75 ; le modèle à 7 paramètres prédit 2 à 5 fois plus mal | `registry/verdict_validation_croisee_2026-12-09.json` | réfuté (préenregistré) ; leçon de méthode |
| M4 | Le rms d'un ajustement ne départage pas deux modèles à 2 σ l'un de l'autre | rms de 0,3633″ avec A2 = −2,75 et avec A2 = −2,90 (·10⁻¹⁴) | `results/yarkovsky_comparaison.json` | mesuré |
| M5 | Un banc « corps neuf » bâti sur les premières nuits contient des nuits de pré-découverte | Pour 8 objets sur 20, la première mesure précède la découverte de 5 à 84 jours. La fenêtre 3 h n'a qu'une seule station dans 14 cas sur 20 | `docs/eda.md` §4 | mesuré |
| M6 | Un préenregistrement scellé empêche de déplacer le critère après coup, et cela fonctionne sur notre propre méthode | Porte O3 réfutée le jour même : 65,3 % à 50 %, hors de [40 ; 60] | `registry/verdict_O3_2026-12-09.json` | corroboré |
| M7 | L'équation de Gauss n'a pas de formule par radicaux. La prédiction doit donc raisonner en régions et choisir la racine avec plus de données | Groupe S₈ sur 12 cas sur 12 ; 3 racines positives pour Apophis en 2004 | `docs/preuves/E6.md`, `results/dominance_E6.json` | **prouvé** (relu par un agent indépendant, O7) ; famille physique : prouvé, dominance vérifiée numériquement |

## Ce qui trancherait les questions ouvertes

| Question | Expérience | Critère | Coût estimé |
| --- | --- | --- | --- |
| A4 : le débiaisage absolu explique-t-il l'écart de 2029 ? | Débiaiser les catalogues vers Gaia (tables d'Eggl et al. 2020, à télécharger), puis réajuster | Distance 2029 rapprochée d'au moins 5 km du JPL | 2 h-agent |
| A4 : le radar explique-t-il l'écart ? | Modéliser les délais radar des lignes ADES (temps aller-retour, correction relativiste) | Même critère | 4 h-agent ou plus |
| M9 : le plancher systématique explique-t-il l'échec à 24 h ? | Itération 5 : σ par station et terme systématique dans la grille, banc synthétique AVEC biais de station, puis nouveau tirage à l'aveugle | Mêmes critères qu'O1, sur un tirage neuf | 3 h-agent ; sur décision de l'équipe |
| M5 : la pré-découverte biaise-t-elle le banc ? | Strate « nuit de découverte » contre « pré-découverte » dans O1 | Écart de couverture à 95 % de plus de 10 points | inclus dans O1 |
