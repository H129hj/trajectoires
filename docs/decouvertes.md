# Découvertes

Ce qu'on a appris de neuf, en astronomie et en méthode. Chaque ligne porte sa preuve, un fichier du dépôt, et son statut. Statuts : **mesuré** (un calcul du dépôt le montre), **corroboré** (tenu face à une référence indépendante), **réfuté** (un critère écrit d'avance est manqué), **ouvert** (hypothèse encore à trancher).

## Astronomie

| N° | Découverte | Chiffres | Preuve | Statut |
| --- | --- | --- | --- | --- |
| A1 | L'effet Yarkovsky d'Apophis se re-détecte depuis l'astrométrie optique brute seule, sans radar, sans débiaisage, sans aucune orbite publiée en entrée | A2 = −2,75·10⁻¹⁴ ± 0,073·10⁻¹⁴ UA/j², soit un signal à 38 σ ; JPL : −2,902·10⁻¹⁴ ± 0,019·10⁻¹⁴ ; écart de 5 %, 2,0 σ combinés ; même loi A2/r² des deux côtés | `registry/apophis_2029_scelle.json`, `data/raw/jpl_sbdb_apophis_2026-12-09.json` | corroboré |
| A2 | Sur les 16 km d'écart au JPL en 2029, Yarkovsky en explique 5,7 | A2 du JPL imposé : 38 021,8 km, au lieu de 38 027,5 | `results/yarkovsky_comparaison.json` | mesuré |
| A3 | La pondération par station n'explique pas les 10,3 km restants | σ par station et séries dé-pondérées : distance inchangée (38 027,5 km), A2 = −2,674·10⁻¹⁴ | `results/yarkovsky_pondere.json` | réfuté |
| A4 | Deux causes restent candidates pour l'écart : le décalage de catalogue et le radar | Mesures Gaia décalées de 0,16″ en AD à époque égale (2021). Le JPL utilise le radar, pas nous | `docs/eda.md` §3, `data/raw/apophis_ades_2026-12-09.json` | ouvert |
| A5 | Une station biaisée traverse le rejet robuste | Station 217 : +1,39″ en AD sur 122 mesures de 2021, soit 177 erreurs types | `docs/eda.md` §3 | mesuré |
| A6 | En 2029, Apophis passe à 3,5 rayons de capture de la Terre | b = 48 424 km, rayon de capture focalisé 13 773 km, v∞ = 5,841 km/s (identique au JPL) | `results/planb-sortie.txt` | corroboré |

## Méthode

| N° | Découverte | Chiffres | Preuve | Statut |
| --- | --- | --- | --- | --- |
| M1 | Le bruit d'une mesure ne doit pas être estimé sur la grille d'exploration, mais sur l'optimum raffiné. L'erreur faisait échouer la porte O3 | À 24 h, χ²min de 20 à 5·10¹¹ sur la grille grossière, attendu ≈ ddl × 0,25 ; σ estimé jusqu'à 146 391″ pour un vrai bruit de 0,5″ | `results/synth_grille_resultats.json`, `registry/verdict_O3_2026-12-09.json` | mesuré |
| M2 | Ce qui fait échouer une grille fixe n'est pas le conditionnement de Fisher, c'est la largeur absolue de la postérieure dans la fibre (ρ, ρ̇) | Conditionnement plus mauvais à 3 h (6,8·10⁶) qu'à 24 h (6,4·10³), mais échec à 24 h seulement : la vallée y devient plus fine qu'une cellule | `results/geometrie-sortie.txt`, essais de l'itération 4 | mesuré |
| M3 | Règle de raffinement : zoomer jusqu'à au moins 30 nœuds effectifs (1/Σw²) | Sur les deux pires cas, χ²min retombe à 4,5 et 15,6 | `src/trajectoires/corps_neuf.py` (`grille_adaptative`) | ouvert (porte O3 rejouée) |
| M4 | Le rms d'un ajustement ne départage pas deux modèles à 2 σ l'un de l'autre | rms de 0,3633″ avec A2 = −2,75 et avec A2 = −2,90 (·10⁻¹⁴) | `results/yarkovsky_comparaison.json` | mesuré |
| M5 | Un banc « corps neuf » bâti sur les premières nuits contient des nuits de pré-découverte | Pour 8 objets sur 20, la première mesure précède la découverte de 5 à 84 jours. La fenêtre 3 h n'a qu'une seule station dans 14 cas sur 20 | `docs/eda.md` §4 | mesuré |
| M6 | Un préenregistrement scellé empêche de déplacer le critère après coup, et cela fonctionne sur notre propre méthode | Porte O3 réfutée le jour même : 65,3 % à 50 %, hors de [40 ; 60] | `registry/verdict_O3_2026-12-09.json` | corroboré |
| M7 | L'équation de Gauss n'a pas de formule par radicaux. La prédiction doit donc raisonner en régions et choisir la racine avec plus de données | Groupe S₈ sur 12 cas sur 12 ; 3 racines positives pour Apophis en 2004 | `results/galois_resultats.json` | mesuré (preuve générale : O7) |

## Ce qui trancherait les questions ouvertes

| Question | Expérience | Critère | Coût estimé |
| --- | --- | --- | --- |
| A4 : le catalogue explique-t-il l'écart de 2029 ? | Débiaiser les catalogues (tables d'Eggl et al. 2020, à télécharger), puis réajuster | Distance 2029 rapprochée d'au moins 5 km du JPL | 2 h-agent |
| A4 : le radar explique-t-il l'écart ? | Modéliser les délais radar des lignes ADES (temps aller-retour, correction relativiste) | Même critère | 4 h-agent ou plus |
| M3 : la grille adaptative est-elle honnête ? | Porte O3 rejouée (`pipeline/14`) | 50 % dans [40 ; 60] %, 95 % dans [88 ; 99] % | en cours |
| M5 : la pré-découverte biaise-t-elle le banc ? | Strate « nuit de découverte » contre « pré-découverte » dans O1 | Écart de couverture à 95 % de plus de 10 points | inclus dans O1 |
