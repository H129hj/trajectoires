# Pipeline : carte des étapes

Les scripts gardent leur numéro d'origine. Le registre (`registry/`) scelle leurs chemins et leurs empreintes, et
`tests/test_gel.py` vérifie qu'aucun script scellé n'a changé sans nouveau sceau. Les renommer casserait cette
preuve : on les range donc ici par étape, sans les déplacer.

Chaque ligne donne le rôle du script, ce qu'il produit, la cible `make` qui le rejoue et le sceau qui le fige.
« Actif » : fait partie de la réponse actuelle. « Historique » : itération dépassée, gardée pour la traçabilité.

## 1. Données et exploration

| Script | Rôle | Sortie | make | Statut |
|---|---|---|---|---|
| `00_eda.py` | analyse exploratoire des mesures brutes | `results/eda/` | `eda` | actif |
| `00_thermometre_rang.py` | contrôle de l'outil de mesure : rang uniforme quand la vérité suit la loi du nuage | console | — | actif |

## 2. Modèle physique et ajustement (cas Apophis)

| Script | Rôle | Sortie | make | Statut |
|---|---|---|---|---|
| `01_ajuster_apophis.py` | Gauss puis moindres carrés, de zéro | `results/ajuste-*.log` | `apophis` | actif |
| `02_valider_apophis.py` | prédire des mesures jamais vues | `results/valide.log` | `apophis` | actif |
| `12_yarkovsky_sceau.py` | 7ᵉ paramètre (Yarkovsky), sceau 2029 | `results/yarko.log` | `sceau` | actif |
| `15`, `16`, `17_yarkovsky_*.py` | d'où vient l'écart au JPL en 2029 | logs | `yarkovsky` | actif |
| `21_validation_croisee_apparitions.py` | validation croisée par apparition | json | `yarkovsky` | actif, scellé |
| `23_yarkovsky_fin_arc.py` | Yarkovsky là où il est identifiable | json | `yarkovsky` | actif, scellé |
| `25_horizon_apophis.py` | jusqu'à quand prédire Apophis | `results/horizon_apophis.json` | `horizon` | actif |
| `30_convergence_integrateur.py` | l'intégrateur est-il assez précis | `results/convergence_integrateur.json` | `integrateur` | actif |

## 3. Une seule nuit : nuage d'orbites et calibration

| Script | Rôle | Sortie | make | Statut |
|---|---|---|---|---|
| `03_banc_reel_it2.py`, `07_calibrer_it2.py` | banc réel, itération 2 | json | `bancs` | historique |
| `04_banc_reel_it3.py`, `08_calibrer.py` | banc réel et calibration, itération 3 | json | `bancs`, `calibration` | historique |
| `05`, `06_banc_synthetique_*.py` | validation par simulation (MCMC, grille) | json | `synthetique` | historique |
| `14_banc_synthetique_grille4.py` | porte O3, grille adaptative | json | `porte4` | actif, scellé |
| `19_banc_synthetique_biais.py` | simulation avec erreurs systématiques | json | `biais` | actif, scellé |
| `18_aveugle_O1.py` | test à l'aveugle O1 | json | `aveugle` | actif, scellé |
| `20_aveugle_O1bis.py` | test à l'aveugle O1-bis | json | `aveugle-bis` | actif, scellé |
| `24_verdicts.py` | règle de lecture gelée des tests à l'aveugle | console | `verdicts` | actif, scellé |

## 4. Partie agnostique : la loi de précision, sur tout géocroiseur

| Script | Rôle | Sortie | make | Statut |
|---|---|---|---|---|
| `26_loi_precision.py` | mesure de l'erreur réelle selon la durée observée et l'horizon | `results/loi_precision_*.json` | `loi` | actif, scellé |
| `27_figure_loi.py` | figure de la loi (v2 plein, v1 tirets) | `results/figures/loi_precision.png` | `loi` | actif |
| `31_verdict_loi.py` | verdict des lois v1 et v2 sur 20 objets jamais vus | console | `loi` | actif |
| `28_honnetete_incertitude.py` | T2 : l'ellipse annoncée couvre-t-elle le futur | `results/honnetete_incertitude.json` | `honnetete` | actif, scellé, verdict rendu |
| `29_verite_independante.py` | T3 : la vérité est-elle indépendante | `results/verite_independante.json` | `verite` | actif, verdict rendu |
| `32_replication_loi.py` | réplication de la loi v2 sur 100 objets neufs | `results/loi_precision_replication.json` | `replication` | actif, scellé |
| `33_croissance_chaos.py` | croissance de l'erreur : puissance ou exponentielle | `results/croissance_chaos.json` | `chaos` | exploratoire |
| `40_tournoi_orbites.py` | tournoi : 8 candidats sur une nuit, 5 estimateurs d'incertitude sur plusieurs nuits, mêmes cas, ablation (`docs/tournoi.md`) | `results/tournoi_orbites*.json`, `results/tournoi_orbites_resume.md` | — | actif |
| `44_cross_contre_temps.py` | les modèles du tournoi des lois sous 5 schémas : croisée naïve, par objet, dans le temps, à rebours, extrapolation en durée (`docs/cross-contre-temps.md`) | `results/cross_contre_temps.json` | `validation` | exploratoire |
| `47_dossier_jury.py` | rend lisibles les 134 fiches de preuve, le glossaire par thèmes et les écarts (`docs/dossier-jury/`) | `docs/dossier-jury/*.md` | `jury` | actif |

## 4 bis. Chaîne image : nos propres positions sur des pixels ZTF

| Script | Rôle | Sortie | make | Statut |
|---|---|---|---|---|
| `35_essai_images.py` | mise au point sur un champ de développement (détection, calibration Gaia, vérité Horizons) | `results/images_essai1.json` | `images` | exploratoire, scellé par le test |
| `36_test_images.py` | test sur 8 quadrants-nuits jamais vus | `results/test_images.json` | `images` | actif, scellé |
| `37_verdict_images.py` | règle de lecture du test, poussée avant les résultats | console | `images` | actif |
| `45_calibration_dans_le_temps.py` | calibration apprise dans la pose contre transférée d'une autre nuit (distorsion gardée, affine réajustée) | `results/calibration_dans_le_temps.json` | `validation` | exploratoire |

## 5. Mathématiques

| Script | Rôle | make |
|---|---|---|
| `09_galois.py` | groupe de Galois de l'équation de Lagrange | `maths` |
| `10_geometrie.py`, `11_plan_b.py` | géométrie vérifiée sur nos données, plan b d'Apophis 2029 | `maths` |
| `22_dominance_E6.py` | dominance de l'application physique (E6) | `maths` |

## 6. Visuels

| Script | Rôle | Sortie | make |
|---|---|---|---|
| `13_visuels.py` | données de la page « Carte des trajectoires » | json | `visuels` |
| `34_labo_donnees.py` | données du laboratoire : chaque étape rejouée sur cinq objets réels | `results/labo.json` | `labo` |

## Dossiers annexes

- `audit/` : recalculs de l'audit adversarial (`make audit`), scellés par `registry/additif_audit_2026-12-09.json`.
- `exploratoire/` : diagnostics ponctuels, jamais utilisés par un verdict.

## Règles

1. Un script cité par un préenregistrement ne change plus. Pour le corriger, on écrit un correctif ou un additif
   daté dans `registry/`, qui porte la nouvelle empreinte, et on le pousse avant de relancer.
2. Un résultat qui sert un verdict garde son empreinte dans le verdict (`sha256_resultats`).
3. Les trois modules du cœur (`corps_neuf.py`, `orbite.py`, `yarkovsky.py`) n'ont qu'une version scellée.
   Une amélioration va dans un module neuf, par exemple `src/trajectoires/initial.py`.
4. Un paramètre d'expérience (liste d'objets, champ, seuil, graine, durée, classe d'horizon, rayon) vit dans
   `configs/<expérience>.json`, lu par `config.charge(...)` : jamais en dur dans un script neuf (voir `configs/README.md`).
