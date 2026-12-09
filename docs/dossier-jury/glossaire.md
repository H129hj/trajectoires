# Glossaire par thèmes

129 termes, 9 thèmes, dans l’ordre où un débutant les rencontre.

## Le ciel et ses mesures

Où l’on regarde, et avec quelles unités d’angle et de distance.

### ascension droite (α)

**En bref :** L’équivalent de la longitude, pour un point du ciel.

C’est une des deux coordonnées qui repèrent un astre dans le ciel. Elle va d’est en ouest et se compte ici en degrés, de 0 à 360.

*Image :* La longitude : elle dit de combien on est tourné autour de l’axe, pas à quelle hauteur.

*Précisément :* Angle mesuré le long de l’équateur céleste depuis le point vernal, noté α ou RA ; 0°–360° (ou 0 h–24 h).

*Dans le projet :* Axe horizontal du graphique « Le ciel de l’objet » (chapitre 2).

### degré (°)

**En bref :** L’unité d’angle usuelle : un tour complet fait 360°.

Un angle se mesure en degrés : un tour complet vaut 360°, un angle droit 90°. Pour le ciel, c’est une grande unité : la Lune fait seulement 0,5°.

*Image :* La Lune pleine ≈ 0,5° ; un poing tendu à bout de bras ≈ 10°.

*Précisément :* 1° = 60′ = 3 600″ = π/180 rad.

*Dans le projet :* L’ascension droite et la déclinaison sont données en degrés ; le champ de ZTF est de l’ordre du degré.

### distance (ρ) (ρ)

**En bref :** La distance entre la Terre et l’astéroïde, en UA.

La lettre grecque rho (ρ) sert ici à écrire la distance entre nous et l’astéroïde. C’est précisément ce qu’une seule nuit ne permet pas de connaître.

*Image :* On voit une luciole dans la nuit : on sait dans quelle direction elle est, pas si elle est à 1 m ou à 100 m.

*Précisément :* Distance topocentrique ou géocentrique selon le contexte ; ici ρ > 0, tracée en échelle logarithmique.

*Dans le projet :* Axe horizontal du plan distance/vitesse (chapitre 3), souvent incertain d’un facteur de l’ordre de quelques unités.

### déclinaison (δ)

**En bref :** L’équivalent de la latitude, pour un point du ciel.

L’autre coordonnée du ciel : elle dit à quelle hauteur est l’astre, du sud (négatif) au nord (positif), en degrés.

*Image :* La latitude : 0° à l’équateur, 90° au pôle.

*Précisément :* Angle entre la direction de l’astre et le plan de l’équateur céleste, de −90° à +90° ; noté δ ou Dec.

*Dans le projet :* Axe vertical du graphique du ciel au chapitre 2.

### gravitation

**En bref :** La force qui attire les masses entre elles.

Le Soleil attire les astéroïdes, qui tombent en permanence vers lui tout en filant de côté : c’est ce qui les fait tourner.

*Image :* Une pierre attachée à une ficelle qu’on fait tourner.

*Précisément :* Force newtonienne F = G m₁m₂/r², corrigée en relativité générale pour les calculs de précision.

*Dans le projet :* Elle est le moteur physique de l’orbite que le labo ajuste ; la page ne détaille pas les corrections utilisées.

### minute d’arc (′)

**En bref :** Un angle : 1/60 de degré, soit 60 secondes d’arc.

C’est l’étage au-dessus de la seconde d’arc. 60 secondes d’arc font une minute d’arc, et 60 minutes d’arc font un degré.

*Image :* La Lune pleine fait environ 30′ de large : un angle que tout le monde peut voir.

*Précisément :* 1′ = 60″ = 1/60°.

*Dans le projet :* Sert à écrire les grandes erreurs de prédiction : 117″ pour Quintenmatsijs, soit environ 1,95′.

### position sur le ciel

**En bref :** Deux angles qui repèrent un point sur la voûte céleste.

On ne sait pas d’emblée à quelle distance est un astre ; on sait seulement dans quelle direction il est. Cette direction se donne par deux nombres, comme une adresse sur une sphère.

*Image :* Comme la latitude et la longitude donnent un point sur Terre sans dire l’altitude.

*Précisément :* Coordonnées sphériques équatoriales (α, δ) sur la sphère céleste, sans composante radiale.

*Dans le projet :* Chaque mesure d’astéroïde du labo est un triplet (temps, ascension droite, déclinaison).

### seconde d’arc (″)

**En bref :** Un angle minuscule : 1/3 600 de degré.

Pour mesurer une position dans le ciel, on utilise des angles. La seconde d’arc est le plus petit pas qu’on utilise ici : il en faut 3 600 pour faire un degré. Plus l’erreur en secondes d’arc est petite, plus la position est précise.

*Image :* Une pièce de 2 cm vue à environ 4,1 km sous-tend 1″ (0,02 m ÷ (π/648 000) = 4 125 m).

*Précisément :* Unité d’angle plane : 1″ = 1/3 600° = π/648 000 rad ≈ 4,85 µrad.

*Dans le projet :* Presque toutes les erreurs du labo sont en ″ : notre position 0,0869″ contre 0,1764″ pour ZTF (champs jamais vus).

### Soleil

**En bref :** L’étoile autour de laquelle tournent les astéroïdes.

Le Soleil concentre presque toute la masse du système solaire. Sa gravité commande la trajectoire des astéroïdes.

*Image :* Le centre d’un manège autour duquel tout tourne.

*Précisément :* Étoile de type G2V, 99,86 % de la masse du système solaire ; dominante dans le problème des N corps.

*Dans le projet :* La page parle d’orbites « autour du Soleil » sans détailler le modèle de force utilisé : non précisé dans la page.

### temps de lumière

**En bref :** Le délai que met la lumière de l’astre pour nous parvenir.

La lumière n’arrive pas instantanément : un astéroïde à 1 UA est vu tel qu’il était il y a environ 8 minutes. Un calcul exact doit en tenir compte.

*Image :* L’éclair puis le tonnerre : ce qu’on voit est déjà passé.

*Précisément :* τ = ρ/c ; 1 UA ≈ 499 s. Correction d’aberration planétaire en astrométrie.

*Dans le projet :* Non mentionné dans la page : non prouvé que la chaîne l’applique ici.

### unité astronomique (UA)

**En bref :** La distance Terre–Soleil : environ 150 millions de km.

Dans le système solaire, les kilomètres donnent des nombres énormes. On compte donc en UA : 1 UA est la distance moyenne entre la Terre et le Soleil. La lumière met environ 8 minutes à la parcourir.

*Image :* Si la Terre est à 1 pas du Soleil, Jupiter est à 5 pas.

*Précisément :* 1 UA = 149 597 870,7 km exactement (définition de l’UAI, 2012).

*Dans le projet :* La distance ρ de l’astéroïde se compte en UA et sa vitesse radiale en UA par jour.

### vitesse radiale (ρ̇) (ρ̇)

**En bref :** La vitesse à laquelle l’astéroïde s’éloigne ou s’approche de nous.

Positive, l’astéroïde s’éloigne ; négative, il s’approche. C’est la seconde inconnue qu’une nuit ne détermine pas, avec la distance.

*Image :* Un train qui s’éloigne de vous sur une voie rectiligne : sa vitesse radiale est positive.

*Précisément :* ρ̇ = dρ/dt, composante de la vitesse relative le long de la ligne de visée ; en UA/jour.

*Dans le projet :* Axe vertical du plan du chapitre 3.

## Les objets et le mouvement

Ce qu’est un astéroïde et ce qui gouverne sa trajectoire.

### astéroïde

**En bref :** Un petit corps rocheux qui tourne autour du Soleil.

Un astéroïde est un caillou de l’espace, de quelques mètres à des centaines de kilomètres. On ne le voit que comme un point lumineux qui bouge d’une nuit à l’autre sur le fond d’étoiles.

*Image :* Une bille lancée sur une piste immense : tant qu’on voit où elle est, on peut prédire où elle sera.

*Précisément :* Petit corps du système solaire, sans activité cométaire, de taille < ~1000 km.

*Dans le projet :* Le projet prédit la position de 179 objets (cellules de la loi : 1 839) et suit 10 astéroïdes jusqu’à la prédiction.

### ceinture principale

**En bref :** La zone entre Mars et Jupiter où vivent la plupart des astéroïdes.

La grande majorité des astéroïdes connus tournent dans une zone située entre Mars et Jupiter, à environ 2 à 3,5 UA du Soleil.

*Image :* Une autoroute à trois voies où roulent presque tous les cailloux.

*Précisément :* Population d’astéroïdes de demi-grand axe a ≈ 2,1–3,3 UA, de faible inclinaison.

*Dans le projet :* La page ne dit pas quelle part des 10 objets tirés au sort y appartient : non vérifié.

### DE440

**En bref :** Le modèle de positions des planètes publié par le JPL.

Pour calculer l’attraction des planètes sur un astéroïde, il faut savoir où sont les planètes. DE440 est une table très précise de leurs positions.

*Image :* L’horaire officiel des planètes.

*Précisément :* Éphéméride planétaire du JPL (Park et al., 2021), ajustée sur les mesures radar, laser et sondes.

*Dans le projet :* La page ne cite pas DE440 : on ne peut pas affirmer ici que la chaîne l’utilise (non prouvé dans la page).

### effet Yarkovsky

**En bref :** Une très faible poussée due à la chaleur qui s’échappe de l’astéroïde.

Un astéroïde chauffé par le Soleil réémet sa chaleur de façon inégale, ce qui le pousse très légèrement. Sur des années, cela change sa trajectoire.

*Image :* Une fusée minuscule, dont la poussée est faible mais jamais coupée.

*Précisément :* Force non gravitationnelle due à la réémission thermique anisotrope ; elle fait dériver le demi-grand axe sur des années (valeurs dépendantes de l’objet).

*Dans le projet :* Absent de la page : les prédictions de 70 jours au plus ne s’en préoccupent a priori pas ; non vérifié.

### ellipse

**En bref :** Un ovale : la forme de la plupart des orbites.

Autour du Soleil, un astéroïde ne trace pas un cercle parfait mais un ovale allongé : une ellipse. Plus elle est allongée, plus l’orbite est excentrique.

*Image :* Un cercle écrasé comme un ballon de rugby vu de dessus.

*Précisément :* Conique de foyer le Soleil, d’excentricité 0 ≤ e < 1 (1ʳᵉ loi de Kepler).

*Dans le projet :* Non montrée graphiquement dans la page ; l’orbite n’est utilisée que par ses prédictions.

### géocroiseur

**En bref :** Un astéroïde dont l’orbite passe près de celle de la Terre.

Certains astéroïdes s’approchent de la Terre : on les appelle géocroiseurs. Prédire leur trajectoire a un intérêt de surveillance.

*Image :* Un piéton qui traverse parfois la voie où roule votre voiture.

*Précisément :* NEO : périhélie q < 1,3 UA.

*Dans le projet :* La page ne dit pas si un des objets est un géocroiseur ; la motivation générale du projet reste la prédiction.

### JPL Horizons

**En bref :** Le service de la NASA qui calcule la position exacte d’un astre.

On entre un astéroïde et une date, Horizons donne sa position calculée. Nous l’utilisons comme vérité de référence.

*Image :* Un GPS du ciel.

*Précisément :* Service d’éphémérides en ligne du Jet Propulsion Laboratory ; non indépendant d’observations qu’il intègre.

*Dans le projet :* Toutes les erreurs de position sont des écarts à Horizons, ce qui suppose que sa précision est bien supérieure à nos erreurs.

### mécanique céleste

**En bref :** La branche de la physique qui calcule le mouvement des astres.

C’est l’art de prédire où seront planètes et astéroïdes, en appliquant les lois de la gravitation.

*Image :* Le livre de règles d’un jeu où les planètes sont les pions.

*Précisément :* Application de la mécanique newtonienne et relativiste aux corps célestes.

*Dans le projet :* Arrière-plan du chapitre 4 ; la page ne cite pas de référence.

### orbite

**En bref :** La trajectoire d’un astéroïde autour du Soleil.

Une orbite est le chemin parcouru autour du Soleil. Six nombres suffisent à la décrire complètement : si on les connaît, on peut calculer où sera l’astéroïde à n’importe quelle date.

*Image :* Une piste de course ovale : on connaît la forme et la vitesse, donc la position du coureur à chaque instant.

*Précisément :* Solution du problème des deux (ou N) corps, décrite par six éléments (ou un vecteur d’état position-vitesse à une date).

*Dans le projet :* Le cœur du chapitre 4 : « Avec toutes les nuits, l’orbite colle aux mesures à… près ».

### problème des N corps

**En bref :** Calculer le mouvement de plusieurs masses qui s’attirent.

Le Soleil et les planètes tirent tous sur l’astéroïde. Il n’existe pas de formule simple : on avance pas à pas avec un ordinateur.

*Image :* Prédire une partie de billard où chaque boule attire toutes les autres.

*Précisément :* Intégration numérique des équations du mouvement de N masses en interaction gravitationnelle ; pas de solution fermée pour N ≥ 3.

*Dans le projet :* Non détaillé dans la page : le propagateur et les perturbations utilisés ne sont pas décrits.

### éléments orbitaux

**En bref :** Les six nombres qui décrivent complètement une orbite.

Pour fixer une orbite il faut dire sa taille, son allongement, son inclinaison, sa rotation et où en est l’astéroïde. Ce sont les six éléments orbitaux.

*Image :* Six réglages d’un rail de train : longueur, courbure, inclinaison, orientation, point de départ…

*Précisément :* a, e, i, Ω, ω et M (ou équivalent) ; ou, de façon équivalente, un vecteur 6D position-vitesse.

*Dans le projet :* Ce sont ces six inconnues que le calcul d’ajustement (chapitre 4) corrige à chaque itération.

### éphéméride

**En bref :** Un tableau des positions d’un astre à des dates données.

Une éphéméride donne la position calculée d’un astre jour après jour. JPL Horizons en fournit : nous la prenons comme « vérité » pour juger nos prédictions.

*Image :* L’horaire d’un train : il dit où sera le train à chaque heure.

*Précisément :* Table de coordonnées d’un corps en fonction du temps, issue d’une intégration numérique ajustée sur les observations.

*Dans le projet :* Les « erreurs » du labo sont des écarts à l’éphéméride JPL Horizons.

## Les mesures et les observatoires

Qui mesure, avec quoi, et ce qu’on jette avant de calculer.

### arc d’observation

**En bref :** La durée couverte par les mesures, de la première à la dernière.

Un arc court donne une orbite peu précise ; un arc long la resserre. C’est le facteur n°1 de la précision.

*Image :* Plus on a vu la balle voler longtemps, mieux on prédit où elle tombe.

*Précisément :* Intervalle temporel entre première et dernière observation utilisée dans l’ajustement.

*Dans le projet :* Axe horizontal de la loi de précision (chapitre 5).

### fenêtre de la première nuit

**En bref :** Combien d’heures de la première nuit on utilise.

On peut calculer avec les 3 premières heures ou avec 24 h de mesures. Plus on a de temps, mieux on connaît la distance.

*Image :* Regarder un coureur 3 minutes ou 30 minutes pour estimer sa vitesse.

*Précisément :* Troncature de l’arc initial à une durée T₀ (0,125 j ou 1 j).

*Dans le projet :* Boutons 3 h / 24 h du chapitre 3.

### mesure

**En bref :** Une position relevée à un instant donné.

Une mesure est un triplet : à tel instant, l’astéroïde était à tel endroit du ciel.

*Image :* Un point marqué sur une carte avec l’heure.

*Précisément :* Observation astrométrique (t, α, δ) accompagnée d’une incertitude et d’un code station.

*Dans le projet :* Le chapitre 2 compte les mesures reçues et gardées pour chaque objet.

### MPC (Minor Planet Center)

**En bref :** Le centre qui rassemble toutes les positions d’astéroïdes mesurées.

Les observatoires du monde envoient leurs mesures au MPC. C’est la grande base de référence.

*Image :* Le registre central où tous les observateurs notent leurs relevés.

*Précisément :* Centre agréé par l’UAI pour collecter les observations astrométriques des petits corps.

*Dans le projet :* Référence à battre aux chapitres 6 et 7 ; pour Vaasa, l’orbite nourrie du MPC fait 13,6″ d’erreur contre 33,5″ pour nous.

### nettoyage

**En bref :** Écarter les mesures douteuses avant de calculer.

Certaines mesures sont fausses : un satellite qui passait, un doublon. On les retire avant l’orbite : mieux vaut en perdre que d’en garder une mauvaise.

*Image :* Trier les œufs avant la recette.

*Précisément :* Filtrage a priori (satellites, mobiles, mesures supprimées, quasi-doublons) ; il peut introduire un biais de sélection.

*Dans le projet :* Le chapitre 2 montre le taux d’écart ; les critères exacts ne sont pas détaillés dans la page.

### nuit d’observation

**En bref :** Une séquence de mesures prises la même nuit.

Un astéroïde est mesuré plusieurs fois par nuit ; des nuits différentes précisent l’orbite.

*Image :* Plusieurs photos prises le même soir.

*Précisément :* Groupe d’observations séparées de moins de 0,4 j (critère du code de la page).

*Dans le projet :* Le chapitre 2 compte les nuits gardées.

### observatoire

**En bref :** Un lieu équipé d’un télescope pour observer le ciel.

Un observatoire est un site, avec un code, qui envoie ses mesures de positions au MPC.

*Image :* Un poste d’observation dans une course : chacun note les passages.

*Précisément :* Station astrométrique identifiée par un code MPC à trois caractères.

*Dans le projet :* Au chapitre 2, on compte les stations d’un objet et la part de mesures de la plus active.

### quasi-doublon

**En bref :** Deux mesures presque identiques : on n’en garde qu’une.

La même observation peut arriver deux fois. Compter deux fois le même point donnerait trop de poids à cette mesure.

*Image :* Deux photocopies du même ticket de caisse.

*Précisément :* Observations de même instant et position quasi identique, dédupliquées avant l’ajustement.

*Dans le projet :* Un des motifs de rejet listés au chapitre 2.

### satellite artificiel

**En bref :** Un objet fabriqué qui peut passer dans l’image, à ne pas confondre.

Un satellite traverse parfois le champ et ressemble à un astéroïde. Mesure à rejeter.

*Image :* Un avion qui passe devant la photo d’une étoile filante.

*Précisément :* Contamination par objets en orbite terrestre, filtrée par leur mouvement apparent rapide.

*Dans le projet :* Un motif de rejet du chapitre 2.

### station

**En bref :** Un observatoire qui envoie ses mesures au MPC, avec un code.

Une station est identifiée par un code. Au chapitre 2, on voit combien de mesures chacune a fournies.

*Image :* Un guichet parmi d’autres, chacun avec son numéro.

*Précisément :* Code d’observatoire MPC, associé à des biais et incertitudes propres.

*Dans le projet :* Le tableau du chapitre 2 donne la part de la station principale pour chaque objet.

## Les images du télescope

Du pixel à la position dans le ciel.

### calibration

**En bref :** Régler la correspondance entre pixels et position dans le ciel.

On s’appuie sur des étoiles connues pour calculer la règle qui relie les pixels au ciel.

*Image :* Caler une règle sur des repères connus.

*Précisément :* Ajustement d’une solution astrométrique polynomiale sur des étoiles de référence Gaia.

*Dans le projet :* Chapitre 8 : degré 3, erreur médiane sur étoiles tenues à l’écart ; étape « calibrer » du chapitre 6.

### centroïde

**En bref :** Le centre de la tache lumineuse d’un astre.

Un astre sur l’image est une tache floue. Le centroïde est son centre, calculé avec une précision bien inférieure à un pixel.

*Image :* Le centre de gravité d’une tache de peinture.

*Précisément :* Barycentre pondéré par l’intensité ou position du maximum d’un modèle de PSF ajusté.

*Dans le projet :* Étape « centrer » du chapitre 6.

### champ

**En bref :** Une zone du ciel couverte par une image.

Un champ « jamais vu » n’a servi ni à régler ni à choisir la méthode : c’est ce qui rend le test honnête.

*Image :* Une page d’un atlas.

*Précisément :* Région du ciel couverte par une pointée ; tenir un champ à l’écart sert d’ensemble de test.

*Dans le projet :* Les 93 paires du test viennent de champs jamais vus.

### complétude

**En bref :** La part des astres présents qu’on retrouve.

8 sur 10 retrouvés fait 80 %. Retrouver peu d’astres, c’est biaiser tout le reste.

*Image :* Compter combien d’œufs de Pâques on retrouve sur ceux cachés.

*Précisément :* Rappel (sensibilité) = vrais positifs / (vrais positifs + faux négatifs).

*Dans le projet :* 97 trouvés sur 118 éligibles : 0,822.

### détection

**En bref :** Trouver l’astre dans l’image.

Avant de mesurer, il faut repérer où sont les taches qui bougent. C’est la détection.

*Image :* Repérer des visages sur une photo de foule.

*Précisément :* Étape de segmentation et seuillage du bruit ; peut être suivie d’un test de mobilité.

*Dans le projet :* Étape 1 du chapitre 6 : 97 objets retrouvés sur 118 éligibles (rappel 82,2 %).

### filtre adapté

**En bref :** Chercher dans l’image une forme qui ressemble à une étoile floue.

Pour trouver des astres faibles, on balaie l’image avec un petit modèle de tache et on note là où ça correspond.

*Image :* Chercher une empreinte précise dans du sable.

*Précisément :* Corrélation de l’image avec la PSF ; maximise le rapport signal sur bruit pour une source ponctuelle.

*Dans le projet :* Méthode de détection comparée à SEP au chapitre 6.

### Gaia

**En bref :** Un satellite européen qui a cartographié plus d’un milliard d’étoiles.

Gaia a mesuré la position d’étoiles avec une précision énorme. Elles servent de repères pour convertir les pixels en position dans le ciel.

*Image :* Des bornes kilométriques ultra précises plantées dans le ciel.

*Précisément :* Mission ESA d’astrométrie ; catalogue de référence (DR3) du repère céleste.

*Dans le projet :* Étoiles Gaia gardées à l’écart pour mesurer l’erreur de calibration (chapitre 8).

### magnitude

**En bref :** L’échelle de luminosité d’un astre : plus grand = plus faible.

L’échelle est à l’envers : un astre de magnitude 20 est bien plus faible qu’un astre de magnitude 10. 5 magnitudes d’écart = 100 fois moins de lumière.

*Image :* Comme un classement au concours : le numéro 1 est le meilleur.

*Précisément :* m = −2,5 log₁₀(F/F₀) ; 1 mag ≈ facteur 2,512 en flux.

*Dans le projet :* Colonne V de la liste des objets (V = 17,8 pour Quintenmatsijs).

### mouvements propres

**En bref :** Le lent déplacement des étoiles d’une année à l’autre.

Les étoiles bougent un peu avec les années. Pour s’en servir comme repères précis, il faut corriger ce mouvement.

*Image :* Des bornes qui glissent de quelques millimètres par an.

*Précisément :* Dérive angulaire annuelle des étoiles, quantifiée par Gaia en mas/an.

*Dans le projet :* Entre dans le choix des étoiles de calibration.

### pixel

**En bref :** Le plus petit carré d’une image numérique.

Une image est une grille de petits carrés, chacun avec une valeur de luminosité. Un pixel de ZTF couvre un peu plus d’une seconde d’arc.

*Image :* Une case dans une mosaïque.

*Précisément :* Élément d’échantillonnage de la matrice du capteur ; ≈ 1,012″ chez ZTF.

*Dans le projet :* Les vignettes du chapitre 6 sont des grilles de pixels ; on mesure à une fraction de pixel.

### pose

**En bref :** Une image prise pendant quelques dizaines de secondes.

Le télescope ouvre l’obturateur le temps d’accumuler assez de lumière : c’est une pose.

*Image :* Une photo au long temps d’exposition.

*Précisément :* Exposition individuelle du détecteur ; ZTF utilise des poses de 30 s.

*Dans le projet :* Les vignettes et le test du chapitre 6 se comptent en poses.

### précision sous-pixel

**En bref :** Mesurer une position à moins d’un pixel près.

En regardant comment la lumière se répartit sur plusieurs pixels voisins, on estime un centre plus fin que la taille d’un pixel.

*Image :* Deviner le milieu d’une tache d’encre sur du papier quadrillé sans pouvoir la placer sur une case unique.

*Précisément :* Estimation du centroïde par ajustement de la PSF ; la précision dépend du rapport signal sur bruit.

*Dans le projet :* Notre erreur 0,0869″ vaut environ 0,09 pixel (0,0869/1,012).

### PSF

**En bref :** La forme floue que prend un point lumineux sur l’image.

Même une étoile minuscule apparaît comme une petite tache floue à cause de l’optique et de l’atmosphère.

*Image :* L’empreinte d’un tampon encreur.

*Précisément :* Point Spread Function : réponse impulsionnelle du système optique et de l’atmosphère.

*Dans le projet :* Non détaillée dans la page ; le filtre adapté en dépend.

### quadrant

**En bref :** Un quart d’image du télescope.

Le capteur de ZTF est découpé en quadrants. Chaque quadrant d’une nuit sert de champ d’essai.

*Image :* Un quart de pizza.

*Précisément :* Sous-division du CCD ; identifiée par un code (champ-CCD-quadrant) et une nuit.

*Dans le projet :* Le test du chapitre 6 couvre 8 quadrants, dont 2 en échec (erreur HTTP 408).

### S/N (rapport signal sur bruit)

**En bref :** Force du signal divisée par celle du bruit.

Plus il est grand, plus l’astre ressort nettement de l’arrière-plan.

*Image :* Entendre une conversation dans un café bruyant : plus on parle fort, plus c’est net.

*Précisément :* SNR = flux détecté / écart-type du fond.

*Dans le projet :* Détermine la précision de centrage.

### seeing

**En bref :** Le flou ajouté par l’atmosphère, en secondes d’arc.

L’air agité fait trembler les étoiles. Plus le seeing est grand, plus les taches sont étalées et plus la mesure est difficile.

*Image :* Regarder un caillou au fond d’une piscine agitée.

*Précisément :* Largeur à mi-hauteur de la PSF atmosphérique, typiquement 1″–2″.

*Dans le projet :* Un facteur d’erreur discuté au chapitre 6 ; sa valeur par pose n’est pas détaillée.

### SEP

**En bref :** Une bibliothèque de détection d’astres avec réglages par défaut.

SEP est un logiciel existant que l’on prend comme référence simple pour comparer notre méthode.

*Image :* Un outil prêt à l’emploi du commerce.

*Précisément :* Python/C : version bibliothèque de SExtractor (Barbary 2016).

*Dans le projet :* Candidat du tournoi de détection (chapitre 6).

### WCS

**En bref :** La règle livrée avec l’image pour convertir pixels en position du ciel.

Chaque image est accompagnée d’une fonction qui dit « ce pixel correspond à ce point du ciel ». C’est le WCS.

*Image :* L’échelle d’une carte.

*Précisément :* World Coordinate System : transformation pixel → coordonnées célestes (projection + distorsion).

*Dans le projet :* Calibration à reprendre en chapitre 8.

### ZTF (Zwicky Transient Facility)

**En bref :** Un télescope californien qui photographie le ciel chaque nuit.

ZTF balaie une grande partie du ciel visible à répétition. Ses images contiennent des astéroïdes que nous cherchons à mesurer nous-mêmes.

*Image :* Une caméra de surveillance qui filme toujours le même ciel.

*Précisément :* Relevé en champ large de l’observatoire Palomar ; échelle ≈ 1,012″/pixel (constante PX de la page).

*Dans le projet :* Nos 93 paires comparent notre mesure à celle du catalogue ZTF.

## Les mathématiques de l’orbite

Courbes, exposants, ajustements : les outils de calcul.

### ajustement

**En bref :** Chercher l’orbite qui colle le mieux à toutes les mesures.

On part d’une orbite approchée et on la corrige pas à pas pour réduire l’écart avec les mesures.

*Image :* Régler un instrument jusqu’à accorder toutes les notes.

*Précisément :* Moindres carrés non linéaires (type Gauss-Newton) sur six éléments orbitaux ; l’algorithme précis n’est pas détaillé dans la page.

*Dans le projet :* Chapitre 4 : le rms passe d’une valeur initiale à une valeur finale en quelques tours.

### balayage de grille

**En bref :** Quadriller les possibilités puis zoomer là où ça colle.

On teste un quadrillage de couples (distance, vitesse), on garde ceux qui expliquent les mesures, puis on zoome pas à pas.

*Image :* Chercher un trésor en quadrillant puis en resserrant la zone.

*Précisément :* Recherche exhaustive à maillage emboîté (coarse-to-fine) pondérée par la vraisemblance.

*Dans le projet :* Curseur d’étapes du chapitre 3.

### convergence

**En bref :** Quand les corrections successives n’apportent plus rien.

Un calcul converge quand on s’arrête sur une solution stable. Il peut aussi échouer.

*Image :* Une bille qui finit par se poser au fond d’une cuvette.

*Précisément :* Suite itérative dont la limite existe ; l’échec de convergence est un cas d’exclusion d’objet.

*Dans le projet :* Dans la réplication, 5 objets sur 10 échouent à converger ou à fournir assez de points.

### dex

**En bref :** Un écart sur une échelle où chaque pas multiplie par 10.

1 dex = facteur 10 ; 0,3 dex ≈ facteur 2 ; 0,43 dex ≈ facteur 2,7.

*Image :* Chaque dex est un zéro de plus dans un prix.

*Précisément :* dex = décade : écart en log₁₀ ; facteur = 10^dex.

*Dans le projet :* La loi v2 figée a un écart médian de 0,4386 dex, soit ×2,75.

### exposant

**En bref :** Le nombre en petit qui dit comment une grandeur varie.

Si l’erreur varie comme la durée puissance −1,6, un exposant négatif veut dire qu’elle diminue quand la durée augmente.

*Image :* Plus on cuit longtemps, moins c’est cru : exposant négatif.

*Précisément :* Dans une loi de puissance y = k·xᵖ, p est l’exposant ; en échelle log-log c’est la pente.

*Dans le projet :* Les coefficients de la loi v2 en chapitre 5.

### facteur

**En bref :** Un nombre par lequel on multiplie ou divise.

« Se tromper d’un facteur 3 » veut dire que la vraie valeur est entre le tiers et le triple de la valeur annoncée.

*Image :* Un prix multiplié par 3.

*Précisément :* Rapport multiplicatif entre deux grandeurs positives.

*Dans le projet :* Les écarts en dex sont d’abord traduits en facteur.

### fibre

**En bref :** L’ensemble des couples (distance, vitesse) qui expliquent aussi bien les mesures.

Une seule nuit fixe la direction mais pas la distance. Beaucoup de scénarios sont possibles : cet ensemble forme une « fibre ».

*Image :* Un fil sur lequel tous les points sont aussi bons.

*Précisément :* Variété de dégénérescence de l’orbite pour un arc court dans l’espace (ρ, ρ̇).

*Dans le projet :* Chapitre 3 : le nuage de tirages est tiré dans la fibre.

### itération

**En bref :** Un tour de calcul qui corrige un peu l’orbite.

On recommence jusqu’à ce que l’orbite ne bouge plus.

*Image :* Raboter une planche par passes successives.

*Précisément :* Pas d’un algorithme itératif ; critère d’arrêt sur le changement de rms.

*Dans le projet :* Le chapitre 4 donne le nombre de tours.

### loi de puissance

**En bref :** Relation où multiplier x multiplie y par un facteur fixe.

Si doubler la durée divise l’erreur par 3, c’est une loi de puissance.

*Image :* Un ballon qui se dégonfle de moitié à chaque minute.

*Précisément :* y = k·xᵖ ; droite en coordonnées log-log.

*Dans le projet :* Forme de la loi de précision.

### moindres carrés

**En bref :** Minimiser la somme des carrés des écarts.

On choisit les réglages qui rendent la somme des écarts au carré la plus petite possible.

*Image :* Tracer la droite qui passe le plus près possible d’un nuage de points.

*Précisément :* Estimateur du maximum de vraisemblance sous bruit gaussien ; minimise Σ r².

*Dans le projet :* Non nommé dans la page mais cohérent avec « rms » et « χ² ».

### méthode de Gauss

**En bref :** Une première estimation d’orbite à partir de trois positions.

Pour démarrer un ajustement, il faut une orbite approchée. La méthode de Gauss en donne une avec trois observations.

*Image :* Une première esquisse avant de peindre.

*Précisément :* Détermination d’orbite préliminaire de Gauss (1809) : polynôme du 8ᵉ degré en ρ, dont on cherche la racine physique.

*Dans le projet :* Davidvito : « aucune racine de Gauss ne converge ».

### polynôme

**En bref :** Une courbe lisse définie par une formule.

Degré 1 = droite, degré 2 = parabole, degré 3 = courbe en S. Plus le degré est haut, plus la courbe est souple.

*Image :* Une règle souple de dessinateur qu’on plie de plus en plus.

*Précisément :* Fonction P(x) = Σ aₖxᵏ ; degré = plus haut exposant.

*Dans le projet :* Calibration de degré 3 au chapitre 8.

### résidu

**En bref :** L’écart entre une mesure et la position de l’orbite.

Un résidu nul veut dire que la mesure tombe pile sur l’orbite.

*Image :* L’écart entre la prévision météo et le temps réel.

*Précisément :* r = observé − calculé (O−C).

*Dans le projet :* Axe vertical du graphique du chapitre 4.

### échelle logarithmique

**En bref :** Un axe où chaque graduation multiplie par un facteur fixe.

Quand les valeurs vont de 0,1 à 1 000, on ne peut pas les poser sur un axe ordinaire : l’échelle logarithmique les étale régulièrement.

*Image :* Un pas = un zéro de plus.

*Précisément :* x ↦ log₁₀ x ; les graduations 1, 10, 100… sont équidistantes.

*Dans le projet :* Axes de la distance (chapitre 3) et de la loi (chapitre 5).

## Les statistiques

Résumer, mesurer l’incertitude, comparer deux séries.

### aléatoire

**En bref :** Qui dépend du hasard.

Un résultat aléatoire change à chaque essai, sauf si on fixe la graine du générateur.

*Image :* Un dé.

*Précisément :* Variable aléatoire ; un générateur pseudo-aléatoire est déterministe donné sa graine.

*Dans le projet :* Tirages du chapitre 3, bootstrap, plis de la validation.

### biais

**En bref :** Une erreur qui tire toujours dans le même sens.

Un modèle biaisé se trompe en moyenne vers le haut ou vers le bas, pas au hasard.

*Image :* Une balance qui affiche toujours 2 kg de trop.

*Précisément :* Espérance de l’erreur ≠ 0.

*Dans le projet :* Colonne « biais » des tournois (par ex. −0,007 dex pour la loi v2 figée).

### biais de sélection

**En bref :** Quand le choix des cas favorise un résultat.

Si on garde les cas faciles, le résultat paraît trop beau.

*Image :* Ne montrer que ses bonnes photos.

*Précisément :* Distorsion due à un échantillonnage non représentatif ou à un filtrage dépendant du résultat.

*Dans le projet :* Dans la réplication, seuls 2 objets sur 10 ont pu être suivis : le tri biaise peut-être.

### bootstrap

**En bref :** Rejouer le calcul sur des tirages au hasard des mêmes données.

On retire plein de fois au hasard dans nos données (avec remise) et on regarde de combien le résultat varie.

*Image :* Piocher dans un sac en remettant la bille à chaque fois.

*Précisément :* Rééchantillonnage avec remise (Efron, 1979) pour estimer la distribution d’un estimateur.

*Dans le projet :* 2 000 rééchantillons dans le tournoi des lois ; IC95 bootstrap sur les quadrants au chapitre 6.

### distribution

**En bref :** La façon dont les valeurs possibles se répartissent.

Elle dit quelles valeurs sont fréquentes et lesquelles sont rares.

*Image :* L’histogramme des tailles dans une classe.

*Précisément :* Loi de probabilité d’une variable aléatoire.

*Dans le projet :* Le nuage de tirages est un échantillon d’une distribution sur (ρ, ρ̇).

### graine

**En bref :** Le nombre de départ qui permet de refaire un tirage au hasard.

Un ordinateur ne tire pas vraiment au hasard : il suit une recette lancée par un nombre de départ, la graine. Même graine, même résultat.

*Image :* Le numéro d’une partie dans un jeu vidéo.

*Précisément :* Seed d’un générateur pseudo-aléatoire ; garantit la reproductibilité.

*Dans le projet :* Graine = 2026 dans les tournois de lois et de validation.

### IC95 (intervalle à 95 %)

**En bref :** Une fourchette tirée d’une méthode qui contient la vraie valeur 95 fois sur 100.

C’est une fourchette calculée, pas une garantie. Plus elle est étroite, plus on est sûr.

*Image :* La marge d’erreur d’un sondage.

*Précisément :* Intervalle de confiance : couvre le paramètre vrai dans 95 % des répétitions de l’expérience.

*Dans le projet :* Réplication : rapport médian nous/MPC dans [0,51 ; 2,46] (10^−0,29 à 10^0,39) : il contient 1.

### incertitude

**En bref :** Ce dont on n’est pas sûr, chiffré.

Un résultat honnête n’est pas un nombre seul : c’est un nombre plus une idée de sa fiabilité.

*Image :* La marge d’erreur d’un sondage.

*Précisément :* Dispersion d’une estimation, exprimée en écart-type ou en intervalle.

*Dans le projet :* Fourchettes à 95 % partout dans les chapitres 5 à 8.

### moyenne

**En bref :** La somme des valeurs divisée par leur nombre.

La moyenne est tirée par les valeurs extrêmes, contrairement à la médiane.

*Image :* Un voisin très riche fait monter le revenu moyen du quartier.

*Précisément :* Estimateur du premier moment ; non robuste.

*Dans le projet :* Peu utilisée : le labo préfère la médiane, qui résiste aux cas extrêmes.

### médiane

**En bref :** La valeur du milieu : la moitié des cas fait mieux.

On range les valeurs par ordre et on prend celle du centre. Elle ne se laisse pas tirer par quelques cas extrêmes.

*Image :* Le salaire du milieu d’une file de 101 personnes.

*Précisément :* Quantile d’ordre 0,5 ; estimateur robuste de position.

*Dans le projet :* Presque tous les chiffres du labo sont des médianes (erreur 0,0869″, écart 0,4386 dex).

### nuage

**En bref :** Tous les tirages dessinés d’un coup.

Plus le nuage est étalé, plus on est incertain.

*Image :* Un essaim de points autour d’une cible.

*Précisément :* Représentation d’une distribution par un échantillon.

*Dans le projet :* Chapitre 3 : nuage sur le ciel pour chaque horizon.

### population statistique

**En bref :** L’ensemble complet que l’on voudrait étudier.

L’ensemble de tous les astéroïdes dont on voudrait parler ; on n’en voit qu’une partie.

*Image :* Tous les habitants d’un pays, dont on n’interroge que quelques-uns.

*Précisément :* Ensemble de référence d’une inférence ; la page ne la définit pas formellement.

*Dans le projet :* Non explicitée : jusqu’où les 179 objets représentent l’ensemble est non prouvé.

### puissance statistique

**En bref :** La chance de détecter un effet qui existe vraiment.

Avec trop peu de cas, on ne peut rien conclure même si une différence existe.

*Image :* Vouloir juger une pièce de monnaie avec 2 lancers.

*Précisément :* 1 − β : probabilité de rejeter H₀ quand H₁ est vraie.

*Dans le projet :* Avec 2 objets, le test de Wilcoxon n’est « non calculable » : puissance nulle.

### quantile

**En bref :** La valeur sous laquelle se trouve une part donnée des cas.

Le quantile 95 % est la valeur que 95 cas sur 100 ne dépassent pas.

*Image :* Le 95ᵉ centile du poids à la naissance.

*Précisément :* q_p tel que P(X ≤ q_p) = p ; quantiles de 5 % et 95 % pour la fourchette du chapitre 3.

*Dans le projet :* La fourchette de ρ vient des quantiles 5 % et 95 % du nuage.

### rms

**En bref :** La taille typique des écarts entre mesures et modèle.

On élève les écarts au carré, on fait la moyenne, puis la racine carrée. Plus c’est petit, mieux le modèle colle.

*Image :* L’écart moyen d’un tireur à sa cible.

*Précisément :* Racine de la moyenne des carrés : √(Σ rᵢ²/n).

*Dans le projet :* Le chapitre 4 donne le rms au fil des tours.

### tirage (possibilité)

**En bref :** Une possibilité tirée parmi celles qui expliquent bien les mesures.

Beaucoup de tirages ensemble forment un nuage qui montre l’incertitude.

*Image :* Plusieurs essais de lancer de dé.

*Précisément :* Échantillon d’une distribution a posteriori ou de vraisemblance.

*Dans le projet :* 500 tirages sur le nuage du chapitre 3.

### tirage au sort

**En bref :** Choisir au hasard, sans que personne n’oriente le choix.

Si on choisit soi-même les cas, on choisit les plus faciles. Le hasard évite ce biais.

*Image :* Tirer un nom dans un chapeau.

*Précisément :* Échantillonnage aléatoire simple ; la reproductibilité exige une graine fixée.

*Dans le projet :* Les 10 objets de la réplication sont tirés au sort.

### vraisemblance

**En bref :** À quel point un scénario explique les mesures.

On donne un poids fort aux scénarios qui collent aux mesures.

*Image :* Un juge qui note chaque scénario.

*Précisément :* Vraisemblance L(θ) = p(données | θ).

*Dans le projet :* Carte de chaleur des poids de la grille (chapitre 3).

### écart-type

**En bref :** La dispersion typique des valeurs autour de leur moyenne.

Plus il est grand, plus les valeurs sont étalées.

*Image :* La largeur d’une cloche de Gauss.

*Précisément :* σ = √(E[(X−μ)²]).

*Dans le projet :* Écart-type robuste des z : 0,67 ; gonflé : 2,873.

### échantillon

**En bref :** Un petit groupe tiré d’un ensemble plus grand.

On ne peut pas tout observer. On étudie un échantillon et on espère qu’il représente l’ensemble.

*Image :* Goûter une cuillère de soupe.

*Précisément :* Sous-ensemble de la population ; sa représentativité dépend du tirage.

*Dans le projet :* 10 astéroïdes tirés au sort pour la réplication ; 2 seulement exploitables.

### σ (sigma) (σ)

**En bref :** L’unité du bruit typique.

Un signal à 4,5 σ dépasse 4,5 fois le bruit.

*Image :* L’épaisseur du trait d’un crayon.

*Précisément :* Écart-type.

*Dans le projet :* Seuil de détection ; écart-type robuste z = 0,67.

### χ²

**En bref :** Une mesure de l’écart entre modèle et mesures, pondérée par le bruit.

Plus il est petit, mieux le modèle colle.

*Image :* Une note sévère qui tient compte de l’incertitude de chaque mesure.

*Précisément :* χ² = Σ (rᵢ/σᵢ)².

*Dans le projet :* Utilisé pour juger la grille du chapitre 3.

## Les tests et la prédiction

Comment on juge honnêtement une prédiction du futur.

### apprentissage automatique

**En bref :** Faire apprendre à un programme à partir d’exemples.

Au lieu d’écrire la formule, on laisse le programme la déduire de beaucoup de cas.

*Image :* Apprendre à reconnaître un chien en voyant mille photos.

*Précisément :* Machine learning : estimation de fonctions à partir de données.

*Dans le projet :* Gradient boosting et régression sont des méthodes d’apprentissage.

### arbre de décision

**En bref :** Une suite de questions oui/non qui mène à une prédiction.

Chaque nœud pose une question sur une variable. Le chemin aboutit à une valeur.

*Image :* Le jeu « 20 questions ».

*Précisément :* Partition récursive de l’espace des variables ; prédiction constante par feuille.

*Dans le projet :* Brique du gradient boosting.

### cellule

**En bref :** Un cas de test : un objet et un horizon.

On compare l’erreur annoncée à l’erreur réelle pour chaque cellule.

*Image :* Une case d’un tableur.

*Précisément :* Couple (objet, origine/horizon) dans la validation.

*Dans le projet :* 1 839 cellules, 179 objets.

### ensemble de test

**En bref :** Les données gardées à part pour juger.

Elles ne servent ni à régler ni à choisir : on les ouvre une fois.

*Image :* L’examen final.

*Précisément :* Jeu de données held-out.

*Dans le projet :* Champs « jamais vus » du chapitre 6.

### extrapolation

**En bref :** Prolonger une tendance au-delà de ce qu’on a observé.

Prédire plus loin que ce que les données couvrent est risqué.

*Image :* Prolonger la courbe d’un enfant à 40 ans.

*Précisément :* Estimation hors du domaine des données d’apprentissage.

*Dans le projet :* Schéma « extrapolation en durée » : apprendre ≤ 2 j, juger ≥ 4 j.

### fuite

**En bref :** Le test révèle au modèle ce qu’il ne devrait pas savoir.

Le résultat paraît alors meilleur qu’il ne l’est.

*Image :* L’élève qui a vu le corrigé.

*Précisément :* Data leakage : dépendance entre ensemble d’apprentissage et de test.

*Dans le projet :* Le gradient boosting passe de 0,3552 dex (croisée naïve) à 0,4414 dex (dans le temps) : il perd un facteur ×1,22.

### gradient boosting

**En bref :** Beaucoup de petits arbres de décision qui se corrigent.

Puissant, mais il ne prolonge pas une tendance au-delà de ce qu’il a vu.

*Image :* Une équipe où chacun corrige l’erreur du précédent.

*Précisément :* Algorithme d’ensemble d’arbres (Friedman, 2001) ; ici max_iter=300, learning_rate=0,05, max_leaf_nodes=15, min_samples_leaf=20.

*Dans le projet :* Meilleur en croisée naïve (0,3552 dex), 0,4414 dans le temps.

### grand cercle

**En bref :** Prolonger le trajet déjà observé sur le ciel, tout droit.

C’est la méthode la plus bête possible : elle sert de point de comparaison.

*Image :* Tracer l’itinéraire d’avion sur une carte, le plus court.

*Précisément :* Ligne géodésique de la sphère ; extrapolation de mouvement apparent à vitesse constante.

*Dans le projet :* Référence simple du tournoi.

### horizon

**En bref :** Combien de temps après la dernière mesure on prédit.

« J+30 » veut dire 30 jours plus tard.

*Image :* Prévoir la météo à 2 jours ou à 10 jours.

*Précisément :* Écart temporel entre l’origine de la prédiction et la date cible.

*Dans le projet :* La loi du chapitre 5 dépend de l’horizon (jusqu’à J+70,9 pour Quintenmatsijs).

### hypothèse nulle (H₀)

**En bref :** « Aucune différence » : l’hypothèse qu’on cherche à réfuter.

On suppose d’abord qu’il n’y a rien, puis on regarde si les données la rendent invraisemblable.

*Image :* Présomption d’innocence.

*Précisément :* Hypothèse H₀ testée contre une alternative H₁.

*Dans le projet :* H1 : « nos pixels prédisent mieux que le MPC » : non concluante.

### interpolation

**En bref :** Estimer entre des points connus, sans sortir de leur plage.

À l’inverse de l’extrapolation, on reste dans ce que les données couvrent. C’est plus sûr.

*Image :* Deviner la température à 14 h entre une mesure à 13 h et une à 15 h.

*Précisément :* Estimation à l’intérieur de l’enveloppe convexe des données d’apprentissage.

*Dans le projet :* La validation croisée naïve teste surtout de l’interpolation : cellules proches de celles vues.

### loi de précision

**En bref :** Formule qui annonce l’erreur selon durée observée et horizon.

Elle répond à : « combien va-t-on se tromper ? » avant de calculer l’orbite.

*Image :* Une notice qui dit « jusqu’à 3 m d’écart à 10 m de distance ».

*Précisément :* Loi de puissance : e = f(durée, horizon), calibrée sur 1 839 cellules.

*Dans le projet :* v2 figée : médiane 0,4386 dex = ×2,75 ; juste à ×2 près dans 35,8 % des cas.

### modèle

**En bref :** Une formule ou un programme qui imite un phénomène.

Un modèle prend des chiffres (durée observée, horizon) et en tire une prédiction (taille de l’erreur).

*Image :* Une maquette qui reproduit un pont en petit.

*Précisément :* Fonction paramétrée f(x ; θ) ; ici modèles paramétriques ou non paramétriques.

*Dans le projet :* Sept modèles comparés au chapitre 8.

### modèle nul

**En bref :** Le modèle le plus bête : il répond toujours la valeur typique.

Un modèle utile doit au moins le battre.

*Image :* Toujours parier sur la couleur la plus fréquente.

*Précisément :* Baseline sans information : médiane par horizon.

*Dans le projet :* Écart 1,193 dex contre 0,4386 pour la loi v2 figée.

### p-valeur (p)

**En bref :** Probabilité d’un résultat aussi extrême si seul le hasard agissait.

Une p-valeur faible dit : ce résultat serait surprenant sans effet réel. Elle ne dit pas que l’effet est grand.

*Image :* Obtenir 9 piles sur 10 : le hasard seul le permet rarement.

*Précisément :* P(statistique ≥ observée | H₀).

*Dans le projet :* Non calculable avec 2 objets.

### paramètre

**En bref :** Un réglage du modèle fixé par les données.

La formule a des boutons de réglage ; l’ajustement trouve la bonne position des boutons.

*Image :* Les curseurs d’une table de mixage.

*Précisément :* Constante θ estimée d’après les données.

*Dans le projet :* Coefficients de la loi v2 réajustée : [0,4064 ; −1,6271 ; 1,5633 ; −0,3979].

### plancher

**En bref :** La valeur sous laquelle l’erreur ne descend jamais.

Même en observant très longtemps, il reste une erreur minimale.

*Image :* Le bruit de fond qu’on ne peut pas éteindre.

*Précisément :* Terme constant additif dans la loi, dû au bruit de mesure et aux perturbations.

*Dans le projet :* Terme f dans la loi du chapitre 5.

### prédiction

**En bref :** Annoncer la position future d’un astre, avec son erreur.

Une fois l’orbite calculée, on la prolonge dans le temps pour dire où sera l’astéroïde. On compare ensuite à la position réelle.

*Image :* Prévoir où une balle va retomber.

*Précisément :* Propagation de l’état orbital à une date ultérieure ; erreur = écart angulaire à la référence.

*Dans le projet :* Chapitre 7 : erreurs de 117″ (Quintenmatsijs) et 33,5″ (Vaasa) à plusieurs dizaines de jours.

### rang de la vérité

**En bref :** Où tombe la vraie position par rapport au nuage.

0 au centre, 1 au bord de la région, plus de 1 en dehors.

*Image :* Le tir par rapport au centre d’une cible.

*Précisément :* Distance de Mahalanobis normalisée ou rang radial.

*Dans le projet :* Rang 0,66 sur l’exemple du chapitre 3.

### régression

**En bref :** Trouver une formule qui relie une grandeur à d’autres.

À partir de points, on cherche la courbe qui les approche et qu’on pourra réutiliser pour prédire.

*Image :* Tracer la droite qui passe au plus près d’un nuage de points.

*Précisément :* Estimation d’une espérance conditionnelle E[y | x] ; ici linéaire ou par arbres.

*Dans le projet :* La « régression linéaire complète » (0,4607 dex) est un candidat du tournoi.

### seuil

**En bref :** Un nombre au-delà duquel on décide.

Au-delà de 4,5σ on garde ; en dessous on jette.

*Image :* La note de passage.

*Précisément :* Valeur critique d’une règle de décision.

*Dans le projet :* Seuil de détection à 4,5 σ.

### test de Wilcoxon

**En bref :** Dit si une différence entre deux séries peut venir du hasard.

Compare des paires sans supposer de forme particulière.

*Image :* Comparer deux élèves sur dix devoirs.

*Précisément :* Test des rangs signés, apparié, non paramétrique.

*Dans le projet :* Non calculable sur 2 objets (p = absent).

### tournoi (de modèles)

**En bref :** Mettre plusieurs méthodes en concurrence sur les mêmes données.

On garde celle qui gagne, selon des règles écrites avant.

*Image :* Un championnat.

*Précisément :* Comparaison de candidats sous un protocole fixe.

*Dans le projet :* Tournoi des lois (7 modèles, 1 839 cellules) et tournoi de détection.

### validation croisée

**En bref :** Cacher une part des données, apprendre sur le reste, tester dessus.

On recommence en changeant la partie cachée. Piège : si les morceaux se ressemblent, le test est trop facile.

*Image :* Réviser sur certains chapitres et passer l’examen sur les autres.

*Précisément :* k-fold CV ; ici 10 plis, par cellules ou par objets.

*Dans le projet :* Chapitre 8 : « naïve », « par objet », puis des schémas temporels.

### validation dans le temps

**En bref :** Apprendre sur le passé, juger sur le futur.

Il n’y a que cette façon honnête de juger une prédiction.

*Image :* Prévoir le résultat d’un match avant qu’il ait lieu.

*Précisément :* Évaluation prospective (forward chaining).

*Dans le projet :* « Machine à remonter le temps » et « temps à rebours » du chapitre 8.

### vérité (référence)

**En bref :** La valeur « juste » à laquelle on compare nos résultats.

Pour dire qu’une mesure est bonne, il faut une référence. Ici c’est la position calculée par JPL Horizons.

*Image :* Le corrigé d’un exercice.

*Précisément :* Ground truth ; ici une éphéméride, elle-même un modèle, donc pas une vérité absolue.

*Dans le projet :* Les erreurs sont des écarts à Horizons ; son incertitude n’est pas chiffrée dans la page.

## La rigueur scientifique

Écrire d’avance, sceller, refaire : ce qui rend un résultat crédible.

### exploratoire

**En bref :** Non scellé : on cherche, on ne conclut pas.

Une analyse exploratoire peut donner des idées mais pas de preuve.

*Image :* Un brouillon.

*Précisément :* Analyse post hoc sans hypothèse fixée d’avance.

*Dans le projet :* Tournoi des lois et cross : « exploratoire, non scellé ».

### hypothèse (H1 à H4)

**En bref :** Une affirmation écrite d’avance que le test confirme ou réfute.

Ex. « nos positions sont plus justes que ZTF ».

*Image :* Un pari annoncé avant le match.

*Précisément :* Hypothèses préenregistrées H1–H4.

*Dans le projet :* Chapitre 6 : H1, H3, H4 réfutées, H2 tenue ; réplication : H1 non concluante, H2 tenue.

### limites

**En bref :** Ce que le résultat ne prouve pas.

Un résultat honnête dit où il s’arrête.

*Image :* Le « sous réserve » d’un contrat.

*Précisément :* Validité interne/externe.

*Dans le projet :* Le chapitre 7 : « Ce n’est pas concluant ».

### préenregistrement

**En bref :** Écrire et dater la règle de réussite avant de voir le résultat.

Pour ne pas pouvoir la changer après coup.

*Image :* Annoncer son pari avant de lancer le dé.

*Précisément :* Registered report : hypothèses et critères déposés avant analyse.

*Dans le projet :* Fichier registry/prereg_2026-12-09.json dans le dépôt ; la page n’affiche pas le sceau.

### reproductibilité

**En bref :** Pouvoir refaire le calcul et trouver le même résultat.

Il faut le code, les données, la graine et la version exacte.

*Image :* Une recette qui marche chez chacun.

*Précisément :* Reproductibilité computationnelle : mêmes entrées, même sortie.

*Dans le projet :* Le code est dans le dépôt ; la page ne donne pas la commande à rejouer : manque.

### réplication

**En bref :** Refaire l’expérience sur d’autres objets pour voir si ça tient.

C’est la vraie épreuve du résultat.

*Image :* Un second laboratoire qui refait la même manip.

*Précisément :* Réplication indépendante sur un échantillon distinct.

*Dans le projet :* 10 objets tirés au sort : 2 suivis.

### sceau SHA-256

**En bref :** Une empreinte numérique qui prouve qu’un fichier n’a pas changé.

Si on modifie un seul caractère, l’empreinte change complètement.

*Image :* Un scellé de cire sur une enveloppe.

*Précisément :* Hachage cryptographique SHA-256 (256 bits).

*Dans le projet :* Fichiers scellés dans registry/ ; non affiché dans la page.

## L’informatique du projet

Les outils et formats que le projet utilise, expliqués sans jargon.

### algorithme

**En bref :** Une recette précise, étape par étape.

Un ordinateur suit un algorithme : il applique les mêmes étapes sur n’importe quelles données.

*Image :* Une recette de cuisine.

*Précisément :* Suite finie d’opérations élémentaires définissant un calcul.

*Dans le projet :* La page nomme peu ses algorithmes : un manque identifié.

### code

**En bref :** Les instructions écrites pour l’ordinateur.

Le code lit les données et calcule les résultats.

*Image :* La partition d’un morceau.

*Précisément :* Source d’un programme.

*Dans le projet :* Pipeline du projet.

### fichier de données

**En bref :** Un fichier qui contient les résultats affichés.

Chaque graphique cite son fichier source.

*Image :* Le carnet de notes du labo.

*Précisément :* Artefact de sortie du pipeline.

*Dans le projet :* labo.json, tournoi_lois.json, etc.

### git

**En bref :** Un outil qui garde l’historique de tout changement du code.

On peut revenir à n’importe quelle version.

*Image :* Un cahier où chaque modification est datée.

*Précisément :* Système de contrôle de version distribué.

*Dans le projet :* Le dépôt du projet.

### JSON

**En bref :** Un format de fichier texte pour ranger des données.

Les résultats de la page sont stockés dans des fichiers .json lus par le navigateur.

*Image :* Un tableau Excel écrit en texte brut.

*Précisément :* JavaScript Object Notation (RFC 8259).

*Dans le projet :* 9 fichiers JSON alimentent la page.

### pipeline

**En bref :** Une chaîne d’étapes automatiques.

Chaque étape produit un fichier pour la suivante.

*Image :* Une chaîne de montage.

*Précisément :* Enchaînement de traitements.

*Dans le projet :* Images → positions → orbite → prédiction.

### tag git

**En bref :** Une étiquette qui fige une version précise du code.

Elle permet de retrouver exactement le code utilisé.

*Image :* Une photo datée d’une version.

*Précisément :* Référence nommée vers un commit.

*Dans le projet :* Non cité dans la page.
