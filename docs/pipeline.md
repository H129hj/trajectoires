# Pipeline

Chaque étape lit `data/` et écrit `results/` (ou `data/processed/`, ou `registry/` une seule fois). Tout se rejoue par `make` ; `make help` liste les cibles.

```
data/raw (MPC, JPL)  ──►  00 EDA
        │
        ├──►  01 ajuster Apophis ──► data/processed/etat_*.json ──► 02 valider (A à E)
        │                                              └──► 12 sceau 2029 (Yarkovsky) ──► registry/
        │                                                         └──► 15, 16, 17, 21, 23 (variantes Yarkovsky)
        │
        ├──►  03, 04 bancs réels ──► 07, 08 calibration
        ├──►  05, 06, 14, 19 bancs synthétiques (portes O3, T5) ──► registry/verdict_*
        └──►  18, 20 tests à l'aveugle (O1, O1-bis) ──► 24 verdict (règle gelée) ──► registry/verdict_*

09, 10, 11, 22 : mathématiques (Galois, géométrie, plan b, dominance E6)
13 : données de la page visuelle          audit/ : recalculs de l'audit adversarial
```

| Étape | Script | Entrée | Sortie | Cible `make` | Propriétaire |
| --- | --- | --- | --- | --- | --- |
| EDA | `00_eda.py` | `data/raw/` | `results/eda/` (16 figures, `eda_resume.json`) | `eda` | Nohan |
| Thermomètre du rang | `00_thermometre_rang.py` | tirages simulés | console | — | Dimitri |
| Ajustement d'Apophis | `01_ajuster_apophis.py <coupure JD>` | `apophis_obs.json` | `data/processed/etat_*.json` | `apophis` | Mahmoud |
| Validation d'Apophis A à E | `02_valider_apophis.py` | états ajustés | `results/valide-sortie.txt` | `apophis` | Mahmoud |
| Bancs réels (itérations 2 et 3) | `03`, `04` | 20 géocroiseurs de 2025 | `results/banc*_resultats.json` | `bancs` (long) | Dimitri |
| Bancs synthétiques (MCMC, grille) | `05`, `06` | vérités tirées de l'a priori | `results/synth*_resultats.json` | `synthetique` | Dimitri |
| Calibration | `07`, `08` | résultats des bancs | console | `calibration` | Dimitri |
| Galois, géométrie, plan b | `09`, `10`, `11` | états d'Apophis, premières nuits | `results/` | `maths` | Dimitri |
| Sceau Yarkovsky 2029 | `12_yarkovsky_sceau.py` | toutes les observations optiques | `registry/` une fois, sinon `results/apophis_2029_rejeu.json` | `sceau` | Dimitri |
| Données des visuels | `13_visuels.py` | `results/`, `data/` | `results/visuels_donnees.json` | `visuels` | Nohan |
| Porte O3, itération 4 | `14_banc_synthetique_grille4.py` | banc synthétique | `results/synth_grille4_resultats.json` | `porte4` (long) | Dimitri |
| Yarkovsky : A2 du JPL imposé | `15_yarkovsky_comparaison.py` | observations, A2 du JPL | `results/yarkovsky_comparaison.json` | `yarkovsky` | Dimitri |
| Yarkovsky : pondération par station | `16_yarkovsky_pondere.py` | idem | `results/yarkovsky_pondere.json` | `yarkovsky` | Dimitri |
| Yarkovsky : catalogues recentrés | `17_yarkovsky_debiaise.py` | idem | `results/yarkovsky_debiaise.json` | `yarkovsky` | Dimitri |
| O1 à l'aveugle (itération 4) | `18_aveugle_O1.py` | tirage scellé d'O1 | `results/aveugle_O1_resultats.json` | `aveugle` (long) | Dimitri |
| Banc synthétique biaisé (T5a, T5b) | `19_banc_synthetique_biais.py grille4` ou `grille5` | banc avec biais de 0,206″ par bloc | `results/synth_biais_*_resultats.json` | `biais` (long) | Dimitri |
| O1-bis à l'aveugle (itération 5) | `20_aveugle_O1bis.py [retro]` | tirage scellé d'O1-bis | `results/aveugle_O1bis_resultats.json`, `aveugle_O1_retro_iter5.json` | `aveugle-bis` (long) | Dimitri |
| Yarkovsky : validation croisée | `21_validation_croisee_apparitions.py` | une apparition cachée à la fois | `results/validation_croisee_apparitions.json` | `yarkovsky` | Dimitri |
| Dominance de la famille de Gauss | `22_dominance_E6.py` | géométrie de Gauss | `results/dominance_E6.json` | `maths` | Dimitri |
| Yarkovsky : fin d'arc cachée | `23_yarkovsky_fin_arc.py` | avril-mai 2021 caché | `results/yarkovsky_fin_arc.json` | `yarkovsky` | Dimitri |
| Verdict d'un test à l'aveugle | `24_verdicts.py <résultats>` | sortie de 18 ou 20 | console, puis `registry/verdict_*` | `verdicts` | Mahmoud ; lu par Nohan |
| Audit adversarial | `audit/*.py` | résultats et observations | `results/audit_*.log` | `audit` | Nohan |

## Règles du pipeline

- **Données brutes intouchables.** `data/raw/` n'est jamais modifié. Un téléchargement manquant se refait, il ne se corrige pas à la main.
- **Registre écrit une fois.** Une étape qui scelle (`12`, verdicts) refuse de réécrire un sceau existant ; une correction passe par un additif daté. `tests/test_registre.py` vérifie chaque empreinte.
- **Code gelé.** Les tests à l'aveugle vérifient au démarrage l'empreinte des fichiers dont ils dépendent ; un fichier gelé modifié fait refuser le lancement.
- **Lecture fixée avant l'agrégat.** La règle de verdict (`24_verdicts.py`) est commitée avant que les résultats existent.
- **Adoucissement des nuages.** `corps_neuf` active à l'import un adoucissement gravitationnel (`EPS`), utile seulement pour les nuages. Toute prédiction publiée passe par un script qui ne l'importe pas, ou qui vérifie `EPS == 0` (D-05).
- **Déterminisme.** Graines fixées ; un lancement interrompu se rejoue en entier et doit reproduire ses lignes déjà écrites (vérifié pour O1-bis).
