# Tournoi des algorithmes de la chaîne image

Chaque étape de la chaîne image a été confiée à plusieurs candidats, jugés sur les mêmes cas. Les ablations retirent
un seul facteur à la fois, pour mesurer ce qu'il apporte. Script : `pipeline/39_tournoi_images.py`. Données :
`results/tournoi_images.json`.

**Où.** Sur le champ de développement seulement : ZTF 520, CCD 11, quadrant 4, trois poses de décembre 2025, 6 astéroïdes
connus par pose. Les quadrants de test (`registry/prereg_test_images_2026-12-09.json`) ne servent à aucune comparaison.
Y choisir une variante après avoir vu leurs résultats ferait du test un second développement.

**Étiquettes.** Pour la détection et la calibration, ce sont les étoiles Gaia DR3 propagées à la date de la pose : des
milliers par image. Pour la justesse finale, c'est la position JPL Horizons des astéroïdes connus, au milieu de la pose.

Les trois valeurs de chaque cellule sont celles des trois poses : zg du 19/12, zg du 21/12, zr du 21/12.

## A. Détection

| Candidat | Complétude des étoiles G 19-20 | Fausses détections par pose (image inversée) | Astéroïdes trouvés |
|---|---|---|---|
| SEP, noyau 3 × 3, 5 σ (réglage par défaut) | 7 %, 2 %, 34 % | 3, 8, 7 | 5/6, 4/6, 6/6 |
| SEP, noyau 3 × 3, 3 σ | 24 %, 9 %, 79 % | 3, 8, 7 | 6/6 partout |
| SEP, noyau de la PSF, 5 σ | 5 %, 2 %, 27 % | 3, 6, 6 | 4/6, 3/6, 6/6 |
| **Filtre adapté, maxima locaux, 4,5 σ (retenu)** | **74 %, 52 %, 97 %** | **16, 15, 13** | **6/6 partout** |
| Filtre adapté, maxima locaux, 3,5 σ | 86 %, 67 %, 97 % | 755, 616, 504 | 6/6 partout |
| Catalogue livré par ZTF (base) | 71 %, 49 %, 96 % | non mesurable | 6/6 partout |

**Pourquoi le filtre adapté gagne.** Il convolue l'image par la PSF et divise par l'écart type du bruit filtré. Chaque
pixel porte alors un vrai rapport signal sur bruit pour une source ponctuelle, ce qui fait de ce filtre le détecteur
linéaire optimal sur bruit blanc. SEP seuille pixel par pixel puis exige 5 pixels connexes au-dessus du seuil. Une
source faible n'a pas 5 pixels au-dessus de 5 σ, même si elle est nettement détectable dans son ensemble.

**Pourquoi 4,5 σ et pas 3,5 σ.** Le seuil a été fixé sans regarder les astéroïdes. Le bruit est symétrique et une
source ne l'est pas, donc les détections sur l'image inversée comptent directement les fausses. Passer de 4,5 à 3,5 σ
gagne 12 à 15 points de complétude, mais multiplie les fausses détections par 40.

## B. Centroïde (mêmes positions de départ, même calibration de degré 3)

| Candidat | Erreur médiane, étoiles tenues à l'écart (″) | Erreur médiane, astéroïdes contre JPL (″) |
|---|---|---|
| Pixel le plus brillant (naïf) | 0,41 ; 0,41 ; 0,40 | 0,319 |
| Barycentre 5 × 5 | 0,081 ; 0,099 ; 0,067 | 0,073 |
| **Fenêtré gaussien, sep.winpos (retenu)** | **0,049 ; 0,055 ; 0,033** | **0,038** |
| Ajustement gaussien 2D | 0,050 ; 0,056 ; 0,032 | 0,038 |

**Pourquoi.** Le barycentre pèse autant les pixels de bord, qui sont bruités, que ceux du cœur : son erreur est deux
fois plus grande. Le fenêtré et l'ajustement gaussien pondèrent par la forme de la PSF et font jeu égal. On garde le
fenêtré : même justesse, environ 20 fois moins de calcul, et aucun échec de convergence possible.

## C. Calibration astrométrique (pixels → ciel)

| Candidat | Erreur médiane, étoiles tenues à l'écart (″) | Erreur médiane, astéroïdes contre JPL (″) |
|---|---|---|
| WCS livré par ZTF (base) | 0,116 ; 0,118 ; 0,117 | 0,123 |
| Polynôme de degré 1 | 0,103 ; 0,113 ; 0,099 | 0,126 |
| Polynôme de degré 2 | 0,050 ; 0,058 ; 0,038 | 0,043 |
| **Polynôme de degré 3 (retenu)** | **0,049 ; 0,055 ; 0,033** | **0,038** |
| Polynôme de degré 4 | 0,049 ; 0,055 ; 0,034 | 0,044 |
| Polynôme de degré 5 | 0,051 ; 0,055 ; 0,034 | 0,044 |
| Degré 3 **sans** propager les mouvements propres (ablation) | 0,112 ; 0,120 ; 0,093 | 0,094 |
| Degré 3 avec les seules étoiles G < 16,5 (ablation) | 0,048 ; 0,055 ; 0,032 | 0,063 |

**Pourquoi le degré 3.** Le degré 1 (affine) ne suit pas la distorsion optique : il vaut à peine le WCS livré. Du
degré 2 au degré 5, l'erreur sur les étoiles tenues à l'écart ne bouge presque plus. Le degré 3 est le meilleur sur
les astéroïdes. La validation croisée, elle, désigne les degrés 3, 4 et 5 selon la pose, car sa courbe est plate au-delà de 2 : le degré 3 est un choix de simplicité justifié par les astéroïdes, pas une sortie de la validation croisée.

**Le facteur qui pèse le plus : les mouvements propres.** Gaia DR3 donne les positions à l'époque 2016,0. Sans les
propager à décembre 2025, soit environ 10 ans de mouvement propre, l'erreur est multipliée par 2,5 (0,094″ contre
0,038″). C'est la plus grosse part de notre gain sur le catalogue ZTF.

**Moins d'étoiles, moins juste sur les astéroïdes.** Avec les seules étoiles brillantes, l'erreur sur les étoiles
reste la même mais monte de 0,038 à 0,063″ sur les astéroïdes. Les étoiles brillantes ne couvrent pas tout le champ,
et la calibration se dégrade loin d'elles.

## Ce que le tournoi ne dit pas encore

- Il porte sur un seul champ de développement. Le test sur 8 quadrants-nuits jamais vus dira si la chaîne retenue tient.
- La complétude et la justesse sont mesurées sur des sources ponctuelles. Les objets rapides qui laissent une traînée
  demanderaient un autre centroïde : à faire avec l'injection de traînées synthétiques.
