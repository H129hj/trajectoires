# configs/ : les paramètres de chaque expérience

**Règle : un paramètre = une config. Jamais en dur dans un script neuf.**
Liste d'objets, champ ZTF, seuil, graine, durée, classe d'horizon, rayon de recherche, facteur d'inflation : tout
cela s'écrit ici, en JSON (aucune dépendance de plus), et un script le lit avec :

```python
from trajectoires import config
CFG = config.charge('horizon_apophis')     # dict ; erreur claire si une clé manque ou a le mauvais type
```

Chaque fichier porte un champ `"source"` : le préenregistrement de `registry/` ou le script d'origine dont viennent
les valeurs. Le schéma de chaque config (clés attendues et types) est dans `src/trajectoires/config.py`.

## Sceller une config

`config.empreinte(nom)` rend le sha256 du fichier ; `python -m trajectoires.config` (ou `make configs`) les imprime
toutes. Pour qu'un préenregistrement fige une configuration, on y écrit l'empreinte de `configs/<nom>.json` au même
titre que celles des scripts (`"configs/horizon_apophis.json": "<sha256>"`) et on pousse avant de lancer. Changer
une seule valeur change l'empreinte : le test d'une expérience scellée ne peut plus tourner sur une autre configuration
sans qu'un additif daté le dise. Le registre reste en ajout seul : on ne réécrit jamais un sceau.

## Scripts scellés : la config les documente, un test la garde

Les scripts cités par un préenregistrement ne changent pas d'un octet (`tests/test_gel.py`) : leurs paramètres
restent écrits dedans. Leur config ne les pilote pas, elle les rend lisibles et scellables.
`tests/test_configs.py` lit chaque valeur et la compare, sans exécuter le script, au préenregistrement et au code du
script (arbre syntaxique). Il échoue si l'un des deux dérive, et si une clé de ces configs n'est ni contrôlée ni
déclarée libre. Le script `29_verite_independante.py`, qui vérifie sa propre empreinte au démarrage, est traité
comme scellé.

## Les configs

| Fichier | Expérience | Script(s) | Statut du script |
|---|---|---|---|
| `loi_precision.json` | loi de précision : objets, durées L, classes d'horizon, critères | 26 (lue aussi par 27, 31) | scellé (26) |
| `honnetete.json` | honnêteté de l'incertitude : objets, durées, χ² à 95 % | 28 | scellé |
| `replication.json` | réplication de la loi v2 sur 100 objets neufs | 32 | scellé |
| `cibles_aveugle.json` | règle de choix des cibles (fenêtres, horizons) | 18, 20, 29 (lue par 34) | scellés |
| `images_dev.json` | chaîne image, champ de développement ZTF 520 c11 q4 | 35 (lue par 38, 39) | scellé |
| `images_test.json` | test image : règle de tirage, inflation 1,56, seuils H1 à H4 | 36, 37 | 36 scellé, 37 lit |
| `tournoi_images.json` | tournoi des algorithmes (détection, centroïde, calibration) | 39 | non scellé |
| `tournoi_lois.json` | tournoi des modèles de la loi de précision (validation croisée par objet) | 41 | non scellé |
| `labo.json` | données du laboratoire visuel | 34 | non scellé |
| `labo_images.json` | données du labo image | 38 | non scellé |
| `horizon_apophis.json` | horizon de prévisibilité d'Apophis | 25 | non scellé |
| `integrateur.json` | convergence de l'intégrateur | 30 | non scellé |
| `croissance_chaos.json` | puissance ou exponentielle | 33 | non scellé |
| `figure_loi.json` | présentation de la figure de la loi | 27 | non scellé |

Ce qui reste dans les scripts : les formules, les pas de différences finies et les régularisations numériques, les
constantes mathématiques, les titres de figure. Ce n'est pas un paramètre d'expérience.
