# Veille : forums, méthodes récentes, relecture de notre loi

Trois recherches indépendantes, en lecture seule, le 09/12/2026. Chaque affirmation porte sa source ; ce qui n'a pas pu être lu est dit.

## 1. Ce qu'en disent les observateurs

**Reddit**, lu en accès public sans compte. Astronomy Stack Exchange et Cloudy Nights sont restés inaccessibles (erreur 403).

| Fil | Ce qui est dit | Lecture face à nos résultats |
| --- | --- | --- |
| [r/Astronomy, 22/09/2024](https://www.reddit.com/r/Astronomy/comments/1fmx3gy/2024_pt5_and_3_body_problem/) | « Toutes les orbites deviennent imprévisibles après un certain temps… cela dépend du nombre d'observations et du temps écoulé entre elles. Un objet observé quelques heures : après quelques années, on ne sait plus où il est sur son orbite » | c'est notre loi en mots : l'erreur dépend du rapport horizon / durée observée |
| [r/askastronomy, 02/09/2024](https://www.reddit.com/r/askastronomy/comments/1f6t71i/how_do_you_figure_out_an_objects_orbit_from_a/) | « Plus la durée d'observation est longue, plus l'erreur diminue » ; la distance vient de l'ajustement de l'orbite | confirmé, et chiffré par notre exposant −1,6 |
| [r/OutOfTheLoop, 17/02/2025](https://www.reddit.com/r/OutOfTheLoop/comments/1ir80j9/whats_up_with_this_asteroid_that_might_hit_the/) (837 votes), [r/askastronomy, 03/02/2025](https://www.reddit.com/r/askastronomy/comments/1igihjz/why_did_2024_yr4s_impact_probability_drop/) | le public ne comprend pas qu'une probabilité d'impact (2024 YR4) monte puis s'effondre, et y voit une erreur de calcul | la bonne explication (la zone d'incertitude se resserre, puis exclut la Terre) est exactement la question de l'honnêteté de l'incertitude (T2) |
| [r/spaceporn, 21/02/2025](https://www.reddit.com/r/spaceporn/comments/1iunh94/2024_yr4_probability_of_earth_impact_crashing_to/) | « C'est exactement ce que les experts avaient annoncé : la zone visée se rétrécit » | bonne intuition du public averti |
| [r/todayilearned, 11/03/2026](https://www.reddit.com/r/todayilearned/comments/1rr20ip/til_that_an_asteroid_named_hermes_was_lost_for_66/) | Hermès, perdu 66 ans : trajectoire trop chaotique pour relier 1937 et 2003 | rejoint M18 : les rencontres proches détruisent la prévisibilité |
| [r/askastronomy, 09/12/2019](https://www.reddit.com/r/askastronomy/comments/e87l4z/orbit_determination_with_find_orb/) | à un amateur sous Find_Orb : des résidus moyens trop grands signalent un mauvais référencement ou un mauvais temps ; ils devraient être environ dix fois plus petits | rejoint notre plancher de bruit (0,42″) : on ne prédit pas mieux qu'on ne mesure |

**Le chaos, vu par Reddit.** La réponse la plus répandue ([r/explainlikeimfive](https://www.reddit.com/r/explainlikeimfive/comments/70yda6/eli5_why_is_it_so_difficult_to_predict_the/), [r/Showerthoughts](https://www.reddit.com/r/Showerthoughts/comments/50nybo/we_can_predict_the_trajectory_of_planets_and/), un fil ELI5 collé par l'équipe) : « l'espace a peu de forces, donc c'est prévisible ; la météo est chaotique ». Deux réponses plus justes : « les orbites et la météo sont toutes deux chaotiques, mais pour les orbites l'exposant est minuscule » ([r/askscience, 2016](https://www.reddit.com/r/askscience/comments/4mz05r/how_can_people_predict_when_the_next_eclipse/)) ; « le chaos compte pour les objets qui passent près d'une planète » ([r/askscience, 2018](https://www.reddit.com/r/askscience/comments/94fd86/why_cant_we_precisely_compute_orbits/)). Le public a aussi l'intuition du trou de serrure d'Apophis ([r/asteroid, 2024](https://www.reddit.com/r/asteroid/comments/1crh1xr/apophis_99942/)).

**Ce que nos données tranchent.** Trois régimes :

| Régime | Ce qui limite | Mesure |
| --- | --- | --- |
| Objet récent, horizon de jours à mois | le manque de données, pas le chaos | erreur ∝ (horizon / durée)^1,6 ; croissance en puissance dans 96 % des 119 séries (M20) |
| Objet bien suivi | le bruit des mesures | plancher de 0,42″ (M19) |
| Après une rencontre proche | le chaos, d'un coup | Apophis : incertitude × 3 260 en 2029 (M18) |

L'idée reçue se trompe donc de cause : un astéroïde neuf est difficile à prédire parce qu'on l'a observé trop peu longtemps, pas parce que sa dynamique est chaotique.

Chiffres sourcés pour la comparaison :
- **Météo** : limite intrinsèque d'environ deux semaines, limite pratique actuelle d'environ 10 jours ; réduire l'incertitude initiale d'un facteur 10 n'ajoute que 5 jours ([Zhang et al. 2019, J. Atmos. Sci. 76, 1077](https://par.nsf.gov/servlets/purl/10099073)) ; à petite échelle, une heure pour un cumulus (Lorenz 1969, résumé).
- **Géocroiseurs** : temps de Lyapunov de 50 à 150 ans, dû surtout aux rencontres proches (Tancredi, Motta et Froeschlé 2000, A&A 356, 339, extrait) ; bien plus long que les arcs observés.
- **Apophis 2029** : la rencontre amplifie fortement l'incertitude ([ESA](https://www.esa.int/Space_Safety/Planetary_Defence/apophis)) ; le radar a augmenté de 800 % le taux de croissance de l'incertitude à travers la rencontre ([Giorgini et al. 2008, Icarus 193](https://cneos.jpl.nasa.gov/doc/apophis/Apophis_published.pdf)). Aucun facteur global publié n'a été trouvé : notre « × 3 260 » est un résultat maison.

Phrase d'oral : « Un astéroïde neuf se prédit mal parce qu'on l'a observé trop peu de temps. Son chaos ne compte qu'après des décennies ou à une rencontre proche, alors que la météo plafonne à environ deux semaines. »

**Sources professionnelles**, lues en complément :

| Idée qui circule | Source | Lecture |
| --- | --- | --- |
| Il faut au moins deux nuits pour annoncer un objet | MPC, [arXiv 1805.02804](https://arxiv.org/pdf/1805.02804) | vrai ; c'est une règle d'annonce |
| Une orbite précise à la prochaine apparition demande plus de 20 jours d'arc | même source | vrai ; cohérent avec notre loi |
| L'espacement des nuits compte plus que leur nombre | même source | **confirme notre découverte** : la durée totale ne résume pas tout (M19, objets en paquets) |
| L'orbite s'améliore beaucoup plus vite au-delà d'environ 6 jours | [Desmars et al., arXiv 1303.2946](https://arxiv.org/pdf/1303.2946) | cohérent avec une loi de puissance de la durée |
| Les erreurs d'une même station sur une nuit sont corrélées | [Bill Gray, Find_Orb](https://www.projectpluto.com/errors.htm) | vrai ; c'est notre facteur 3,55 sur Apophis |
| Les biais de catalogue d'étoiles vont jusqu'à 175 milli-secondes d'arc | [Eggl et al. 2020](https://arxiv.org/abs/1909.04558) | vrai, mais sous notre plancher de 0,42″ |
| « 2024 YR4 a changé de trajectoire » | ESA, NASA | faux : c'est l'incertitude qui se resserre et finit par exclure la Terre |
| Scout retire un objet de la page de confirmation quand sa région fait environ dix fois le champ d'un télescope de suivi | [Scout, JPL](https://cneos.jpl.nasa.gov/scout/intro.html) | vrai ; c'est une règle d'utilité, comme notre tableau des champs |

Questions que le public et le jury poseront : pourquoi une nuit ne suffit pas (deux inconnues : distance et vitesse radiale) ; l'erreur a-t-elle des queues épaisses (montrer les quantiles) ; quelle vérité de référence ; 80 objets suffisent-ils ; un amateur mal calibré ; comment passer d'une erreur en secondes d'arc à une chance de retrouver l'objet.

## 2. État de l'art récent (2022-2026)

| Notre élément | Verdict | Référence |
| --- | --- | --- |
| Grille sur (ρ, ρ̇), région admissible | déjà l'état de l'art | Milani et al. 2004 ; Scout (JPL), « systematic ranging » |
| Rang de la vérité, test de couverture à l'aveugle | **rare** : aucune étude équivalente trouvée sur les régions du JPL ou de l'ESA | — |
| Covariance par blocs station-nuit (facteur 3,55) | connu dans le principe | Farnocchia et al. 2015 : lots de 8 h, poids relâchés en √N (√7,5 ≈ 2,7, même ordre) |
| Pondération uniforme σ = 0,5″ | **en retard** | poids de Vereš et al. 2017, utilisés par le JPL |
| Loi empirique erreur(horizon, durée) | **aucune loi équivalente publiée trouvée** ; forme attendue par la théorie | théorie : erreur ∝ H/L (vitesse) à (H/L)² (distance mal contrainte) ; Bernstein et Khushalani 2000 |
| Apprentissage automatique | non utilisé, à raison | aucun gain démontré trouvé sur ce problème ; le seul usage solide est la classification de tracklets (Cloete, Vereš, Loeb 2024) |
| Rubin / LSST | non utilisé | 11 000 nouveaux astéroïdes en six semaines (avril 2026), dont 33 géocroiseurs : futur réservoir d'objets à l'aveugle |
| Yarkovsky hors Apophis | non fait | Greenberg et al. 2020 (247 géocroiseurs), Dziadura et al. 2023-2025 |

Les cinq améliorations les plus utiles : poids de Vereš et incertitudes ADES ; comparer notre covariance par blocs à la règle de Farnocchia 2015 ; rang de Mahalanobis et test d'uniformité ; comparaison appariée à Scout ; validation de Yarkovsky sur les catalogues de Greenberg et de Dziadura.

## 3. Relecture sceptique de notre loi

| Critique | Vérifiée par nous | Conséquence |
| --- | --- | --- |
| « 75,9 % des cellules à un facteur 2 » porte sur des médianes, pas sur des objets | oui : point par point, 34 % à un facteur 2, 51 % à un facteur 3, 80 % à un facteur 10 (test) | la loi donne un ordre de grandeur, pas l'erreur d'un objet |
| Le verdict est fragile | oui : bootstrap sur les objets, P(≥ 70 %) ≈ 0,32 | à confirmer sur un tirage neuf d'au moins 100 objets |
| Les exclusions ne sont pas neutres | oui : 23 calculs perdus sur 9 objets à l'apprentissage, 6 sur 2 au test ; réintégrés, la v2 tombe à 70,0 % | défaut de code à corriger, puis tout rejouer |
| La loi dépend de la méthode (grille pour L ≤ 1 j, moindres carrés au-delà) | rapporté (exposants différents selon la méthode) | elle décrit notre chaîne, pas toute chaîne |
| Les exposants 1,58 et 1,60 sont égaux : une loi en H/L seul suffit | rapporté | tester la forme à un paramètre |
| Le préfacteur varie d'un facteur 12 d'un objet à l'autre | rapporté | il manque des variables : distance, élongation, mouvement propre, répartition des nuits |
| Deux lois testées sur le même jeu | oui, déclaré dans le verdict | multiplicité |

**Ce qu'on peut affirmer :** sur des géocroiseurs suivis au moins 31 jours, avec notre chaîne, l'erreur médiane croît comme (horizon / durée)^1,6 au-dessus d'un plancher d'environ 0,4″, et cette loi bat nettement un modèle qui ignore la durée. **Ce qu'on ne peut pas affirmer :** prédire l'erreur d'un objet donné à un facteur 2, ni une validité hors de notre chaîne et de notre univers d'objets.
