# Problématisation élargie : tout le spectre de notre question

Écrit le 09/12/2026 par le relais VPS de la session dev-7f, à la demande « problématiser au maximum, élargir la zone de portée de ce qu'on fait avec les données qu'on utilise ». Complète [problematique.md](problematique.md) (qui découpe surtout le cas « une seule nuit ») et [rapport.md](rapport.md). Chaque chiffre nouveau vient de `results/exploratoire_loi_echelle.json` (script `pipeline/exploratoire/loi_rapport_echelle.py`). **Ces chiffres sont exploratoires.** Ils sont calculés sur les 60 objets d'apprentissage seulement, sans critère écrit d'avance. Aucun objet de test n'est lu.

> **Dans quelle mesure peut-on prédire avec précision la trajectoire future d'un astéroïde à partir de données brutes d'observation astronomique ?**

## 1. Le fil qui relie tout le spectre : une loi d'échelle à une seule variable

La loi v1 scellée donne b = −1,472 pour la durée observée et c = +1,466 pour l'horizon : ils sont presque opposés. Or si b = −c, l'erreur ne dépend que du **rapport horizon / durée observée (H/L)**. On l'a testé sur les données d'apprentissage :

| Modèle (validation croisée, un objet entier retiré à la fois) | Facteur d'erreur médian | Part des points à un facteur 2 près |
| --- | --- | --- |
| nul : l'horizon seul | × 16,1 | 11 % |
| v1 libre (4 paramètres) | × 2,77 | 35 % |
| **rapport seul : erreur ≈ 2,9″ × (H/L)^1,48** (2 paramètres) | **× 2,75** | **35 %** |
| rapport + nombre de stations + nombre de mesures + méthode | × 2,71 | 38 % |

- b + c = −0,03, avec un intervalle à 95 % de [−0,17 ; +0,13] (bootstrap par objet) : il contient 0. L'exposant k vaut 1,48, intervalle [1,41 ; 1,54].
- Les stations et le nombre de mesures n'ajoutent presque rien une fois le rapport connu (× 2,75 → × 2,71).
- 70 % de la dispersion restante est **interne à un objet** (d'un horizon à l'autre), 30 % seulement **entre objets**.

**Pourquoi c'est une question, et pas seulement un résultat.** Un exposant entre 1 et 2 a un sens physique. Une durée L mesure la vitesse avec une erreur d'environ σ/L, ce qui donne une erreur en (H/L)¹. Elle mesure l'accélération avec une erreur d'environ σ/L², ce qui donne (H/L)². Notre k = 1,48 dirait qu'on est entre les deux régimes. C'est une hypothèse à tester, pas un fait.

**Contrôle grossier : la loi, apprise sur des arcs de 3 h à 32 jours, appliquée à nos autres résultats** (calcul à la main, ordres de grandeur) :

| Cas (rapport.md) | H/L | Loi | Mesuré | Lecture |
| --- | --- | --- | --- | --- |
| 1 nuit de 24 h → 1-2 jours | ≈ 1,5 | ≈ 5″ | 3 à 11″ | concorde |
| Apophis 2004-2007 → 2008-2021 | ≈ 3 | ≈ 15″ | 4,2″ | facteur 3,5 : dans la dispersion |
| Apophis 2004-2020 → 2021 | ≈ 0,015 | 0,006″ | 1,08″ | **plancher** : le bruit des télescopes (≈ 0,4″, loi v2) domine |
| 1 nuit de 24 h → 1 mois | ≈ 30 | ≈ 7′ | 20 à 43′ | la loi sous-estime d'un facteur 3 à 6 |
| 1 nuit de 3 h → 1 mois | ≈ 240 | ≈ 2,7° | 16 à 32° | **rupture** : la loi sous-estime d'un facteur 6 à 12 |
| Apophis après 2029 | (rencontre) | — | σ × 3 260 entre 2028 et 2030 (M18) | **chaos** : aucune loi en H/L ne tient |

Les résidus par classe de rapport le confirment sur l'apprentissage : la droite est courbée (+0,9 dex sous H/L = 0,1, −0,2 vers H/L = 1 à 10, +0,2 vers 100 à 1 000, −0,2 au-delà, où l'erreur sature à la taille du ciel).

**La problématique devient : la précision est-elle une fonction d'échelle universelle de H/L, et où sont les frontières de ses régimes ?** Ces régimes sont le plancher du bruit, le régime en loi de puissance, la rupture des arcs très courts (la « banane »), le plafond du ciel et le chaos des rencontres proches. Cette forme couvre d'un seul trait Apophis et les corps neufs, qui étaient jusqu'ici deux études séparées.

## 2. Démonter chaque mot de la question

| Mot | Ce qu'on a supposé | Ce qu'il peut vouloir dire d'autre | Question réfutable nouvelle |
| --- | --- | --- | --- |
| **prédire** | une position sur le ciel | une distance de rencontre (2029), une probabilité d'impact, un « où pointer le télescope » | P1. La loi en H/L tient-elle aussi pour l'erreur en km (3D) et pas seulement en ″ ? |
| **avec précision** | erreur du point | (a) erreur du point ; (b) honnêteté de l'incertitude annoncée ; (c) utilité, c'est-à-dire tenir dans un champ de télescope ; (d) décision : alerte juste ou fausse | P2. L'incertitude annoncée suit-elle la même loi que l'erreur réelle ? (le test d'honnêteté prévu, `registry/prereg_honnetete_2026-12-09.json`, en est la version préenregistrée) |
| **la trajectoire future** | jusqu'à 1-2 mois, ou 8 ans pour Apophis | jusqu'à un horizon de prévisibilité, comme en météo ; au-delà d'une rencontre, plus rien | P3. Existe-t-il un horizon de Lyapunov mesurable par objet, à partir des rencontres planétaires de son orbite ? |
| **un astéroïde** | géocroiseurs suivis au moins 31 jours, automne 2025 | aussi les objets perdus après une nuit, les Atira, les objets ceinture principale, les comètes (forces non gravitationnelles) | P4. Le préfacteur 2,9″ dépend-il de la classe orbitale ou de la distance à la Terre à la découverte ? |
| **données brutes** | lignes OBS80 du MPC, σ = 0,5″ partout | déjà réduites : catalogue d'étoiles, station, mode CCD/CMOS, empilement. Le « brut » a des couches | P5. Combien de la dispersion de 0,75 dex s'explique par la qualité des mesures (catalogue, station, ADES `rmsra`) plutôt que par la géométrie ? |
| **dans quelle mesure** | un oui/non par strate | une **courbe** : précision obtenue en fonction des données disponibles | P6. Inverser la loi : quelle durée d'observation faut-il pour une précision voulue à un horizon donné ? |

## 3. Élargir la portée avec les données qu'on a déjà

Ces pistes n'ont besoin d'aucune donnée nouvelle, ou de données déjà décrites dans `problematique.md` §6.

1. **Un outil de planification de suivi** (P6). La loi inversée donne L = H × (ε / 2,9″)^(−1/1,48). Exemple exploratoire : pour retrouver un objet à 1′ près dans 30 jours, il faudrait environ **4 jours** d'arc. Cela répond à une vraie question des observateurs : quand puis-je arrêter de suivre cet objet ? À valider sur le test, puis à comparer aux pratiques NEOCP.
2. **Unifier Apophis et les corps neufs** sur une seule figure (log erreur contre log H/L), en plaçant les points d'Apophis (1,08″ ; 4,2″) et ceux d'O1 et O1-bis. Le plancher et la rupture se verraient d'un coup d'œil. C'est la meilleure figure de synthèse du projet.
3. **Mesurer le plancher par station**. La v2 trouve un plancher de 0,42″. Si on le mesure station par station, c'est un classement de la qualité des observatoires, tiré de nos données (lien avec A4 et A5).
4. **Le terme d'objet (30 % de la variance)**. Corréler la moyenne des résidus de chaque objet à ce qu'on sait sans regarder le futur : distance à la découverte, vitesse angulaire, élongation solaire, classe orbitale (dans `neo_recents.json`). Si un de ces facteurs l'explique, on peut prédire **quels objets seront difficiles** dès la première nuit.
5. **Les échecs comme données**. Exemple : un ajustement qui ne converge pas (rms de plusieurs centaines de milliers de ″, vu dans le journal du test sur 2025 UF10). Compter et typer ces échecs dit où la chaîne sort de son domaine. C'est une réponse à « dans quelle mesure » : la part des cas où l'on ne peut rien dire.
6. **Le concurrent professionnel**. JPL Scout, sur les mêmes nuits (déjà listé dans `problematique.md` §6), dirait si notre rupture à 3 h vient de notre méthode ou de l'information elle-même.

## 4. Ce que cette analyse ne prouve pas

- **Tout est exploratoire et vu sur l'apprentissage.** Le rapport seul a été choisi après avoir vu b ≈ −c. Pour devenir un résultat, il faut l'écrire d'avance et le juger sur des objets nouveaux. Les 20 objets de test sont déjà promis aux lois v1 et v2. Il faut donc un **troisième lot**, ou un préenregistrement explicite avant la lecture des résultats du test.
- La « part à un facteur 2 » (35 %) porte sur des points isolés. Le critère C1 scellé porte sur des **médianes par cellule**, qui sont bien moins dispersées. Les deux chiffres ne se comparent pas.
- Les contrôles du §1 sur Apophis et O1 sont des ordres de grandeur, calculés à la main. Ils n'utilisent pas la même définition d'arc ni d'horizon.
- Les points d'un même objet ne sont pas indépendants. Les intervalles viennent d'un bootstrap par objet, mais 60 objets restent peu.
