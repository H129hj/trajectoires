# Trajectoires : prédire la trajectoire d'un astéroïde

> **Problématique.** Dans quelle mesure peut-on prédire avec précision la trajectoire future d'un astéroïde à partir de données brutes d'observation astronomique ?
>
> **Réponse courte.** Pour n'importe quel géocroiseur, l'erreur réelle de prédiction suit une loi mesurée sur 80 objets et vérifiée à l'aveugle sur 20 objets jamais vus : **erreur ≈ √(0,42″² + (2,1″ × horizon^1,60 / durée observée^1,58)²)**. La précision dépend du rapport horizon / durée observée, et ne descend jamais sous le bruit des mesures (0,42″). Détail et chiffres : [docs/rapport.md](docs/rapport.md).

Ce dépôt contient une chaîne de détermination d'orbite écrite de zéro, à partir de l'astrométrie brute du Minor Planet Center.
- Elle est étalonnée sur Apophis, puis appliquée à des géocroiseurs découverts en 2025.
- L'incertitude est calibrée et le protocole est préenregistré.
- Projet d'équipe : Hugo (architecte, GitHub), Nohan (chef de projet, analyste), Mahmoud (programmeur), Dimitri (data scientist). Tâches faites et à faire par rôle : [docs/gestion-projet.md](docs/gestion-projet.md).

## Résultats

Nos propres tests, chacun comparé à une référence. Le pourquoi de chaque chiffre, et ce qu'on en doute, est dans le [rapport](docs/rapport.md).

| Test | Notre résultat | Comparé à | Lecture |
| --- | --- | --- | --- |
| **Loi de précision, 20 géocroiseurs jamais vus** | médiane de chaque cellule à un facteur 2 dans 76 % des cellules (70 % avec les exclus) ; point par point : 34 % à un facteur 2, 80 % à un facteur 10 | critère : 70 % des cellules ; modèle sans la durée : 2,6 fois plus d'écart | **corroboré à la limite** : donne l'ordre de grandeur, pas l'erreur d'un objet précis |
| **Réplication de la loi, 99 géocroiseurs neufs** | 65 % des cellules à un facteur 2 ; 76 % des points à un facteur 10 ; biais +0,11 dex | critère : 70 % ; modèle nul : écart 2,7 fois plus grand | **réfuté selon la règle** : la loi bat largement le modèle nul mais sous-estime l'erreur d'environ 30 % ; tient pour les objets suivis < 31 j (77 %), pas pour les autres (58 %) |
| Ellipse d'erreur après plusieurs nuits (T2, 80 objets) | couvre 72 à 80 % au lieu de 95 % ; version « robuste » 46 à 66 % | critère : formelle < 85 % ; robuste dans [85 ; 99] % | ellipse classique trop optimiste (tenu) ; le remède robuste échoue sur les arcs courts (réfuté) |
| **Nos propres positions sur images ZTF jamais vues** (6 quadrants-nuits) | 0,087″ d'erreur médiane, meilleures que ZTF dans 82 % des 93 paires | catalogue ZTF : 0,176″ ; critère 0,08″ | **deux fois plus juste que ZTF** (tenu) ; justesse, rappel et incertitude réfutés de peu ou par une nuit nuageuse (voir M24) |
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
src/trajectoires/  paquet : orbite (moteur), ajuste, corps_neuf, corps_neuf5, yarkovsky, initial, chemins
pipeline/          étapes 00 à 34, rangées par étape dans pipeline/README.md ; audit/ = audit adversarial
results/           sorties de chaque étape (logs, JSON, textes)
registry/          préenregistrement et sceaux SHA-256 (jamais réécrits)
tests/             unitaires, empreintes du registre, gel du code scellé, régressions
docs/              rapport, pipeline, architecture, décisions, découvertes, audit, gestion de projet
```

## Pipeline et architecture

- [docs/pipeline.md](docs/pipeline.md) : toutes les étapes, leurs entrées, sorties, cibles `make` et propriétaires.
- [pipeline/README.md](pipeline/README.md) : la carte des scripts par étape (données, modèle, une nuit, partie agnostique, maths, visuels), avec leur sceau.
- [docs/chaine-images.md](docs/chaine-images.md) : la suite, nos propres positions mesurées sur des images ZTF récentes, étape par étape et posées en problèmes de données.
- [docs/architecture.md](docs/architecture.md) : schémas C4 (contexte, conteneurs, composants), arborescence et protocole de scellement.

## Documents

- [Spécification](https://claude.ai/artifact/LJPpvt8fmUp6AvjsMwNtbT)
- [Deck d'oral](https://claude.ai/artifact/JfecqqXq8wJazP4pwNMCjJ)
- [Dossier](https://claude.ai/artifact/R9296CLMwhfUMZGqZAakAK)
- [Laboratoire](https://claude.ai/artifact/Q6rCjmQpLd1aAZuuKMm7xe) : le projet expliqué pas à pas, en 8 chapitres, pour un débutant
- [Dossier du jury](docs/dossier-jury/README.md) : 134 fiches de preuve (formule, calcul pas à pas, algorithme et alternatives, code, test, sceau, limites, questions), glossaire de 129 termes, écarts relevés
- [docs/](docs/README.md)
- [CONTRIBUTING.md](CONTRIBUTING.md) : workflow git d'équipe
