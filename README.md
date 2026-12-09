# Trajectoires : prédire un corps céleste vu une seule nuit

Ce dépôt contient une chaîne de détermination d'orbite écrite de zéro, à partir de l'astrométrie brute du Minor Planet Center.
- Elle est étalonnée sur Apophis, puis appliquée à des géocroiseurs découverts en 2025.
- L'incertitude est calibrée et le protocole est préenregistré.
- Projet d'équipe : Hugo (architecte, GitHub), Nohan (chef de projet, analyste), Mahmoud (programmeur), Dimitri (data scientist). Tâches faites et à faire par rôle : [docs/gestion-projet.md](docs/gestion-projet.md).

Statuts relus par un audit adversarial le 09/12/2026 ([docs/audit/2026-12-09.md](docs/audit/2026-12-09.md)). Aucun résultat n'est « validé » : il faudrait deux corroborations, une réplication et un tiers.

| Résultat | Valeur | Statut |
| --- | --- | --- |
| Apophis, janv.-mai 2021 caché (ajustement 2004-2020) | 1,08″ médiane | mesuré (aucun critère écrit d'avance) |
| Apophis, ajustement 2004-2007 seul, prédiction 2008-2021 | 4,2″ médiane | mesuré |
| Yarkovsky d'Apophis (A2, optique seule) | −2,75·10⁻¹⁴ UA/j², σ robuste 0,26·10⁻¹⁴ (JPL : −2,90·10⁻¹⁴) | mesuré, ≈ 10 σ avec erreurs groupées par station-nuit (38 σ en σ formel, qui ne tient pas) ; à 0,6 σ du JPL |
| Apophis, 13/04/2029 (Yarkovsky en 7e paramètre) | 38 027,5 km ; σ formel scellé 3,9 km, σ robuste ≈ 20 km (JPL : 38 011,5) | scellé, tag `sceau-apophis-2029` ; écart au JPL non significatif |
| Porte synthétique O3, itération 3 (32 cas) | région à 50 % : 65,3 % ; à 95 % : 88,8 % | réfuté, tag `verdict-O3` |
| Porte synthétique O3, itération 4 | région à 50 % : 40,8 % ; à 95 % : 93,9 % | passée de justesse (une cible), banc non représentatif, tag `verdict-O3-iter4` |
| O1 à l'aveugle, strate 3 h (15 objets) | à 95 % : 90,9 % (J+1/2), 100 % (J+30/60, régions presque tout le ciel) ; à 50 % : 36,4 % (J+1/2), 7,7 % (J+30/60) | **non corroboré** : cœur trop étroit à long terme, 95 % non informatif |
| O1 à l'aveugle, strate 24 h (9 objets) | à 95 % : 75 % (J+1/2), 71,4 % (J+30/60) | **réfuté** selon la règle, sur 2 objets en échec |
| O1-bis à l'aveugle, itération 5 (20 nouveaux objets) | 24 h : à 95 % 92,3 % et 91,7 %, à 50 % 69,2 % (J+1/2) ; 3 h : à 50 % 68,8 % puis 15,4 % | **réfuté** aux deux strates ; à 24 h, l'échec passe de trop sûr à trop prudent, tag `verdict-O1bis` |
| Itération 5, banc biaisé (T5a, T5b) | 24 h à 95 % : 82,4 % avec l'itération 4 | mécanisme tenu, porte passée ; auto-cohérence, ne teste pas le réel |
| Angle mort du thermomètre | rang isotrope, nuage 100:1, vérité 10 fois plus dispersée dans le petit axe : 93 % affiché à 95 % | mesuré : toutes nos couvertures peuvent être optimistes |

## Démarrer

```sh
make install      # venv, dépendances épinglées, paquet en mode éditable
make data         # éphémérides JPL DE440s (31 Mo)
make test         # 25 tests, dont 2 régressions lentes
make help         # toutes les étapes du pipeline
```

## Arborescence

```
data/raw/          mesures brutes (MPC, JPL), jamais retouchées      -> data/README.md (fiche des données)
data/external/     éphémérides DE440s (hors dépôt, make data)
data/interim/      nuages de points .npy (hors dépôt, régénérables)
data/processed/    états ajustés d'Apophis
src/trajectoires/  paquet : orbite (moteur), ajuste, corps_neuf, corps_neuf5, yarkovsky, chemins
pipeline/          étapes numérotées 00 à 23 ; audit/ = scripts de l'audit adversarial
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
| Yarkovsky : catalogues recentrés | `17_yarkovsky_debiaise.py` | `results/yarkovsky_debiaise.json` |
| O1 à l'aveugle (itération 4) | `18_aveugle_O1.py` | `results/aveugle_O1_resultats.json` |
| Banc synthétique biaisé (T5a, T5b) | `19_banc_synthetique_biais.py grille4` ou `grille5` | `results/synth_biais_*_resultats.json` |
| O1-bis à l'aveugle (itération 5) | `20_aveugle_O1bis.py [retro]` | `results/aveugle_O1bis_resultats.json` |
| Yarkovsky : validation croisée par apparition | `21_validation_croisee_apparitions.py` | `results/validation_croisee_apparitions.json` |
| Dominance de la famille de Gauss (E6) | `22_dominance_E6.py` | `results/dominance_E6.json` |
| Yarkovsky : fin d'arc cachée | `23_yarkovsky_fin_arc.py` | `results/yarkovsky_fin_arc.json` |
| Verdict d'un test à l'aveugle (règle gelée) | `24_verdicts.py <résultats>` | console, puis `registry/verdict_*` |
| Audit adversarial | `audit/*.py` | `results/audit_*.log` |

Attention : `corps_neuf` active à l'import un adoucissement gravitationnel (`EPS`), utile seulement pour les nuages. Toute prédiction publiée passe par un script qui ne l'importe pas, ou qui vérifie `EPS == 0`. Voir le journal des décisions, D-05.

## Documents

- [Spécification](https://claude.ai/artifact/LJPpvt8fmUp6AvjsMwNtbT)
- [Deck d'oral](https://claude.ai/artifact/JfecqqXq8wJazP4pwNMCjJ)
- [Dossier](https://claude.ai/artifact/R9296CLMwhfUMZGqZAakAK)
- [docs/](docs/README.md)
- [CONTRIBUTING.md](CONTRIBUTING.md) : workflow git d'équipe
