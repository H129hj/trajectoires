# Trajectoires : prédire la trajectoire d'un astéroïde

> **Problématique.** Dans quelle mesure peut-on prédire avec précision la trajectoire future d'un astéroïde à partir de données brutes d'observation astronomique ?
>
> **Réponse courte.** Très précisément pour un astéroïde bien observé (1″ à quelques mois, une vingtaine de kilomètres huit ans à l'avance pour Apophis). Pour un astéroïde vu une seule nuit, tout dépend de la durée de cette nuit : 24 h suffisent pour le retrouver un mois plus tard, 3 h non. Détail et chiffres : [docs/rapport.md](docs/rapport.md).

Ce dépôt contient une chaîne de détermination d'orbite écrite de zéro, à partir de l'astrométrie brute du Minor Planet Center.
- Elle est étalonnée sur Apophis, puis appliquée à des géocroiseurs découverts en 2025.
- L'incertitude est calibrée et le protocole est préenregistré.
- Projet d'équipe : Hugo (architecte, GitHub), Nohan (chef de projet, analyste), Mahmoud (programmeur), Dimitri (data scientist). Tâches faites et à faire par rôle : [docs/gestion-projet.md](docs/gestion-projet.md).

## Résultats

Nos propres tests, chacun comparé à une référence. Le pourquoi de chaque chiffre, et ce qu'on en doute, est dans le [rapport](docs/rapport.md).

| Test | Notre résultat | Comparé à | Lecture |
| --- | --- | --- | --- |
| Apophis : janv.-mai 2021 caché | 1,08″ d'erreur médiane | ajustement : 0,36″ ; Soleil seul : 660″ | chaque ingrédient physique a un gain mesuré |
| Apophis : effet Yarkovsky (optique seule) | A2 = −2,75·10⁻¹⁴ UA/j², ≈ 10 σ | JPL (avec radar) : −2,90·10⁻¹⁴ | compatible (0,6 σ) |
| Apophis : 13/04/2029 | 38 027,5 km, σ ≈ 20 km | JPL : 38 011,5 km | écart non significatif ; scellé, jugé en 2029 |
| Corps neuf sur vérité connue (itération 4) | région à 95 % : 93,9 % | critère : 88 à 99 % | passé, sur un banc trop simple |
| À l'aveugle, 24 h, région à 95 % | O1 : 75 % ; O1-bis : 92 % | critère : ≥ 85 % | l'écart vient du tirage, pas de la méthode |
| À l'aveugle, 3 h, cœur à 50 % à un mois | 7,7 % puis 15,4 % | critère : 35 à 65 % | réfuté sur deux tirages : une nuit de 3 h ne suffit pas |
| Notre centre contre le grand cercle | 24 h : meilleur dans 98 à 100 % des cas ; 3 h : dans 22 à 24 % | méthode naïve | à 3 h, publier une région, pas un point |

Relecture extérieure : [audit adversarial du 09/12/2026](docs/audit/2026-12-09.md).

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
pipeline/          étapes numérotées 00 à 24 ; audit/ = scripts de l'audit adversarial
results/           sorties de chaque étape (logs, JSON, textes)
registry/          préenregistrement et sceaux SHA-256 (jamais réécrits)
tests/             unitaires, empreintes du registre, régressions
docs/              rapport, pipeline, architecture, décisions, découvertes, audit, gestion de projet
```

## Pipeline et architecture

- [docs/pipeline.md](docs/pipeline.md) : toutes les étapes, leurs entrées, sorties, cibles `make` et propriétaires.
- [docs/architecture.md](docs/architecture.md) : schémas C4 (contexte, conteneurs, composants), arborescence et protocole de scellement.

## Documents

- [Spécification](https://claude.ai/artifact/LJPpvt8fmUp6AvjsMwNtbT)
- [Deck d'oral](https://claude.ai/artifact/JfecqqXq8wJazP4pwNMCjJ)
- [Dossier](https://claude.ai/artifact/R9296CLMwhfUMZGqZAakAK)
- [docs/](docs/README.md)
- [CONTRIBUTING.md](CONTRIBUTING.md) : workflow git d'équipe
