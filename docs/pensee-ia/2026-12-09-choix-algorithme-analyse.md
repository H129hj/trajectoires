# Analyse : ce que dit la transcription, et ce que nos mesures en disent

La transcription ([2026-12-09-choix-algorithme-transcript.md](2026-12-09-choix-algorithme-transcript.md)) donne un
raisonnement général sur le choix d'un algorithme. Elle n'a rien mesuré. On la relit ligne par ligne contre ce que le
dépôt a testé, pour garder ce qui tient, corriger ce qui ne tient pas, et en tirer la liste des candidats du tournoi.

Légende : ✅ mesuré chez nous et confirmé, 🟡 en partie, ❌ contredit ou à nuancer, ⏳ pas encore testé.

## Les contraintes du problème

| Ce que dit la transcription | Ce que nous avons mesuré | Statut |
|---|---|---|
| Modèle physique obligatoire, pas d'apprentissage de la dynamique | Notre chaîne intègre les N corps (DE440s, relativité solaire) ; jamais de réseau sur les trajectoires | ✅ |
| « Pas assez de données pour du ML » | Vrai pour UN objet (quelques dizaines de mesures). Faux à l'échelle de la POPULATION : la loi de précision est apprise sur 903 points (60 objets), testée à l'aveugle sur 20, répliquée sur 100. La détection d'image s'apprend sur des milliers d'étoiles Gaia. C'est là que notre angle de data scientist a de la valeur : il ne modélise pas la dynamique, il modélise l'ERREUR et sa calibration | ❌ à nuancer |
| Arc court, région de confiance non ellipsoïdale | Une nuit : la profondeur (ρ, ρ̇) n'est pas contrainte, d'où la grille sur la région admissible (M8 : l'échec vient de ρ̇ à 24 h) | ✅ |
| Solutions multiples de Gauss | L'équation de Lagrange a le groupe de Galois S₈, pas de formule exacte (E6). `initial.py` essaie toutes les racines | ✅ |
| Pondération des données hétérogènes | Les erreurs sont corrélées par station et par nuit. L'ellipse formelle couvre 72 à 80 % au lieu de 95 % (T2, M21) | ✅ |
| Méthodes linéarisées non fiables | La covariance formelle est trop petite partout (T2). Le sandwich, son remède usuel, est pire sur les arcs courts | ✅, et plus fort que dit |
| Incertitude qui croît de façon non linéaire | Pas toujours : de quelques jours à quelques mois, l'erreur croît comme une puissance de l'horizon, pas comme une exponentielle (M20). Le chaos n'apparaît qu'aux rencontres proches (M18, Apophis 2029) | ❌ à nuancer |
| Précision de quelques km sur des décennies | Apophis : σ ≈ 21 km en 2028, mais × 3 260 après la rencontre de 2029 (M18) | 🟡 vrai avant 2029 seulement |

## Les algorithmes proposés, et où chacun en est chez nous

| Algorithme | Chez nous | Dans le tournoi |
|---|---|---|
| Corrections différentielles (Gauss-Newton) | `yarkovsky.ajuste7`, `initial.py` | ✅ candidat 3 |
| Covariance linéaire propagée | calculée dans 28 (T2) | ✅ candidat 4 |
| Monte-Carlo de VA tirés de la covariance | absent | ⏳ candidat 5 |
| Line of Variations (Milani 1999) | absent | ⏳ candidat 6, à implémenter |
| Grille sur la région admissible | `corps_neuf.grille_adaptative`, notre méthode | ✅ candidat 7 |
| MCMC | itération 2 | ✅ candidat 8 |
| Extrapolation linéaire, grand cercle | grand cercle déjà mesuré comme base | ✅ candidats 1 et 2 |
| IOBS (Sentry-II), Subset Simulation, Line Sampling | absents | hors champ : ces méthodes estiment une PROBABILITÉ D'IMPACT, une question que notre problématique ne pose pas |
| Partial Banana Mapping | absent | écarté : quasi linéaire, et nos mesures montrent que le linéaire échoue déjà |
| Plan cible (target plane) | plan b d'Öpik pour Apophis 2029 (`11_plan_b.py`) | hors tournoi, déjà fait |

Les affirmations chiffrées de la transcription ne sont pas vérifiées par nous. C'est le cas du coût de la LOV, « 3 à 4
ordres de grandeur » sous le Monte-Carlo, et de la place d'IOBS dans Sentry-II. Le tournoi mesure le coût de calcul de
chaque candidat sur nos cas, plutôt que de le recopier.

## Ce qu'on en retient pour le rapport

1. La transcription confirme l'architecture qu'on a construite : correction différentielle, région de confiance
   échantillonnée, propagation N-corps non linéaire.
2. Elle se trompe sur un point qui compte pour nous. Le manque de données concerne un objet, pas la population, et
   c'est la population qui rend notre travail prouvable : loi apprise, testée à l'aveugle, répliquée.
3. Elle surestime le chaos sur nos horizons. Nos mesures disent « limité par les données » jusqu'à une rencontre proche.
4. Elle ne dit pas comment CHOISIR entre les candidats. Notre réponse est le tournoi : mêmes cas, mêmes métriques,
   intervalles par bootstrap sur les objets, tests appariés corrigés pour la multiplicité, ablation du facteur qui
   fait gagner (`docs/tournoi.md`, `docs/tournoi-images.md`).
