# Cartographie du travail entre l'humain et l'IA

Dans ce projet, l'humain pose les questions, fixe les exigences et tranche. L'IA exécute : code, calculs, documents, débats contradictoires. Le jugement final des résultats revient à des tiers humains : observatoires, relecteurs, jury.

Trois outils structurent cette page :

- une **story map** : ce qui a été fait, activité par activité, et par qui ;
- une **carte des compétences** (skills mapping) : qui détient quoi ;
- les **points d'appel à l'humain** : là où l'IA doit s'arrêter et demander.

Vocabulaire : « story mapping » et « skills mapping » sont des pratiques établies, et FeatureMap est un outil de story mapping. Les étiquettes « Human Tool » (l'IA qui invoque l'expertise humaine comme une ressource) et « Human Engine Assessment » sont reprises de la demande. Ce ne sont pas des cadres standard vérifiés ici.

Acteurs :

- **Humain** : Hugo, porteur du projet.
- **IA orchestratrice** : Claude Opus 5.5, la session principale. Elle écrit le code, lance les calculs et rédige.
- **Agents IA** : instances Opus en lecture seule. Ils débattent, relisent et analysent, et ne modifient aucun fichier.
- **Tiers** : Minor Planet Center et observateurs (données), JPL (éphémérides et références), jury, futurs relecteurs.

## Story map

La ligne du haut suit le parcours du projet, de gauche à droite. Dessous figurent les tâches de la première livraison, faites au 09/12/2026, puis celles de la suivante.

| Activité → | Cadrer | Collecter | Modéliser | Valider | Raisonner | Communiquer | Gérer |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **Livraison 1 (faite)** | Question, exigences de preuve, cap « de zéro » — *humain* | Téléchargement MPC, JPL, stations — *IA* | Moteur N corps, Gauss, ajustement, grille — *IA* | Apophis A à E, bancs, thermomètre, sceau 2029 — *IA* | Débats D1 à D5, Galois, géométrie — *agents IA* + *IA* | Spec, page visuelle, deck — *IA* ; trame de l'oral (Aristote, passé-présent-futur) — *humain* | SMART, préenregistrement, budget, portes — *IA* sur demande *humaine* |
| **Livraison 2 (à faire)** | Accepter ou refuser une itération 4 — *humain* | Observations des 20 objets aveugles — *IA* | — | O3 puis O1 à l'aveugle — *IA* ; résultat lu et accepté — *humain* | Preuve E6 relue — *agent IA* indépendant | Présenter l'oral — *humain* | Arrêt au 16/12, transfert vers Search Console — *humain* tranche |
| **Plus tard** | — | Mesures de 2029 — *tiers* | — | Jugement du sceau le 13/04/2029 — *tiers* | Réplique indépendante (D3) — *tiers* | Publication éventuelle — *humain* | — |

## Carte des compétences

| Compétence | Humain | IA orchestratrice | Agents IA | Tiers |
| --- | --- | --- | --- | --- |
| Formuler la question, la cadrer, en voir la portée | ●●● | ● | ● | |
| Mécanique céleste et détermination d'orbite | ● | ●●● | ●● | ●●● JPL, MPC |
| Statistique bayésienne, calibration, préenregistrement | ● | ●●● | ●● | |
| Algèbre (Galois) et géométrie (Sylvester, Gromov) | ● | ●●● | ●●● | relecteur |
| Génie logiciel, dépôt, tests | ● | ●●● | ● | |
| Contradiction et débat de fond | ●● | ● | ●●● | |
| Arbitrer, accepter un risque, engager le projet | ●●● | | | |
| Parler à un jury, convaincre (ethos, pathos, logos) | ●●● | ● (prépare) | | jury |
| Produire la vérité de terrain (observations) | | | | ●●● |

Lecture : ●●● porte la compétence, ●● contribue fortement, ● contribue.

## Points d'appel à l'humain (« Human Tool »)

L'IA ne franchit aucun de ces points seule. Elle s'arrête, expose le dossier et demande.

| Point d'appel | Pourquoi l'humain | Ce que l'IA prépare |
| --- | --- | --- |
| Pousser le dépôt, partager une page, publier | Geste vers l'extérieur | Dépôt propre, liste de ce qui sort |
| Prolonger le budget au-delà de 8 heures-agent | Engagement de ressources | État des objectifs, coût estimé |
| Accepter le verdict d'O1 (« réfuté » ou « corroboré ») | Le vocabulaire engage la crédibilité | Chiffres, intervalles, critère préenregistré |
| Choisir une licence | Engagement juridique | Options comparées |
| Ce qui se dit à l'oral | La parole et la conviction sont les siennes | Deck, notes, chiffres vérifiés |
| Validation par un tiers (débat D3) | L'IA ne peut pas être son propre tiers | Paquet de réplique : dépôt, `make tout` |

## Alignement capacités-tâches (« Human Engine Assessment »)

| Tâche | Ce que l'IA fait bien | Risque si l'IA est seule | Contrôle en place |
| --- | --- | --- | --- |
| Écrire et corriger le moteur | Vite et juste sur les formules connues | Erreur silencieuse (exemples : signe de dx, EPS hérité) | Tests, régressions à l'octet près, comparaison au JPL |
| Juger sa propre méthode | — | Se noter sur ses données de réglage | Préenregistrement, aveugle, porte synthétique |
| Débattre | Arguments des deux camps en parallèle | Fausse contradiction (même modèle) | Juge séparé, verdicts écrits, l'humain tranche |
| Communiquer | Mise en forme, cohérence des chiffres | Ton trop sûr | Vocabulaire réfuté, corroboré, validé ou prouvé |
| Décider | Proposer et chiffrer | Engager sans mandat | Points d'appel ci-dessus |
