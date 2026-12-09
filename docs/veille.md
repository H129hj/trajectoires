# Veille : forums, méthodes récentes, relecture de notre loi

Trois recherches indépendantes, en lecture seule, le 09/12/2026. Chaque affirmation porte sa source ; ce qui n'a pas pu être lu est dit.

## 1. Ce qu'en disent les observateurs

**Limite.** Reddit, Astronomy Stack Exchange et Cloudy Nights étaient inaccessibles à nos outils (blocage ou erreur 403). Ce qui suit vient de sources professionnelles ou semi-professionnelles : MPC, ESA, auteur de Find_Orb, articles arXiv. On ne peut donc pas dire « ce que pense le public ».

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
