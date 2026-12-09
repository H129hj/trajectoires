# Rapport : nos résultats, comparés et questionnés

Ce rapport ne reprend que nos propres tests et leurs chiffres, tirés de `results/` et `registry/`. Chaque résultat est comparé à une référence, puis questionné : pourquoi ce chiffre, et que vaut-il ? La relecture par un audit extérieur est à part, dans [audit/2026-12-09.md](audit/2026-12-09.md). La chaîne de calcul est décrite dans [pipeline.md](pipeline.md).

## Réponse à la problématique

> **Dans quelle mesure peut-on prédire avec précision la trajectoire future d'un astéroïde à partir de données brutes d'observation astronomique ?**

**Réponse courte.** Dans une très large mesure, et on peut le chiffrer pour n'importe quel géocroiseur. Sur 80 objets, nous avons mesuré l'erreur réelle de prédiction contre leurs vraies observations ultérieures, pour des durées observées de 3 h à 32 jours et des horizons de 12 h à plus de 100 jours. Elle suit une loi simple, apprise sur 60 objets puis vérifiée à l'aveugle sur 20 objets jamais vus (`registry/verdict_loi_precision_2026-12-09.json`, tag `verdict-T1`) :

> **erreur ≈ √( 0,42″² + ( 2,1″ × horizon^1,60 / durée^1,58 )² )**, plafonnée à 180°.

Trois enseignements en découlent :
- la précision dépend surtout du **rapport entre l'horizon et la durée observée** : prédire deux fois plus loin coûte autant que d'avoir observé deux fois moins longtemps ;
- elle ne descend jamais sous **0,42″**, le bruit des mesures elles-mêmes : on ne prédit pas mieux qu'on ne mesure ;
- elle donne **l'ordre de grandeur, pas l'erreur d'un objet précis** : point par point, sur les objets jamais vus, 34 % des erreurs sont à un facteur 2 de la loi, 51 % à un facteur 3, 80 % à un facteur 10 ; d'un objet à l'autre, le préfacteur varie d'un facteur 12 environ ;
- la corroboration est **à la limite** : 75,9 % des cellules à un facteur 2, mais 70,0 % (le seuil exact) si l'on réintègre deux objets exclus par un défaut de code (le même défaut a retiré 23 calculs sur 9 objets à l'apprentissage). Ces deux objets, aux mesures groupées en paquets, sont plus mal prédits que la loi ne l'annonce : la durée totale observée ne résume pas tout, la répartition des nuits compte aussi.

- **la réplication la réfute selon notre règle** (`registry/verdict_replication_loi_2026-12-09.json`, tag `verdict-replication`) : sur 99 objets neufs, 65,4 % des cellules sont à un facteur 2, sous le seuil de 70 %. La loi reste 2,7 fois plus juste que le modèle nul sur l'échelle logarithmique, mais elle sous-estime l'erreur réelle d'environ 30 % (biais +0,11 dex). Elle tient pour les objets suivis moins d'un mois (76,5 %) et échoue pour ceux suivis plus longtemps (58,3 %). Conclusion honnête : **la loi donne l'ordre de grandeur de l'erreur pour tout géocroiseur, à un facteur 10 près dans trois cas sur quatre ; elle n'est pas assez juste pour prédire l'erreur à un facteur 2**. Une loi v3 (biais corrigé, nombre de nuits) devra être jugée sur un tirage neuf.

![Loi de précision](../results/figures/loi_precision.png)

Les cas particuliers ci-dessous, d'Apophis aux nuits de 3 h, sont des points de cette loi.

| Données de départ | Horizon prédit | Erreur médiane obtenue | Comparé à | Ce qu'on peut affirmer |
| --- | --- | --- | --- | --- |
| Apophis, 17 ans de mesures (2004-2020) | 1 à 5 mois | **1,08″** (0,0003°) | précision des mesures : 0,36″ | prédiction quasi au niveau du bruit des télescopes |
| Apophis, 3 ans seulement (2004-2007) | 1 à 14 ans | **4,2″** | même chaîne, arc long : 1,08″ | l'erreur grandit quand l'arc raccourcit, mais reste minuscule |
| Apophis, toutes les mesures | 8 ans (13/04/2029) | distance de **38 027,5 km, σ ≈ 20 km** (0,05 %) | JPL, avec radar : 38 011,5 km | compatible avec les professionnels ; jugé en 2029 |
| Un astéroïde neuf, une nuit de 24 h | 1 à 2 jours | **3 à 11″** (0,05′ à 0,19′) | méthode naïve : 1,5′ à 1,7′ | très précis à court terme |
| Une nuit de 24 h | 1 à 2 mois | **20′ à 43′** (0,3° à 0,7°) | méthode naïve : 11° à 17° | on retrouve l'objet dans un champ de télescope ; l'incertitude annoncée n'est pas encore prouvée honnête |
| Une nuit de 3 h | 1 à 2 jours | **31′ à 34′** (environ 0,5°) | méthode naïve : 5′ | la méthode naïve fait mieux comme point |
| Une nuit de 3 h | 1 à 2 mois | **16° à 32°** | méthode naïve : 13° à 20° | **impossible** : la zone possible couvre une centaine de degrés de ciel |

Sources : `results/valide-sortie.txt`, `registry/apophis_2029_scelle.json`, `results/audit_yark2029.log`, `results/aveugle_O1_resultats.json`, `results/aveugle_O1bis_resultats.json` (médianes par fenêtre, deux tirages de 20 objets).

**Remonter jusqu'aux pixels.** « Données brutes » peut aussi vouloir dire les images elles-mêmes. Nous avons donc mesuré nos propres positions sur les pixels de ZTF. Sur des champs jamais vus, elles sont deux fois plus justes que le catalogue livré par ZTF : 0,087″ contre 0,176″ (T12, `verdict-test-images`). Nourrie de ces positions, notre chaîne d'orbite a battu les positions du MPC sur un premier objet : 27″ contre 123″ à J+74 (M25). La réplication préenregistrée sur 10 objets ne tranche pas (T14, `verdict-orbite-pixels`, M28) : 2 objets seulement vont jusqu'à la prédiction, et chacun donne raison à un côté. La justesse de nos mesures se réplique (0,048″). Ce qui bloque est la cadence d'une seule station, trop peu de poses en 7 jours, et la fragilité de l'ajustement sur un arc pauvre.

**Ce qui limite la prédiction, du plus fort au plus faible.**
1. **La durée d'observation.** Une nuit mesure bien la direction de l'objet, très mal sa distance et sa vitesse radiale. À 3 h, ces deux inconnues restent libres ; à 24 h, la courbure du mouvement commence à les fixer.
2. **Les erreurs réelles des télescopes.** Les mesures d'une même station, une même nuit, se trompent ensemble. En tenir compte multiplie l'incertitude de Yarkovsky par 3,55 et celle de 2029 par 5.
3. **Les petites forces.** Sur des années, la poussée de la chaleur du Soleil (Yarkovsky, un dix-milliardième de sa gravité) déplace Apophis d'une centaine de kilomètres en 2029 : on la mesure depuis les données brutes seules, à environ 10 σ.
4. **Les mathématiques.** L'équation de Gauss n'a pas de formule exacte (groupe S₈) : on ne peut prédire qu'en calculant un nuage de solutions possibles, jamais une réponse unique à partir d'une nuit.

**Ce que « avec précision » doit vouloir dire.** Une prédiction utile ne se juge pas seulement à son erreur, mais à l'honnêteté de l'incertitude qu'elle annonce. Sur ce point :
- à 3 h, on sait que l'incertitude annoncée est fausse à un mois (la zone à 50 % ne contient la vérité que 7,7 % puis 15,4 % du temps, sur deux tirages) ;
- après plusieurs nuits, l'ellipse d'erreur classique est trop petite sur tout géocroiseur : la vraie position tombe dedans 72 à 80 % du temps au lieu de 95 %. La correction « robuste » usuelle fait pire sur les arcs courts (46 à 66 %) et ne devient honnête qu'au-delà d'une vingtaine de blocs station × nuit (M21) ;
- à 24 h, on ne peut pas encore conclure : avec 9 à 14 objets par test, même une méthode parfaite échouerait à nos critères dans 84 à 96 % des cas (M15). Il faut environ 100 objets exploitables par cas.

**Conclusion.** À partir de données brutes, on prédit avec une grande précision la trajectoire d'un astéroïde bien observé : quelques secondes d'arc à quelques mois, une vingtaine de kilomètres huit ans à l'avance. Pour un astéroïde vu une seule nuit, la réponse dépend de la durée de cette nuit : 24 h suffisent pour le retrouver un mois plus tard, 3 h non. La frontière se situe entre les deux, et la démontrer proprement demande dix fois plus d'objets que nous n'en avons testés.

## 1. Notre angle, et comment on juge

Pour répondre, on a pris deux cas extrêmes : Apophis, observé pendant 17 ans, et des astéroïdes neufs vus une seule nuit (3 h ou 24 h de mesures). Peut-on dire où ils seront dans un jour, puis dans un mois, et annoncer une incertitude honnête ?

On ne se juge jamais seul. Chaque chiffre est comparé à l'une de quatre références :
- **la réalité** : les observations suivantes, cachées pendant le calcul ;
- **le JPL** : l'orbite professionnelle, qui utilise aussi le radar ;
- **un critère écrit d'avance** : préenregistré et scellé par SHA-256 dans `registry/` ;
- **une méthode naïve** : le grand cercle, qui prolonge le mouvement observé en ligne droite sur le ciel.

« Honnête » veut dire qu'une région annoncée à 95 % contient la vérité environ 95 fois sur 100. Le critère retenu est d'au moins 85 % ; pour le cœur à 50 %, il faut entre 35 et 65 %.

**Dans le temps, pas seulement en validation croisée.** Une validation croisée tire ses plis au hasard. Elle mesure si un modèle généralise à des points comme ceux qu'il a vus ; avec nos données groupées par objet, elle fuit. Tout test qui juge une prédiction se fait donc dans le temps : on apprend sur le passé et on juge sur le futur, ou à rebours pour la réplication de la loi. Le même tournoi rejoué sous cinq schémas (`docs/cross-contre-temps.md`, M27) le montre. Sur des objets jamais vus, le gradient boosting paraît le meilleur en croisée naïve (0,38 dex) et ne l'est plus dès qu'on tient les objets à l'écart (0,45). En extrapolation vers des arcs plus longs, il s'effondre (1,01 contre 0,40 pour la loi v2). Dans le temps, aucun modèle ne se détache : les intervalles se recouvrent.

## 2. Apophis : la chaîne prédit-elle des mesures qu'elle n'a pas vues ?

| Test | Notre résultat | Comparé à | Lecture |
| --- | --- | --- | --- |
| Ajustement 2004-2020, prédiction de janv.-mai 2021 (3 511 mesures cachées) | 1,08″ d'erreur médiane | rms d'ajustement de 0,36″ ; Soleil seul (Kepler) : 659,75″ ; sans relativité : 3,20″ | chaque ingrédient physique a un gain mesuré ; la prédiction est 3 fois moins précise que l'ajustement |
| Ajustement 2004-2007 seul, prédiction 2008-2021 | 4,2″ | même chaîne, 14 ans de moins | une erreur qui grandit avec l'horizon, comme attendu |

**Pourquoi 1,08″ et pas 0,36″ ?** Trois raisons. Ce sont des hypothèses, cohérentes avec nos autres mesures :
1. On extrapole de un à cinq mois au-delà des données : l'erreur d'état se propage.
2. Cet ajustement n'a pas de terme Yarkovsky. Sur la fin d'arc, l'ajouter fait passer l'erreur de 0,437″ à 0,306″ (`results/yarkovsky_fin_arc.json`).
3. Les erreurs des télescopes ne sont pas du bruit blanc. La station 217 est décalée de +1,39″ sur 122 mesures de 2021 (`docs/eda.md`).

**Ce qu'on questionne.** Aucun seuil n'avait été écrit avant ce test : c'est une mesure, pas une validation. Ensuite, les mesures au sol d'Apophis s'arrêtent le 20/05/2021, donc on ne prédit rien après cette date.

## 3. L'effet Yarkovsky d'Apophis

| Mesure | Notre résultat | Comparé à | Lecture |
| --- | --- | --- | --- |
| A2, optique seule | −2,75·10⁻¹⁴ UA/j² | JPL : −2,902·10⁻¹⁴ (avec radar) | 5 % d'écart |
| Incertitude, erreurs supposées indépendantes | 7,3·10⁻¹⁶ (signal à 38 σ) | — | ne tient pas : voir plus bas |
| Incertitude, erreurs groupées par station et par nuit | 2,59·10⁻¹⁵ (signal à 10,6 σ) | écart au JPL : 0,6 σ | détection nette, compatible avec le JPL |
| Effet sur 2029 | sans Yarkovsky : 38 131,6 km ; avec : 38 027,5 km | JPL : 38 011,5 km | sans ce terme, on serait à 120 km du JPL |

**Pourquoi l'incertitude est-elle 3,55 fois plus grande ?** Les mesures d'un même télescope, une même nuit, partagent une erreur commune. Sur les résidus d'Apophis, cette erreur commune vaut environ 0,29″, autant que la dispersion à l'intérieur d'une nuit (0,27″). Avec des nuits de 7,5 mesures en moyenne, et jusqu'à 179, compter chaque mesure comme indépendante surestime fortement l'information.

**Pourquoi 5 % d'écart au JPL ?** Le JPL ajoute le radar, le débiaisage des catalogues d'étoiles et une pondération par station ; nous n'avons rien de tout cela. Nos variantes de traitement déplacent la distance de 2029 d'au plus 6 km :
- A2 du JPL imposé : −5,7 km ;
- pondération par station : 0 km ;
- catalogues recentrés : +5,3 km.

Ces écarts restent sous l'incertitude.

**Ce qu'on questionne.**
- Le terme a été ajouté après avoir vu l'écart au JPL (D-12) : c'est un chemin de recherche choisi en voyant les données.
- La validation croisée préenregistrée (cacher une apparition entière) est réfutée. Avec deux apparitions seulement, A2 n'est pas identifiable : +4,7, −16,7, puis −10,3·10⁻¹⁴.
- Le test sur la fin d'arc va dans le bon sens, mais sa fenêtre coïncide avec une dérive vue par l'EDA, que tout terme en t² absorberait.

Le statut reste donc « mesuré », avec un appui faible.

## 4. Apophis le 13 avril 2029

| Notre prédiction scellée | Incertitude | JPL | Écart |
| --- | --- | --- | --- |
| 38 027,5 km du centre de la Terre | 3,9 km en σ formel ; ≈ 20,7 km avec erreurs groupées | 38 011,5 km | 16 km, soit 0,8 σ robuste |

**Lecture.** L'écart n'est pas significatif. Le passage à 3,5 rayons de capture et la vitesse v∞ = 5,841 km/s sont identiques au JPL (plan b d'Öpik). Le juge sera la mesure de 2029, pas le JPL : la prédiction est scellée (tag `sceau-apophis-2029`).

## 5. Corps neuf, sur vérité connue (bancs synthétiques)

| Version | Région à 50 % | Région à 95 % | Critère | Verdict |
| --- | --- | --- | --- | --- |
| Itération 3 | 65,3 % | 88,8 % | [40 ; 60] et [88 ; 99] | réfuté |
| Itération 4 | 40,8 % | 93,9 % | idem | passé, d'une seule cible |
| Itération 5, banc avec biais | 50,0 % | 95,9 % | idem | passé |

**Pourquoi l'itération 3 échoue.** Elle estimait le bruit des mesures sur la grille grossière, loin du vrai minimum. Le χ² minimal y allait de 20 à 5·10¹¹, et le σ estimé jusqu'à 146 391″ pour un vrai bruit de 0,5″. Les régions devenaient trop larges : 65 % de vérités dans le « cœur à 50 % ». L'itération 4 estime σ sur la grille la plus fine et zoome jusqu'à 30 nœuds effectifs.

**Ce qu'on questionne.** Ces bancs ne ressemblent pas au ciel réel :
- vérités trop proches (0,04 UA contre 0,23 dans la réalité) ;
- bruit blanc ;
- même modèle de forces que la méthode.

L'itération 5 simule exactement le biais qu'elle suppose. Ces portes vérifient la cohérence interne, pas la réalité.

## 6. Corps neuf, à l'aveugle sur le vrai ciel

Deux tirages de 20 géocroiseurs, jamais vus, avec critères scellés avant le calcul.

| Strate | Fenêtre | O1, itération 4 | O1, itération 5 rejouée | O1-bis, itération 5 |
| --- | --- | --- | --- | --- |
| 24 h, région à 95 % | J+1/2 | 75 % | 75 % | **92,3 %** |
| 24 h, région à 95 % | J+30/60 | 71,4 % | 71,4 % | **91,7 %** |
| 24 h, région à 50 % | J+1/2 | 50 % | 50 % | 69,2 % |
| 24 h, rayon médian à 95 % | J+1/2 | 0,3′ | 0,3′ | 0,7′ |
| 3 h, région à 50 % | J+1/2 | 36,4 % | 45,5 % | 68,8 % |
| 3 h, région à 50 % | J+30/60 | 7,7 % | 7,7 % | 15,4 % |
| 3 h, rayon médian à 95 % | J+30/60 | 7 542′ | 7 503′ | 6 262′ |
| Verdict | — | 24 h réfuté ; 3 h non corroboré | analyse secondaire | réfuté aux deux strates |

Sources : `results/aveugle_O1_resultats.json`, `results/aveugle_O1_retro_iter5.json`, `results/aveugle_O1bis_resultats.json`, verdicts dans `registry/`.

**Pourquoi O1 échoue à 24 h.** L'échec tient à 2 objets sur 9 (2025 UV et 2025 VH1). Pour eux, la distance est juste, mais la vitesse radiale ρ̇ est fausse d'environ 3 σ, dans la direction la moins contrainte par une nuit. Les régions font alors 0,3′ de rayon : assez fines pour que la moindre erreur de modèle les fasse rater.

**Pourquoi O1-bis tient à 95 % : la méthode ou le tirage ?** Le tirage. Rejouée sur les objets d'O1, l'itération 5 donne exactement les mêmes 75 % et 71,4 % que l'itération 4. Sur ces objets, modéliser les biais de station ne change donc rien. Les objets d'O1-bis donnent des régions deux fois plus larges (0,7′ contre 0,3′) : ils sont plus faciles à couvrir. On ne peut pas créditer l'itération 5 de l'amélioration.

**Pourquoi le cœur à 50 % est trop large à 24 h dans O1-bis (69 %).** Une piste : le terme systématique de l'itération 5 élargit les régions là où il n'y a peut-être pas de biais. Mais avec 13 cibles, l'intervalle va de 46 à 92 % et recoupe le critère : le signal est faible.

**Pourquoi 3 h échoue de la même façon sur les deux tirages.** C'est le résultat le plus solide : 7,7 % puis 15,4 % au lieu de 50 % à un mois. Une nuit de 3 h, vue le plus souvent depuis une seule station (10 objets sur 15 dans O1, 12 sur 16 dans O1-bis), ne fixe pas la distance. Le nuage de positions possibles devient une banane longue de plusieurs dizaines de degrés en un mois. Son cœur, mesuré par notre score, est trop étroit, et la région à 95 % couvre plus de 100° de ciel : elle ne dit plus rien.

**Ce qu'on questionne.**
- **Puissance.** 7 à 16 cibles par fenêtre ; les intervalles font ± 20 à 30 points ; aucune correction pour les tests multiples. Pire : notre règle rejetterait une méthode parfaite dans 84 à 96 % des cas (M15, [problematique.md](problematique.md) §3).
- **Notre score de couverture a un angle mort.** Sur un nuage allongé 100 fois plus long que large, il affiche 93 % pour une région en réalité 10 fois trop étroite dans le petit axe (`results/audit_rang.log`). Toutes ces couvertures sont donc des maxima.
- **Sélection.** Notre univers ne contient que des objets qui ont été retrouvés après leur découverte. Les cas les plus difficiles en sont absents.
- **Vérité imparfaite.** Pour 2025 VH1, l'arc de vérification lui-même s'ajuste mal (rms 3″).

## 7. Notre prédiction contre la méthode naïve

| Strate | Erreur médiane de notre centre | Erreur du grand cercle | Notre centre meilleur dans |
| --- | --- | --- | --- |
| 24 h (O1) | 0,64′ | 18,6′ | 100 % des cibles |
| 24 h (O1-bis) | 0,8′ | 39,2′ | 97,7 % |
| 3 h (O1) | 156,9′ | 34,9′ | 24 % |
| 3 h (O1-bis) | 213,5′ | 47,1′ | 21,6 % |

**Pourquoi la méthode naïve gagne à 3 h.** Le nuage de positions possibles est courbé. Son centre de gravité tombe à l'intérieur de la courbe, là où l'objet ne peut pas être, alors que le grand cercle suit la direction du mouvement observé. À 24 h, la courbure est mesurée et notre centre gagne presque toujours. Leçon : à 3 h, il faut publier la région, pas un point.

## 8. Mathématiques

L'équation de Lagrange, au cœur de la méthode de Gauss, a pour groupe de Galois S₈, y compris pour la famille de coefficients qui sort de la géométrie réelle (`docs/preuves/E6.md`, relue deux fois). Aucune formule par radicaux ne donne donc la distance à partir d'une nuit. On ne s'en sert pas pour affirmer « il faut des régions » : cette conclusion vient des tests à l'aveugle, pas de l'algèbre.

## 9. Ce que ces résultats ne disent pas

- Rien n'est « validé ». Il faudrait deux corroborations prospectives, une réplication et un tiers.
- On n'évalue ni les comètes, ni la probabilité d'impact, ni l'apport du radar.
- La seule prédiction vraiment hors d'atteinte de nos réglages est celle de 2029 ; elle sera jugée en 2029.

## 10. Ce qui trancherait

1. Un score de couverture qui voit l'allongement des nuages (Mahalanobis local), puis les tests rejoués : tâches T31 et T42.
2. Un banc synthétique qui ressemble au ciel réel : distances, biais mesurés, valeurs aberrantes (T41).
3. Au moins 100 objets à l'aveugle, avec une graine par cas (T32, T44).
4. Un modèle qui traite la direction faible ρ̇ à 24 h, par exemple avec des queues épaisses (T45).
