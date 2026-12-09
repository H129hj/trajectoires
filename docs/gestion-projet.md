# Gestion de projet

Quatre personnes, quatre rôles, un livrable : démontrer qu'on prédit honnêtement la trajectoire d'un corps céleste vu une seule nuit, et le présenter à l'oral. Chaque livrable a un propriétaire unique. Toute production est relue par un autre rôle avant d'entrer dans `main`.

## Équipe et rôles

Mise à jour du 09/12/2026, sur décision d'Hugo :
- Hugo est architecte et responsable GitHub ;
- Nohan est chef de projet, et garde l'analyse : vérification des chiffres, deck, oral.

Mahmoud programmeur et Dimitri data scientist sont des propositions, à confirmer avec eux.

| Rôle | Personne | Possède | Livre | Relu par |
| --- | --- | --- | --- | --- |
| Architecte, responsable GitHub | **Hugo** | structure du dépôt, interfaces entre modules, flux de données, choix techniques ; dépôt GitHub, branches, revues, tags, CI, registre des sceaux | `pyproject.toml`, `Makefile`, `src/trajectoires/chemins.py`, `.github/`, `CONTRIBUTING.md`, `registry/`, `docs/decisions.md` | Mahmoud |
| Chef de projet, analyste | Nohan | périmètre, objectifs SMART, planning, risques, portes ; lecture critique, vérification de chaque chiffre publié, vulgarisation | ce fichier, spec, deck, `docs/eda.md`, `docs/decouvertes.md`, `docs/debats/` | Hugo |
| Programmeur | Mahmoud | moteur d'orbite, méthode corps neuf, pipeline, tests | `src/trajectoires/`, `pipeline/`, `tests/` | Hugo |
| Data scientist | Dimitri | bancs synthétiques, calibration, statistique (σ robuste, bootstrap, puissance), Yarkovsky | `pipeline/05`-`08`, `14`, `19`, `21`, `23`, `results/` | Mahmoud ; chiffres vérifiés par Nohan |

Les rôles s'entraident :
- l'architecte (Hugo) relit chaque PR de code ;
- le chef de projet (Nohan) vérifie chaque chiffre qui entre dans le deck et la spec ;
- le data scientist explique ses résultats à Nohan, qui les reformule pour le jury ;
- chacun présente une partie de l'oral et doit savoir expliquer ce que son rôle possède, y compris ce qui a été produit avec l'IA (`docs/mapping-ia-humain.md`).

## Matrice RACI

R = réalise, A = rend des comptes (un seul par ligne), C = consulté, I = informé.

| Livrable | Hugo (archi, GitHub) | Nohan (CP, analyste) | Mahmoud (programmeur) | Dimitri (data scientist) |
| --- | --- | --- | --- | --- |
| Périmètre et objectifs O1 à O7 | C | A/R | C | C |
| Dépôt GitHub, branches, revues, tags, CI | A/R | I | C | I |
| Arborescence, interfaces, pipeline | A | I | R | C |
| Préenregistrement et sceaux (`registry/`) | A | C | C | R |
| Moteur et méthode corps neuf | C | I | A/R | C |
| Bancs, calibration, tests à l'aveugle | C | C | C | A/R |
| Yarkovsky et Apophis 2029 | C | C | C | A/R |
| EDA | I | A | C | R |
| Vérification des chiffres publiés | I | A/R | C | C |
| Audit et contre-validation | A | R | C | C |
| Journal des décisions | A/R | C | C | I |
| Spec | C | A/R | C | C |
| Deck et oral | C | A/R | C | C |
| Cartographie IA / humain | C | A/R | C | C |

## Périmètre

Dans le périmètre :
- prédire la direction d'un corps neuf de J+1 à J+60 à partir de 3 h ou de 24 h d'observations ;
- étalonner la méthode sur Apophis ;
- calibrer l'incertitude, préenregistrer, tester à l'aveugle ;
- présenter le tout.

Hors du périmètre : radar, Gaia, débiaisage absolu des catalogues, probabilité d'impact opérationnelle, comètes. Les itérations 4 et 5 ont reçu le go d'Hugo. Le chantier astéroïdes reste plafonné à 8 h-agent jusqu'au 16/12 (débat D4).

## Fait, par rôle

Tout a été réalisé le 09/12/2026 par Hugo avec l'IA (`docs/mapping-ia-humain.md`). Chaque ligne est rangée sous le rôle qui la possède désormais : son propriétaire la relit et doit savoir l'expliquer à l'oral. La preuve est le commit ou le tag.

### Hugo : architecte, GitHub

| Id | Tâche | Preuve |
| --- | --- | --- |
| F01 | Dépôt git, conventions de commit, attributs, dépendances épinglées | `f2f766e` |
| F02 | Arborescence data / src / pipeline / results / registry / docs | `a420de9` |
| F03 | Paquet installable, Makefile du pipeline | `8232ee1`, `7d4faec` |
| F04 | CI (tests à chaque push), pre-commit, modèles de PR et d'issue, `CONTRIBUTING.md` | `b574dec`, `0fb5fce` |
| F05 | Règle d'or du registre : jamais réécrit, additifs datés, empreintes testées | `daadb6c`, `16f509c`, `39ef730` |
| F06 | Tags annotés de chaque jalon (10 tags) | `git tag` |
| F07 | Journal des décisions D-01 à D-18 | `docs/decisions.md` |
| F08 | Gos des itérations 4 et 5 | D-14, D-18 |

### Nohan : chef de projet, analyste

| Id | Tâche | Preuve |
| --- | --- | --- |
| F10 | Objectifs SMART et préenregistrement du 09/12 | `1197b3a` |
| F11 | Rôles, RACI, backlog, planning, risques | ce fichier |
| F12 | Spec, deck d'oral, page visuelle | liens du README |
| F13 | EDA complète (16 figures) | `435a0b3` |
| F14 | Débats contradictoires D1 à D5 et verdicts | `c35a5ef` |
| F15 | Fiche des données, règle d'aveugle | `b95f631` |
| F16 | Découvertes et statuts, alignés sur l'audit | `8efb6e2`, `fef1acc` |
| F17 | Correction de la fausse période cachée « 2021-2026 » | `8e1d4b0` |
| F18 | Cartographie IA / humain | `08d3f82` |
| F19 | Audit adversarial demandé, constats suivis | `df13e22`, `docs/audit/2026-12-09.md` |

### Mahmoud : programmeur

| Id | Tâche | Preuve |
| --- | --- | --- |
| F20 | Moteur d'orbite de zéro (temps, stations, lumière, 12 corps, relativité) | `b25aa9f` |
| F21 | Ajustement robuste d'Apophis | `1a6731f` |
| F22 | Méthode corps neuf : attribuable, région admissible, grille | `7cf8b66` |
| F23 | Grille adaptative (itération 4) et erreurs systématiques (itération 5) | `3873686`, `5198c3f` |
| F24 | Tests : temps, rang, région admissible, blanchiment, régressions | `16f509c` |
| F25 | Script de verdict versionné, gelé avant O1-bis | `9692093` |

### Dimitri : data scientist

| Id | Tâche | Preuve |
| --- | --- | --- |
| F30 | Bancs réels et synthétiques, porte O3 (itérations 3 et 4) | `df1efc0`, `7e8d107`, `b81463b`, `9feb1b1` |
| F31 | Test à l'aveugle O1 et son verdict | `f681c56`, `a2a7381` |
| F32 | Yarkovsky : sceau 2029, comparaison au JPL, pondération, catalogues, validation croisée, fin d'arc | `a1faade`, `0148e82` à `9898f5a` |
| F33 | Banc biaisé de l'itération 5 (T5a, T5b) | `2adf28f` |
| F34 | Diagnostic des échecs à 24 h (erreur sur ρ̇) | `ada0c87` |
| F35 | Structure mathématique mesurée, preuve E6 | `141aa52`, `36528b1` |

## À faire, par rôle

Priorités : P1 avant l'oral, P2 avant le 16/12, P3 si le temps le permet.

### Hugo : architecte, GitHub

| Id | Tâche | Prio | Estimation | Dépend de | Statut |
| --- | --- | --- | --- | --- | --- |
| T20 | Décider des lignes de co-auteur IA dans l'historique (règle Ynov) avant tout push | P1 | 10 min | — | à faire |
| T21 | Créer le dépôt GitHub (privé ou organisation du cours), pousser `main` et les tags | P1 | 15 min | T20 | à faire |
| T22 | Protéger `main` : PR obligatoire, une relecture, CI verte | P1 | 10 min | T21 | à faire |
| T23 | Inviter Nohan, Mahmoud et Dimitri ; une issue par tâche de ce backlog, assignée à son propriétaire | P1 | 20 min | T21 | à faire |
| T24 | Horodatage externe des sceaux (tags poussés, ou OpenTimestamps) | P1 | 15 min | T21 | à faire |
| T14 | Licence et visibilité du dépôt | P1 | 10 min | T21 | à faire |
| T27 | Interface commune des scores de couverture (rang isotrope, rang de Mahalanobis), sans toucher aux fichiers gelés | P2 | 30 min | — | à faire |
| T28 | Téléchargement MPC sûr (ne jamais mettre en cache une réponse vide), dans un module neuf, `corps_neuf.py` étant gelé | P2 | 20 min | — | à faire |
| T30 | Lean (vérifier E6) : décider entre le VPS et le PC | P3 | 10 min | — | à faire |

### Nohan : chef de projet, analyste

| Id | Tâche | Prio | Estimation | Dépend de | Statut |
| --- | --- | --- | --- | --- | --- |
| T25 | Confirmer les rôles avec Mahmoud et Dimitri | P1 | 10 min | — | à faire |
| T12 | Répartir l'oral : qui dit quelle partie | P1 | 20 min | T25 | à faire |
| T08 | Vérifier chaque chiffre du deck et de la page contre `results/` et `registry/` | P1 | 45 min | — | à faire |
| T07 | Lecture critique de l'EDA, trois constats pour l'oral | P1 | 45 min | — | à faire |
| T46 | Relire seul le verdict d'O1-bis (recalcul indépendant) | P1 | 20 min | T40 | à faire |
| T48 | Préparer les réponses au jury sur l'audit (38 σ → 10 σ, 3 h non corroboré) | P1 | 30 min | — | à faire |
| T26 | Mettre la spec à jour avec l'audit et O1-bis | P1 | 20 min | T40 | à faire |
| T47 | Écrire la limite « biais de sélection » (l'univers ne contient que des objets retrouvés) | P2 | 15 min | — | à faire |
| T29 | Décider de la suite au 16/12 : arrêt du chantier ou itération 6 | P2 | 15 min | T40, T42 | à faire |

### Mahmoud : programmeur

| Id | Tâche | Prio | Estimation | Dépend de | Statut |
| --- | --- | --- | --- | --- | --- |
| T11 | Relire la structure et le journal des décisions | P1 | 20 min | — | à faire |
| T31 | Rang de la vérité par Mahalanobis local (angle mort M12), avec tests sur nuages allongés | P2 | 1 h | T27 | à faire |
| T32 | Une graine par cas (`SeedSequence.spawn`) dans les bancs | P2 | 30 min | — | à faire |
| T33 | Blanchiment recalculé avec le σ réestimé ; nuits découpées en heure locale | P2 | 45 min | — | à faire |
| T34 | Bancs qui gardent leurs nuages sur disque, pour rejouer tout nouveau score | P2 | 30 min | T31 | à faire |
| T35 | Implémenter T28 | P2 | 20 min | T28 | à faire |

### Dimitri : data scientist

| Id | Tâche | Prio | Estimation | Dépend de | Statut |
| --- | --- | --- | --- | --- | --- |
| T40 | Verdict d'O1-bis par `pipeline/24_verdicts.py`, scellé et tagué | P1 | 20 min | calcul en cours | en cours |
| T41 | Banc synthétique représentatif : distances réelles, b mesuré (0,30″), valeurs aberrantes | P2 | 1 h | T32 | à faire |
| T42 | Rejouer O3, O1 et O1-bis avec le nouveau rang | P2 | 1 h de calcul | T31, T34 | à faire |
| T43 | σ robuste (erreurs groupées) intégré au pipeline Yarkovsky, plus seulement dans l'audit | P2 | 30 min | — | à faire |
| T44 | Puissance : combien d'objets pour conclure (au moins 100, correction de multiplicité) | P3 | 30 min | — | à faire |
| T45 | Erreur sur ρ̇ à 24 h : vraisemblance à queues épaisses | P3 | 1 h | T42 | à faire |

### Toute l'équipe

| Id | Tâche | Prio | Estimation | Dépend de | Statut |
| --- | --- | --- | --- | --- | --- |
| T13 | Répétition chronométrée de l'oral, menée par Nohan | P1 | 30 min | T08, T12 | à faire |

## Rituels

- **Point de lancement**, mené par Nohan : objectif du jour, risques, qui fait quoi.
- **Point d'étape** : chacun dit ce qu'il a fini, ce qui suit et ce qui le bloque.
- **Revue de clôture** : ce qui est fait, ce qui reste, ce qu'on a appris. Hugo met ensuite à jour `docs/decisions.md`.

## Définition du fini

1. Le code tourne via `make` et `make test` est vert.
2. Un autre rôle a relu la PR.
3. Chaque chiffre publié pointe vers un fichier de `results/` ou de `registry/`.
4. Toute décision de méthode est écrite dans `docs/decisions.md`.
5. Aucun fichier du registre n'est modifié ; une correction passe par un additif daté.
6. La lecture d'un test est fixée avant son agrégat.

## Risques du projet

| Risque | Probabilité | Impact | Porteur | Parade |
| --- | --- | --- | --- | --- |
| Question du jury sur les statuts corrigés | forte | moyen | Nohan | T48 : présenter l'audit comme une force (on l'a demandé, on a corrigé) |
| Chiffre faux dans le deck | faible | fort | Nohan | T08, contrôle ligne à ligne |
| Antériorité des sceaux contestée | moyenne | fort | Hugo | T24, horodatage externe |
| Traces IA dans l'historique (règle Ynov) | moyenne | fort | Hugo | T20 avant tout push |
| Calcul trop long | moyenne | moyen | Hugo | lancer en arrière-plan ; une graine par cas pour rejouer par morceaux |
| Conflits git à quatre | faible | faible | Hugo | une branche par tâche, PR petites, rebase avant fusion |
| Oral trop long | moyenne | moyen | Nohan | T13, répétition chronométrée |
