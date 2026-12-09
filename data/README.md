# Données

| Dossier | Contenu | Versionné | Recréer |
| --- | --- | --- | --- |
| `raw/` | mesures brutes telles que téléchargées, jamais retouchées à la main | oui | se remplit tout seul : `corps_neuf.obs_objet` télécharge et met en cache un objet absent |
| `external/` | éphémérides planétaires JPL DE440s (31 Mo) | non | `make data` |
| `interim/` | nuages de points `.npy` des bancs (rang de la vérité, visuels) | non | relancer `pipeline/04` ou `pipeline/13` |
| `processed/` | états ajustés d'Apophis `etat_<coupure JD>.json` (t0, x, covariance, rms) | oui | `make apophis` |

## Fiche des données brutes

| Fichier | Source | Récupéré | Contenu | Usage |
| --- | --- | --- | --- | --- |
| `apophis_obs.json` | [MPC get-obs](https://data.minorplanetcenter.net/api/get-obs) | 09/12/2026 | astrométrie d'Apophis, OBS80 seul (10 891 lignes ; mesures au sol du 15/03/2004 au 20/05/2021, satellites jusqu'au 09/04/2022) | ajustement et validation |
| `apophis_ades_2026-12-09.json` | MPC get-obs, format ADES | 09/12/2026 | 9 527 lignes d'Apophis avec champs ADES (`rmsra`/`rmsdec` sur 2 013 lignes, surtout 2020-2021 ; magnitude, programme, notes, tracklets) | EDA ; pondération à venir |
| `obs_2025_*.json` | MPC get-obs | 09/12/2026 | 60 géocroiseurs découverts en 2025, OBS80 seul : 20 du banc de réglage, 20 d'O1, 20 d'O1-bis (4 805 lignes, 148 stations) | bancs réels, tests à l'aveugle |
| `neo_recents.json` | [JPL SBDB Query](https://ssd-api.jpl.nasa.gov/doc/sbdb_query.html) | 09/12/2026 | géocroiseurs récents : q, e, i, H, arc, nombre d'obs | tirage des bancs |
| `ObsCodes.html` | [MPC ObsCodes](https://minorplanetcenter.net/iau/lists/ObsCodes.html) | 09/12/2026 | longitude et constantes de parallaxe de chaque station | position des observateurs |
| `jpl_cad_2029.json` | [JPL CAD API](https://ssd-api.jpl.nasa.gov/doc/cad.html) | 09/12/2026 | approche d'Apophis du 13/04/2029 selon le JPL | comparaison seulement |
| `jpl_sbdb_apophis_2026-12-09.json` | [JPL SBDB API](https://ssd-api.jpl.nasa.gov/doc/sbdb.html) | 09/12/2026 | solution orbitale JPL d'Apophis (2024-06-25), dont A1 et A2 de Yarkovsky | comparaison seulement (étape 15) |
| `horizons_2026.txt` | [JPL Horizons](https://ssd.jpl.nasa.gov/horizons/) | 09/12/2026 | position d'Apophis le 01/01/2026 | comparaison seulement |

Règle d'aveugle : les 20 objets tirés pour O1 (`registry/prereg_2026-12-09.json`) et les 20 d'O1-bis (`registry/prereg_iter5_2026-12-09.json`) n'avaient aucune observation dans `raw/` avant le lancement de leur test. L'EDA les exclut aussi de `neo_recents.json`.

Limites connues : les lignes satellite, radar et roving (types s, S, r, R, v, V, x, X) sont écartées à la lecture ; la table des secondes intercalaires de `orbite.py` vaut à partir de 1999.

Limites connues (voir `docs/problematique.md`) : aucune incertitude par mesure pour les corps neufs ; univers de tirage limité à des objets suivis au moins 31 jours (biais de survie) ; requête SBDB d'origine non conservée.
