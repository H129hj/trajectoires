# Gestion de projet

Quatre personnes, quatre rôles, un livrable : démontrer qu'on prédit honnêtement la trajectoire d'un corps céleste vu une seule nuit, et le présenter à l'oral. Chaque rôle a un propriétaire. Toute production est relue par un autre rôle avant d'entrer dans `main`.

## Équipe et rôles

Répartition proposée, à confirmer en équipe au point de lancement.

| Rôle | Personne | Possède | Livre | Binôme de relecture |
| --- | --- | --- | --- | --- |
| Chef de projet | Hugo | périmètre, objectifs SMART, planning, risques, portes, oral | `docs/gestion-projet.md`, spec, deck | Analyste |
| Architecte | Mahmoud | structure du dépôt, flux de données, interfaces entre modules, CI, journal des décisions | `src/trajectoires/chemins.py`, `Makefile`, `pyproject.toml`, `.github/`, `docs/decisions.md` | Programmeur |
| Programmeur / data scientist | Dimitri | moteur d'orbite, méthode corps neuf, bancs, calibration, EDA | `src/trajectoires/`, `pipeline/`, `tests/` | Architecte |
| Analyste | Nohan | lecture critique, vérification des chiffres, interprétation, vulgarisation | `docs/eda.md` (lecture), contrôle des chiffres du deck et de la spec, `docs/debats/` | Chef de projet |

Les rôles s'entraident :

- l'architecte relit le code du programmeur ;
- l'analyste vérifie chaque chiffre que le chef de projet met dans le deck ;
- le programmeur explique ses résultats à l'analyste, qui les reformule pour le jury ;
- chacun présente une partie de l'oral.

## Matrice RACI

R = réalise, A = rend des comptes (un seul par ligne), C = consulté, I = informé.

| Livrable | Chef de projet | Architecte | Programmeur | Analyste |
| --- | --- | --- | --- | --- |
| Périmètre et objectifs O1 à O7 | A/R | C | C | C |
| Préenregistrement et sceaux (`registry/`) | A | C | R | C |
| Arborescence, pipeline, CI | I | A/R | C | I |
| Moteur et méthode corps neuf | I | C | A/R | C |
| Bancs, calibration, porte O3, aveugle O1 | C | I | A/R | C |
| EDA | I | C | R | A |
| Vérification des chiffres publiés | C | I | C | A/R |
| Journal des décisions | C | A/R | C | I |
| Spec | A/R | C | C | C |
| Deck et oral | A/R | C | C | R (chiffres, notes) |
| Cartographie IA / humain | A | C | C | R |

## Périmètre

Dans le périmètre :

- prédire la direction d'un corps neuf de J+1 à J+60 à partir de 3 h ou de 24 h d'observations ;
- étalonner la méthode sur Apophis ;
- calibrer l'incertitude, préenregistrer, tester à l'aveugle ;
- présenter le tout.

Hors du périmètre : radar, Gaia, débiaisage des catalogues, probabilité d'impact opérationnelle, comètes, toute itération 4 sans accord de l'équipe. Le détail est dans la spec, section Périmètre.

## Backlog

Une ligne par tâche. Statuts : à faire, en cours, en revue, fait. Une tâche n'est « fait » qu'une fois relue (définition du fini, plus bas).

| Id | Tâche | Rôle | Estimation | Dépend de | Statut |
| --- | --- | --- | --- | --- | --- |
| T01 | Moteur d'orbite et ajustement d'Apophis | Programmeur | — | — | fait |
| T02 | Validation d'Apophis A à E | Programmeur | — | T01 | fait |
| T03 | Sceau 2029 avec Yarkovsky | Programmeur | — | T01 | fait |
| T04 | Restructuration du dépôt, paquet, Makefile, CI | Architecte | — | — | fait |
| T05 | Tests unitaires et de régression | Architecte + Programmeur | — | T04 | fait |
| T06 | Porte synthétique O3 (32 cas) | Programmeur | 1 h de calcul | T04 | fait : réfutée (50 % à 65,3 %) |
| T07 | Lecture critique de l'EDA, trois constats pour l'oral | Analyste | 45 min | EDA | à faire |
| T08 | Vérifier chaque chiffre du deck contre `results/` et `registry/` | Analyste | 45 min | deck | à faire |
| T09 | Empreinte de `corps_neuf.py` ajoutée au registre, lancement d'O1 | Chef de projet + Programmeur | 15 min + 1 h de calcul | T06 passé | fait : porte de l'itération 4 passée, O1 lancé et scellé |
| T15 | Décider en équipe : itération 4 ou arrêt | Toute l'équipe, le chef de projet tranche | 15 min | T06 | fait : itération 4 (go d'Hugo), porte passée |
| T16 | Décider en équipe : itération 5 (σ par station, terme systématique, banc avec biais, nouveau tirage) ou arrêt au 16/12 | Toute l'équipe, le chef de projet tranche | 15 min | T10 | à faire |
| T10 | Calibration O1, verdict « réfuté » ou « corroboré » | Programmeur, lu par l'Analyste | 30 min | T09 | fait : 3 h corroboré, 24 h réfuté |
| T11 | Relire le journal des décisions et la structure (relecture croisée) | Programmeur | 20 min | T04 | à faire |
| T12 | Répartir l'oral : qui dit quelle partie | Chef de projet | 20 min | deck | à faire |
| T13 | Répétition chronométrée de l'oral | Toute l'équipe | 30 min | T08, T12 | à faire |
| T14 | Choix de la licence et de la visibilité du dépôt | Chef de projet | 10 min | — | à faire |

## Planning de la journée

| Créneau | Chef de projet | Architecte | Programmeur | Analyste |
| --- | --- | --- | --- | --- |
| Début | point de lancement (15 min, tous) | | | |
| Bloc 1 | répartition de l'oral (T12) | revue de structure avec le programmeur (T11) | suivi de la porte O3 (T06) | lecture de l'EDA (T07) |
| Point d'étape | 10 min, tous : porte O3 passée ou non | | | |
| Bloc 2 | spec et deck | CI verte, README | O1 si la porte passe (T09, T10) | vérification des chiffres (T08) |
| Fin | répétition (T13, tous) puis revue de clôture | | | |

Si la porte O3 échoue, O1 n'est pas lancé. Le résultat présenté devient le diagnostic de l'échec, et c'est un résultat honnête.

## Rituels

- **Point de lancement** : objectif du jour, risques, qui fait quoi.
- **Point d'étape** : chacun dit ce qu'il a fini, ce qui suit et ce qui le bloque.
- **Revue de clôture** : ce qui est fait, ce qui reste, ce qu'on a appris, puis mise à jour de `docs/decisions.md`.

## Définition du fini

1. Le code tourne via `make` et `make test` est vert.
2. Un autre rôle a relu la PR.
3. Chaque chiffre publié pointe vers un fichier de `results/` ou de `registry/`.
4. Toute décision de méthode est écrite dans `docs/decisions.md`.
5. Aucun fichier du registre n'est modifié.

## Risques du projet

| Risque | Probabilité | Impact | Porteur | Parade |
| --- | --- | --- | --- | --- |
| La porte O3 échoue | moyenne | fort | Programmeur | Présenter l'échec et son diagnostic ; ne pas lancer O1 |
| Calcul trop long pour la journée | moyenne | moyen | Architecte | Lancer en arrière-plan dès le matin ; O1 limité à la strate 24 h si besoin |
| Chiffre faux dans le deck | faible | fort | Analyste | T08, contrôle ligne à ligne |
| Oral trop long | moyenne | moyen | Chef de projet | Répétition chronométrée (T13) |
| Conflits git à 4 | faible | faible | Architecte | Une branche par tâche, PR petites, rebase avant fusion |
