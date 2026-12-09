# Trajectoires : prédire un corps céleste vu une seule nuit

Ce dépôt contient une chaîne de détermination d'orbite écrite de zéro, à partir de l'astrométrie brute du Minor Planet Center. Elle est étalonnée sur Apophis, puis appliquée à des géocroiseurs découverts en 2025. L'incertitude est calibrée et le protocole est préenregistré.

| Résultat | Valeur | Statut |
| --- | --- | --- |
| Apophis, observations 2021-2026 cachées | 1,08″ médiane | corroboré |
| Apophis, 13/04/2029 (Yarkovsky en 7e paramètre) | 38 027,5 km ± 3,9 km (JPL : 38 011,5) | scellé, tag `sceau-apophis-2029` |
| Corps neuf 24 h, région à 95 % / 50 % | 92 % / 49 % | échantillon de réglage seulement |
| Corps neuf 3 h, région à 95 % / 50 % | 91 % / 34 % | cœur trop étroit (réfuté à 50 %) |
| Porte synthétique O3, test à l'aveugle O1 | à venir | préenregistrés, tag `prereg-2026-12-09` |

## Reproduire

```sh
python3 -m venv --system-site-packages .venv
.venv/bin/pip install -r requirements.txt
curl -o donnees/de440s.bsp https://ssd.jpl.nasa.gov/ftp/eph/planets/bsp/de440s.bsp
.venv/bin/python valide.py        # Apophis A à E -> valide-sortie.txt
.venv/bin/python yarko.py         # sceau 2029 -> registre/apophis_2029_scelle.json
.venv/bin/python synth_grille.py  # porte synthétique O3
```

Les observations sont en cache dans `donnees/` : tout se rejoue hors ligne, sauf le téléchargement des éphémérides.

## Fichiers

| Fichier | Rôle |
| --- | --- |
| `orbite.py` | moteur : temps, stations, forces de 12 corps + relativité, intégration, méthode de Gauss |
| `ajuste.py` | ajustement robuste par arcs croissants (`etat_*.json`) |
| `valide.py` | validation d'Apophis A à E |
| `corps_neuf.py` | corps neuf : ranging, MCMC, grille en (log ρ, ρ̇), rang de la vérité, grand cercle |
| `corps_neuf_it2.py` | copie gelée de l'itération 2, pour rejouer ses résultats |
| `banc.py`, `banc3.py`, `calib.py`, `calib3.py`, `test_rang.py` | bancs réels, calibration, thermomètre du rang |
| `synth.py`, `synth_grille.py` | bancs synthétiques (MCMC, grille) ; `synth_resultats_bug.json` garde la trace du bug corrigé |
| `galois.py`, `geometrie.py`, `planb.py` | groupe de Galois S₈, Sylvester, Liouville, Williamson, Gromov, plan b |
| `yarko.py` | ajustement à 7 paramètres et sceau 2029 |
| `visuels.py` | données de la page visuelle |
| `registre/` | préenregistrement et sceaux (empreintes SHA-256) |
| `debat/` | débats contradictoires D1 à D4, ouvertures, réfutations, verdicts |

Attention : `geometrie.py` importe `corps_neuf`, qui active l'adoucissement `EPS`. Son plan b est donc faux, et c'est `planb.py` (`EPS = 0`) qui fait foi.

## Règles du dépôt

- **Un registre ne se réécrit jamais.** Un fichier de `registre/` est ajouté par un commit qui lui est propre, puis marqué par un tag annoté. Il n'est plus modifié ensuite : un changement de critère s'écrit dans un nouveau fichier daté.
- **Un résultat se verse avec le code qui l'a produit**, dans le même commit, une fois le calcul terminé.
- **Les sorties lourdes restent hors du dépôt** : `.venv/`, éphémérides, nuages `.npy`.
- **Messages de commit au format conventionnel** (`feat`, `fix`, `test`, `data`, `docs`, `chore`), avec la portée entre parenthèses.
- **Une branche par objectif** (`o1-aveugle`, `o5-search-console`), fusionnée dans `main` après sa porte.
- **Aucune réécriture d'historique** sur une branche poussée, et jamais de commit antidaté.

## Documents

- [Spécification](https://claude.ai/artifact/LJPpvt8fmUp6AvjsMwNtbT)
- [Dossier Astéroïdes](https://claude.ai/artifact/R9296CLMwhfUMZGqZAakAK)
- [Essences](https://claude.ai/artifact/Gz55JhDCiZoBZGQbhyKUvJ)
- [Deck d'oral](https://claude.ai/artifact/JfecqqXq8wJazP4pwNMCjJ)

Le budget est de 8 heures-agent jusqu'au 16/12/2026. Il n'y aura pas d'itération 4 sans nouveau go (débat D4).
