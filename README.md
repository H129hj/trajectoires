# Trajectoires : prédire un corps céleste vu une seule nuit

Ce dépôt contient une chaîne de détermination d'orbite écrite de zéro, à partir de l'astrométrie brute du Minor Planet Center.
- Elle est étalonnée sur Apophis, puis appliquée à des géocroiseurs découverts en 2025.
- L'incertitude est calibrée et le protocole est préenregistré.
- Projet d'équipe à quatre rôles : chef de projet, architecte, programmeur / data scientist, analyste. Voir [docs/gestion-projet.md](docs/gestion-projet.md).

| Résultat | Valeur | Statut |
| --- | --- | --- |
| Apophis, 3 511 observations de janv.-mai 2021 cachées (ajustement 2004-2020) | 1,08″ médiane | corroboré |
| Apophis, ajustement 2004-2007 seul, prédiction 2008-2021 | 4,2″ médiane | corroboré |
| Yarkovsky d'Apophis (A2, optique seule) | −2,75·10⁻¹⁴ ± 0,07·10⁻¹⁴ UA/j² (JPL : −2,90·10⁻¹⁴) | re-détecté à 38 σ, à 2 σ du JPL |
| Apophis, 13/04/2029 (Yarkovsky en 7e paramètre) | 38 027,5 km ± 3,9 km (JPL : 38 011,5) | scellé, tag `sceau-apophis-2029` |
| Corps neuf 24 h, région à 95 % / 50 % | 92 % / 49 % | échantillon de réglage seulement |
| Corps neuf 3 h, région à 95 % / 50 % | 91 % / 34 % | cœur trop étroit (réfuté à 50 %) |
| Porte synthétique O3, itération 3 (32 cas) | région à 50 % : 65,3 % ; à 95 % : 88,8 % | réfuté, tag `verdict-O3` |
| Porte synthétique O3, itération 4 | région à 50 % : 40,8 % ; à 95 % : 93,9 % | passée, tag `verdict-O3-iter4` |
| O1 à l'aveugle, strate 3 h (15 objets) | à 95 % : 90,9 % (J+1/2), 100 % (J+30/60) ; à 50 % : 43,9 % | **corroboré prospectivement**, tag `verdict-O1` |
| O1 à l'aveugle, strate 24 h (9 objets) | à 95 % : 75 % (J+1/2), 71,4 % (J+30/60) ; à 50 % : 56 % | **réfuté** (régions trop sûres d'elles) |

## Démarrer

```sh
make install      # venv, dépendances épinglées, paquet en mode éditable
make data         # éphémérides JPL DE440s (31 Mo)
make test         # 10 tests, environ 20 s
make help         # toutes les étapes du pipeline
```

## Arborescence

```
data/raw/          mesures brutes (MPC, JPL), jamais retouchées      -> data/README.md (fiche des données)
data/external/     éphémérides DE440s (hors dépôt, make data)
data/interim/      nuages de points .npy (hors dépôt, régénérables)
data/processed/    états ajustés d'Apophis
src/trajectoires/  paquet : orbite (moteur), ajuste, corps_neuf, chemins
pipeline/          étapes numérotées 00 à 13, lancées par le Makefile
results/           sorties de chaque étape (logs, JSON, textes)
registry/          préenregistrement et sceaux SHA-256 (jamais réécrits)
tests/             unitaires et régressions (sorties rejouées à l'octet près)
docs/              gestion de projet, décisions, cartographie IA/humain, EDA, débats
```

## Pipeline

| Étape | Script | Sortie |
| --- | --- | --- |
| EDA | `00_eda.py` | `results/eda/` |
| Thermomètre du rang | `00_thermometre_rang.py` | console |
| Ajustement d'Apophis | `01_ajuster_apophis.py <coupure JD>` | `data/processed/etat_*.json` |
| Validation d'Apophis A à E | `02_valider_apophis.py` | `results/valide-sortie.txt` |
| Bancs réels (itérations 2 et 3) | `03`, `04` | `results/banc*_resultats.json` |
| Bancs synthétiques (MCMC, grille) | `05`, `06` | `results/synth*_resultats.json` |
| Calibration | `07`, `08` | console |
| Galois, géométrie, plan b | `09`, `10`, `11` | `results/` |
| Sceau Yarkovsky 2029 | `12_yarkovsky_sceau.py` | `registry/` (une seule fois), sinon `results/apophis_2029_rejeu.json` |
| Données des visuels | `13_visuels.py` | `results/visuels_donnees.json` |
| Porte O3 de l'itération 4 (grille adaptative) | `14_banc_synthetique_grille4.py` | `results/synth_grille4_resultats.json` |
| Yarkovsky : A2 du JPL imposé | `15_yarkovsky_comparaison.py` | `results/yarkovsky_comparaison.json` |
| Yarkovsky : pondération par station | `16_yarkovsky_pondere.py` | `results/yarkovsky_pondere.json` |

Attention : `corps_neuf` active à l'import un adoucissement gravitationnel (`EPS`), utile seulement pour les nuages. Toute prédiction publiée passe par un script qui ne l'importe pas, ou qui vérifie `EPS == 0`. Voir le journal des décisions, D-05.

## Documents

- [Spécification](https://claude.ai/artifact/LJPpvt8fmUp6AvjsMwNtbT)
- [Deck d'oral](https://claude.ai/artifact/JfecqqXq8wJazP4pwNMCjJ)
- [Dossier](https://claude.ai/artifact/R9296CLMwhfUMZGqZAakAK)
- [docs/](docs/README.md)
- [CONTRIBUTING.md](CONTRIBUTING.md) : workflow git d'équipe
