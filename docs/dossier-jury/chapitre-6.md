# Chapitre 6 : Nos mesures sur les images

31 fiches. Écrites et vérifiées contre le code par un agent en lecture seule, fusionnées par l’orchestratrice. Les corrections faites après coup sont dans [ecarts.md](ecarts.md), qui fait foi.

### Chapitre 6 : « Peut-on mesurer la position d’un astéroïde dans les pixels mieux que le catalogue livré par le télescope ? » (réponse, « À retenir »)

*en-tête du chapitre (question, réponse, À retenir)* · identifiant `ch6-reponse`

**En une phrase.** On a mesuré nous-mêmes la position d’astéroïdes connus sur des photos du ciel que la chaîne n’avait jamais vues : l’erreur médiane est de 0,087″ pour nous contre 0,176″ pour le catalogue du télescope, soit 2,0 fois mieux, mais 3 des 4 hypothèses annoncées à l’avance sont réfutées.

**Ce qui est calculé.** Pour chaque astéroïde connu visible sur une photo, on compare la position que nous mesurons, et celle du catalogue livré par ZTF, à la position calculée par le service JPL Horizons. L’écart est une distance angulaire en secondes d’arc (″). On prend la médiane de ces écarts, puis le rapport erreur ZTF / erreur nous. La phrase de la page traduit 0,087″ en pièce de 2 cm vue à 47 km.

**Formule.**

`rapport = erreur_médiane_ZTF / erreur_médiane_nous = 0,1764″ / 0,0869″ ≈ 2,03 ; distance_pièce = 4 125,3 m / erreur(″)`

| Symbole | Sens |
|---|---|
| erreur_médiane_nous | médiane, sur les astéroïdes que nous trouvons sans ambiguïté (96 positions), de la distance entre notre position et celle d’Horizons |
| erreur_médiane_ZTF | même médiane pour le catalogue ZTF, sur les 93 paires où les deux chaînes ont trouvé l’astéroïde sans ambiguïté |
| 4 125,3 m | distance à laquelle une pièce de 2 cm sous-tend 1″ : 0,02 m / (π/648 000) |
| ″ | seconde d’arc : 1/3 600 de degré ; la Lune fait environ 1 800″ de large |

**Pas à pas, avec nos valeurs.**

1. Les données : 14 poses de 6 quadrants-nuits jamais vus (2 quadrants sur 8 ont échoué au téléchargement, voir la fiche du tableau). 118 couples (objet connu × pose) sont dans le cadre, 51 astéroïdes distincts.
2. Nous trouvons 97 des 118 ; un seul est ambigu (une autre source à moins de 3″) : 96 positions servent à la médiane. Médiane = 0,0869″ (verdict, results/test_images_verdict.json).
3. Le catalogue ZTF et nous avons tous deux trouvé sans ambiguïté 93 objets-poses : sur ces paires, médiane ZTF = 0,1764″ (et la nôtre, sur les mêmes paires, 0,0836″, recalculé).
4. Rapport : 0,1764 / 0,0869 = 2,030 → la page écrit « 2,0 fois plus justes ». Sur les seules paires : 0,1764 / 0,0836 = 2,11.
5. Traduction pour le grand public : 4 125,3 / 0,0869 = 47 472 m, soit « comme une pièce de 2 cm vue à 47 km ». Pour ZTF : 4 125,3 / 0,1764 = 23 386 m (23 km).
6. « 3 hypothèses sur 4 réfutées » : le code compte les hypothèses dont le texte contient « réfut » : H1, H3 et H4 (voir les fiches H1 à H4). H2 (mieux que ZTF) est tenue.

**Algorithme : Erreur médiane contre une vérité externe, comparaison appariée à une base.** On ne juge pas notre chaîne avec elle-même. On compare ses positions à une vérité calculée par un autre service (JPL Horizons) et à une base à battre (le catalogue ZTF). La médiane résume l’écart typique sans se laisser tirer par quelques valeurs extrêmes.

*Pourquoi lui :* La médiane est robuste. Sur la calibration du champ de développement, l’erreur quadratique moyenne (RMS) de la pose du 19/12 est de 0,106″ alors que la médiane est de 0,049″ : quelques étoiles très écartées doublent le RMS (results/images_essai1.json, validation_croisee). Une moyenne serait dominée par les queues.

| Alternative | Résultat | Pourquoi écartée |
|---|---|---|
| Moyenne ou RMS des écarts | RMS 0,106″ contre médiane 0,049″ sur la pose du 19/12 (développement) | non robuste aux valeurs extrêmes (voir H4 : un seul objet, 2000 CA86, fait passer l’écart type de 0,89 à 2,87) |
| Erreur en pixels | 0,0869″ = 0,086 pixel (1 pixel = 1,012″) | la seconde d’arc est l’unité commune aux deux chaînes et à Horizons ; le pixel est donné en contexte sur la page |

*Référence :* Pas de référence unique : une médiane et un test d’hypothèses préenregistré. Pour la robustesse de la médiane : Rousseeuw et Croux, « Alternatives to the median absolute deviation », JASA 88 (424), 1993.

**Données.** source : Images ZTF (IRSA), vérité JPL Horizons, liste d’objets SkyBoT (IMCCE), étoiles Gaia DR3 (ESA). Fichier lu par la page : labo_images_test.json (résumé) ; calculs dans results/test_images.json. ; combien : 6 quadrants-nuits, 14 poses, 118 couples objet-pose, 51 astéroïdes distincts (numérotés). ; periode : Nuits du 29/01/2026 au 26/02/2026 pour les 6 quadrants gardés (fenêtre de tirage : JD 2461010 à 2461100, soit décembre 2025 à février 2026). ; nettoyage : Cadre : l’astéroïde doit être à plus de 20 pixels du bord (pipeline/35:67). Ambigu : une seconde source à moins de 3″ (35:78) ; ces cas sont écartés de la médiane et du test de Wilcoxon. Seuls les objets de magnitude V < 19,5 sont tirés.

**Preuve.**

- code : `src/trajectoires/images.py:201-221 — detecter : détection par filtre adapté et centroïdes fenêtrés`
- code : `src/trajectoires/images.py:129-144 — ajuste_calibration, applique : régression pixels → plan tangent`
- code : `pipeline/35_essai_images.py:49-85 — mesure d’une pose : détection, calibration, vérité Horizons, appariement à 4″`
- code : `pipeline/37_verdict_images.py:17-50 — médiane, paires, Wilcoxon, hypothèses H1 à H4, bootstrap`
- code : `/Users/hugob/Dev/artifacts-pages/laboratoire/index.html:1410-1431 — chImages : rapport, échelle « pièce de 2 cm » (l. 293-297), comptage des hypothèses réfutées`
- test : `tests/test_registre.py::test_empreinte[verdict_test_images_2026-12-09.json] — le verdict scellé n’a pas bougé (sha256)`
- test : `tests/test_gel.py::test_fichier_scelle[src/trajectoires/images.py] — le module de la chaîne est identique à celui du préenregistrement (4080d1ed…)`
- test : `Aucun test unitaire ne vérifie les calculs numériques de images.py (plan tangent, appariement, calibration) : non prouvé par test, prouvé par rejeu du verdict.`
- sceau : registry/prereg_test_images_2026-12-09.json (tag prereg-test-images, commit a44951c, 09/12/2026 16:16:52 +0100) puis registry/verdict_test_images_2026-12-09.json (tag verdict-test-images, commit 50d9c73, 16:42:36).
- rejouer : `PYTHONPATH=src .venv/bin/python pipeline/37_verdict_images.py (rejoue le verdict en quelques secondes depuis results/test_images.json ; la sortie a le sha256 17ef2610…a55a9, identique à celui du registre). Refaire tout : make images (≈ 700 Mo d’images ZTF).`
- résultat : `results/test_images_verdict.json ; results/labo_images_test.json ; registry/verdict_test_images_2026-12-09.json`

**Hypothèses.**

- La position calculée par Horizons est assez juste pour servir de vérité : SkyBoT annonce une incertitude d’éphéméride de 0,007″ en médiane et 0,013″ au maximum pour les 51 objets (relevé dans les caches skybot_*.txt ; tous numérotés), très inférieure à 0,087″.
- Le catalogue ZTF est la bonne base à battre : c’est ce que l’utilisateur obtient sans rien faire.

**Limites.**

- Un seul télescope (ZTF), des objets de V < 19,5 seulement : la justesse près de la limite de détection n’est pas testée.
- Les 118 couples ne sont pas indépendants : 51 astéroïdes, souvent vus sur 2 ou 3 poses d’un même quadrant.
- La médiane de nos erreurs (96 positions) et celle de ZTF (93 paires) ne portent pas sur exactement les mêmes objets ; sur les mêmes 93 paires la nôtre vaut 0,0836″.
- 2 quadrants sur 8 manquent (panne réseau), et le quadrant nuageux du 10/02 fait chuter le rappel (voir H3).

**Questions du jury.**

- **Deux fois plus juste : sur quelle population exactement, et la comparaison est-elle équitable ?** Nous : médiane 0,0869″ sur 96 positions non ambiguës. ZTF : 0,1764″ sur 93 paires. Sur les mêmes 93 paires, nous faisons 0,0836″, soit un rapport de 2,11. Le rapport 2,03 de la page mélange donc deux populations proches. La conclusion ne change pas, mais la précision manque sur la page.
- **Le catalogue ZTF est-il fait pour ça ? N’avez-vous pas choisi une base faible ?** Non prouvé dans un sens ou dans l’autre. C’est le catalogue livré avec chaque pose et la base naturelle (« ce qu’on obtient gratuitement »). Il n’est pas optimisé pour l’astrométrie des astéroïdes. Notre ablation sans mouvements propres (0,094″ contre 0,038″ sur le développement) donne une valeur proche de l’erreur du WCS livré (0,123″), ce qui suggère, sans le prouver, que ZTF ne propage pas les mouvements propres des étoiles de référence.
- **Horizons n’est-il pas lui-même ajusté sur des positions ZTF ? La vérité est-elle indépendante ?** Indépendante de notre calcul, oui. Indépendante de ZTF, non vérifié : JPL ajuste ses orbites sur les positions publiées au MPC, dont celles de ZTF. Si ces nuits y étaient, la vérité serait un peu plus proche de ZTF que de nous, ce qui jouerait contre nous : notre avantage serait donc sous-estimé, pas gonflé. L’incertitude SkyBoT (0,013″ au plus) rend l’effet négligeable devant 0,087″.
- **Pourquoi publier un résultat flatteur alors que 3 hypothèses sur 4 sont réfutées ?** Les deux messages sont sur la page. Les seuils (0,08″, 90 %, plage de l’écart type) ont été écrits avant de voir les images ; le résultat dit « mieux que ZTF » (H2 tenue) mais « pas aussi bon que prévu » (H1, H3, H4).

### Sélecteur « Pose (image) affichée dans les parties du dessous » (19/12 zg, 21/12 zg, 21/12 zr) — et ce qu’est une image astronomique ZTF

*pour aller plus loin (sélecteur de pose, au-dessus des blocs « Une image vue de près » et « Trois étapes »)* · identifiant `ch6-selecteur-pose-image-astronomique`

**En une phrase.** Trois photos du même coin de ciel prises par le télescope ZTF en décembre 2025 servent à mettre la chaîne au point ; ce bouton choisit laquelle on regarde.

**Ce qui est calculé.** Rien n’est calculé : le bouton choisit l’indice de la pose dans labo_images.json et tournoi_images.json. Les 3 poses sont : 19/12/2025 filtre zg, 21/12/2025 filtre zg, 21/12/2025 filtre zr. Cette fiche explique aussi ce qu’est une image astronomique, car tout le chapitre en dépend.

**Formule.**

`1 pixel = 1,012″ ; image = 3 072 × 3 080 pixels ≈ 0,86° × 0,87° ; magnitude m : 5 magnitudes d’écart = 100 fois moins de lumière`

| Symbole | Sens |
|---|---|
| pose | une photo du télescope : ici 30 secondes pendant lesquelles l’obturateur est ouvert (EXPTIME = 30) |
| pixel | un carré du capteur ; sa valeur compte la lumière reçue. Ici un pixel couvre 1,012″ de ciel |
| seeing | flou de l’atmosphère : largeur à mi-hauteur (FWHM) d’une étoile. 2,06″ = environ 2 pixels (en-tête SEEING) |
| magnitude | échelle de brillance à l’envers : plus le nombre est grand, plus l’astre est faible. L’œil nu voit jusqu’à ≈ 6, ZTF jusqu’à ≈ 20,5 en 30 s |
| saturation | quand un pixel est plein, il ne peut plus compter la lumière : ZTF sature à 60 708 unités (SATURATE) ; au-dessus de 80 % de cette valeur, nous écartons la source |
| filtre zg, zr, zi | vert, rouge, infrarouge proche : la couleur dans laquelle la photo est prise |

**Pas à pas, avec nos valeurs.**

1. ZTF (Zwicky Transient Facility) est un télescope du mont Palomar, en Californie, qui photographie le ciel nord nuit après nuit. IRSA (NASA/IPAC Infrared Science Archive) est l’archive publique où l’on télécharge ses images sans compte, par l’adresse https://irsa.ipac.caltech.edu/ibe (images.py:23).
2. Le champ de développement : champ ZTF 520, puce (CCD) 11, quadrant 4. Un quadrant est un quart de puce : 3 072 × 3 080 pixels ; 3 072 × 1,012″ = 3 109″ = 0,86° (la pleine Lune fait 0,5°).
3. Une pose pèse environ 38 Mo (fichier sciimg.fits de 37 872 000 octets). Le fichier porte les pixels (valeurs en unités de comptage, GAIN = 6,1 électrons par unité) et un en-tête : seeing, instants d’obturateur, règle pixel → ciel (WCS).
4. Exemple réel, pose du 19/12 (zg) : fond du ciel 163 unités par pixel, bruit 6,26 unités ; le pixel le plus brillant de l’astéroïde Cindygraber vaut 786 unités, soit (786 − 163) / 6,26 = 99,6 fois le bruit sur ce seul pixel.
5. Seeing des 3 poses : 2,061″, 2,288″, 2,115″ (labo_images.json). Largeur d’une étoile en pixels : 2,061 / 1,012 = 2,04 pixels : l’image d’une étoile tient dans environ 2 à 3 pixels, d’où l’intérêt de la loupe.
6. Limite de saturation retenue : 0,8 × 60 707,8 = 48 566 unités. Sur la pose du 19/12, 195 des 3 339 pics (5,8 %) sont écartés comme saturés.

**Algorithme : Lecture des images FITS (sciimg) et de leur en-tête ; sélection des poses par requête IRSA.** Pour une position du ciel et une fenêtre de dates, on interroge IRSA, qui rend la liste des poses (champ, puce, quadrant, filtre, instant, durée, limite de magnitude, seeing). On télécharge ensuite l’image science et le catalogue de ZTF (psfcat). Chaque réponse est gardée en cache pour que le calcul se rejoue sans réseau.

*Pourquoi lui :* C’est la source la plus accessible : poses de 30 s, pixel de 1″, profondeur ≈ 20,5, accès sans compte (docs/chaine-images.md, tableau des sources). Alternatives écartées : DECam (compte requis, rarement récent), TESS (pixel de 21″, trop grossier), Rubin (réservé).

| Alternative | Résultat | Pourquoi écartée |
|---|---|---|
| TESS | pixel de 21″ | trop grossier pour mesurer à 0,05″ (docs/chaine-images.md, tableau des sources) |
| DECam (NOIRLab) | profond, champ 3 deg² | compte requis, images rarement récentes |
| Rubin DP1/DP2 | hors de portée | réservé aux titulaires de droits |

*Référence :* Bellm et al., « The Zwicky Transient Facility: System Overview, Performance, and First Results », PASP 131, 018002 (2019) ; Masci et al., « The Zwicky Transient Facility: Data Processing, Products, and Archive », PASP 131, 018003 (2019).

**Données.** source : IRSA, produits ZTF « sci » (sciimg.fits et psfcat.fits), via images.py:37-48 ; cache dans data/external/ztf/. ; combien : Développement : 3 poses du quadrant 520-11-4. Test : 18 images téléchargées pour 8 quadrants-nuits (14 mesurées, 4 dont le catalogue ZTF n’a pas pu être téléchargé : HTTP 408). ; periode : Développement : 19 et 21/12/2025. Test : 17/12/2025 au 26/02/2026. ; nettoyage : Aucun nettoyage de l’image : le fond est soustrait par sep.Background ; les pics proches du bord (10 px) et saturés sont écartés.

**Preuve.**

- code : `src/trajectoires/images.py:37-48 — poses() et fichier() : requête IRSA et nom des fichiers`
- code : `src/trajectoires/images.py:27-33 — _get : cache disque de chaque réponse`
- code : `pipeline/35_essai_images.py:15-16 — le champ et les trois poses du développement`
- code : `/Users/hugob/Dev/artifacts-pages/laboratoire/index.html:470-473 — selPose et brancherPose : le sélecteur`
- test : `tests/test_configs.py::test_config_dit_la_meme_chose_que_le_script_et_le_prereg[images_dev] — le champ, le centre et la requête de poses de la config sont ceux du script 35`
- sceau : Script 35 et images.py scellés par registry/prereg_test_images_2026-12-09.json (empreintes). La requête de poses n’est pas un résultat : non scellée en tant que telle.
- rejouer : `En-têtes : .venv/bin/python -c "from astropy.io import fits; print(fits.getheader('data/external/ztf/ztf_20251219524051_000520_zg_c11_o_q4_sciimg.fits')['SEEING'])" (valeur 2.061).`
- résultat : `data/external/ztf/ (cache) ; labo_images.json (champ « seeing », « filtre », « pose »)`

**Hypothèses.**

- Les trois poses sont représentatives de la chaîne : elles servent seulement au développement et à l’affichage pédagogique, jamais au verdict du test.
- Le bruit des pixels est à peu près gaussien et blanc après soustraction du fond : c’est ce qui rend le filtre adapté optimal (fiche du tournoi de détection).

**Limites.**

- Trois poses d’un seul quadrant, deux nuits rapprochées, deux filtres : rien n’est montré sur les mois ou sur d’autres parties du ciel.
- La 3e pose (zr) est bien plus riche en étoiles détectées (5 549 sources) que les deux autres (3 144 et 2 402) : les chiffres changent beaucoup d’une pose à l’autre, d’où le sélecteur.

**Questions du jury.**

- **Quelle est la limite de saturation et que se passe-t-il pour les étoiles saturées ?** SATURATE = 60 707,8 unités ; nous écartons les pics au-dessus de 80 % (48 566 unités, images.py:212-213). Cela retire 5,8 % des pics de la pose du 19/12. Une étoile saturée a un centre mal défini : la garder biaiserait la calibration.
- **Les images publiques de ZTF peuvent-elles changer (retraitement) et casser le rejeu ?** Possible, non mesuré. Le cache disque fige ce qui a été téléchargé et le verdict se rejoue depuis results/test_images.json (sha256 identique). Un nouveau téléchargement pourrait donner des fichiers différents si IRSA retraite les images.
- **Pourquoi appeler la seconde d’arc une unité de longueur et pas d’angle ?** C’est un angle : 1″ = 1/3 600 de degré. La « pièce vue à 4 km » de la page n’est qu’une image : une pièce de 2 cm sous-tend 1″ à 4 125 m (0,02 m / 4,848×10⁻⁶ rad).

### Erreur médiane par quadrant et par nuit

*graphique principal* · identifiant `ch6-test-graphique-quadrants`

**En une phrase.** Pour chacun des 6 coins de ciel photographiés une nuit donnée, le point bleu montre notre erreur médiane et le carré orange celle du catalogue ZTF : bleu à gauche de orange veut dire que nous sommes plus justes.

**Ce qui est calculé.** Pour chaque quadrant-nuit : médiane des distances à Horizons de tous les astéroïdes trouvés, pour nous et pour ZTF. Deux lignes verticales en pointillé donnent la médiane de l’ensemble (0,087″ pour nous, 0,176″ pour ZTF). Deux quadrants sans résultat sont signalés sous le graphique.

**Formule.**

`e(q) = médiane{ d(position mesurée, position Horizons) } sur les objets trouvés du quadrant-nuit q ; d = distance angulaire sur la sphère`

| Symbole | Sens |
|---|---|
| q | un quadrant-nuit : un quart de puce de ZTF une nuit donnée (2 ou 3 poses) |
| d | distance angulaire en ″, calculée par apparie() via la distance entre deux vecteurs unitaires (images.py:147-155) |

**Pas à pas, avec nos valeurs.**

1. Tirage : 10 longitudes écliptiques (80° à 170° par pas de 10°), 211 quadrants-nuits candidats (poses de 30 s, seeing < 3″, au moins 2 poses la même nuit), mélange à graine 20261209, on garde les 8 premiers contenant au moins 3 objets connus de V < 19,5 et un seul par champ ZTF (log results/test_images.log : « 211 candidats, 8 examinés, 8 retenus »).
2. Les 8 sont mesurés ; 2 échouent au téléchargement (HTTP 408) : 610-1-3 (17/12/2025) et 613-1-3 (05/02/2026). Reste 6 quadrants-nuits, 14 poses.
3. Quadrant 471-7-2, 29/01/2026 : 8 objets, nous 0,0786″, ZTF 0,1794″. Quadrant 568-6-4, 30/01 : nous 0,0806″, ZTF 0,1386″. Quadrant 612-3-2, 08/02 : nous 0,2034″, ZTF 0,1656″ (le seul où ZTF gagne).
4. Quadrant 567-11-2, 10/02 : nous 0,1276″, ZTF 0,1898″. Quadrant 565-14-1, 23/02 : nous 0,0898″, ZTF 0,1679″. Quadrant 469-13-1, 26/02 : nous 0,0805″, ZTF 0,2063″.
5. Sur 6 quadrants, 5 voient le point bleu à gauche du carré orange. Les médianes globales (0,0869 et 0,1764) tracées en pointillé viennent du verdict (vd.erreur_mediane_nous et _ztf), pas de la moyenne des 6 lignes.
6. Les médianes par quadrant sont calculées sur tous les objets trouvés, ambigus compris (j’ai recomputé : 0,0806 contre 0,0737 pour 568-6-4 si l’on écarte l’ambigu) ; la médiane globale du verdict, elle, écarte les ambigus.

**Algorithme : Tirage préenregistré à graine fixe, puis comparaison par quadrant-nuit.** Au lieu de choisir à la main des photos favorables, une règle écrite avant de télécharger quoi que ce soit mélange les candidats avec une graine et prend les premiers qui satisfont les critères. Chaque quadrant-nuit est ensuite un petit test à part ; on les regarde un par un.

*Pourquoi lui :* Évite le biais de sélection. L’ordre est vérifiable : le préenregistrement (16:16:52) précède la règle de verdict (16:17:38) et la première image du test sur le disque (16:17:50) ; les 3 images de développement datent de 16:03 à 16:05 (dates de fichier de data/external/ztf/).

| Alternative | Résultat | Pourquoi écartée |
|---|---|---|
| Choix manuel de champs | non fait | risque de choisir sans le vouloir des champs faciles |
| Réutiliser le champ de développement | 0,040″ contre 0,145″ (18 objets) | le champ a servi à régler la chaîne : ce serait un test sur les données d’entraînement |

*Référence :* Préenregistrement : Nosek et al., « The preregistration revolution », PNAS 115 (11), 2018.

**Données.** source : results/test_images.json (14 poses) → labo_images_test.json (quadrants) ; vérité Horizons ; liste SkyBoT. ; combien : 6 quadrants-nuits mesurés sur 8 tirés, 14 poses, 118 couples objet-pose. ; periode : 17/12/2025 au 26/02/2026 (tirage) ; 29/01 au 26/02/2026 pour les 6 mesurés. ; nettoyage : Quadrants en échec : sans résultat, non remplacés (la règle ne prévoyait pas de remplaçant).

**Preuve.**

- code : `pipeline/36_test_images.py:21-47 — tirage des quadrants-nuits (règle, graine, un champ par quadrant)`
- code : `pipeline/36_test_images.py:56-72 — mesure de chaque pose via E.mesure, exclusions et erreurs`
- code : `pipeline/37_verdict_images.py:14-15 — liste des couples objet-pose éligibles`
- code : `/Users/hugob/Dev/artifacts-pages/laboratoire/index.html:995-1006 — drawTest : dessin des rangées, lignes pointillées des médianes globales`
- test : `tests/test_configs.py::test_config_dit_la_meme_chose_que_le_script_et_le_prereg[images_test] — la règle de tirage de la config est celle du préenregistrement`
- test : `tests/test_configs.py::test_les_deux_chaines_images_parlent_du_meme_champ — le quadrant de développement est exclu du tirage`
- sceau : Préenregistrement tag prereg-test-images ; règle de tirage : champ « regle » du préenregistrement.
- rejouer : `make images (télécharge ≈ 700 Mo ; réécrit results/test_images.json). Sans réseau : PYTHONPATH=src .venv/bin/python pipeline/37_verdict_images.py`
- résultat : `results/test_images.json ; results/labo_images_test.json (non produit par un script du dépôt, voir divergences)`

**Hypothèses.**

- Une pose de 30 s d’un quadrant donné est un échantillon honnête d’une chaîne qui fonctionnerait sur tout quadrant : on suppose que le tirage couvre assez de situations (seeing, filtre, densité d’étoiles).
- Les médianes par quadrant résument l’erreur : avec 8 à 33 objets par quadrant, c’est une estimation grossière.

**Limites.**

- Tirage restreint aux longitudes 80° à 170° sur l’écliptique, hiver 2025-2026 seulement.
- Un seul quadrant (612-3-2) montre ZTF meilleur ; sur 8 objets, trois ou quatre peuvent décider. Cette médiane n’est pas significative à elle seule.
- La règle ne filtrait pas la profondeur de la nuit : un quadrant nuageux (567-11-2, limite à 16,65) est entré dans l’échantillon.

**Questions du jury.**

- **Pourquoi ne pas avoir remplacé les 2 quadrants qui ont échoué ?** La règle de tirage fixait 8 quadrants et ne prévoyait pas de remplaçant : en ajouter après avoir vu qui échoue ouvrirait une porte à la sélection. L’échec est un 408 (délai dépassé) d’IRSA, indépendant des résultats. Mais la sensibilité (rejouer ces 2 quadrants) annoncée dans le verdict n’a pas été faite : non prouvé que leur ajout ne changerait rien.
- **Le catalogue ZTF est-il jugé sur les mêmes objets que nous dans chaque quadrant ?** Pour les médianes par quadrant, ZTF est jugé sur les objets qu’il a trouvés et nous sur les nôtres (ambigus compris). Dans 567-11-2, nous trouvons 12 objets sur 33 et ZTF 14 : les deux médianes ne portent pas sur les mêmes objets. Pour le verdict global et le test de Wilcoxon, seules comptent les paires trouvées sans ambiguïté par les deux.
- **Le quadrant où ZTF gagne (612-3-2) invalide-t-il la chaîne ?** Non prouvé. La calibration y est la meilleure de tout le test (erreur de validation croisée 0,027″, 10 100 étoiles), mais 2 astéroïdes (2000 UX23, 1999 XY41) ont chacun ≈ 0,24 à 0,28″ d’erreur sur les 2 poses, et ZTF fait pareil sur UX23. L’erreur est commune aux deux chaînes : elle ne vient donc probablement pas de notre calibration, sans que la cause soit établie.
- **Les points sont-ils indépendants ?** Non : les poses d’un même quadrant-nuit partagent seeing, calibration et objets (commentaire de pipeline/37:34). D’où le bootstrap par quadrant-nuit pour les intervalles, avec seulement 6 groupes.

### Tuile « Erreur médiane, nous » (0,087″ · ZTF : 0,176″ · IC95 0,076″ à 0,111″ · chip hypothèse H1)

*tuile* · identifiant `ch6-tuile-erreur-mediane-test`

**En une phrase.** Notre écart typique à la vraie position est de 0,087″, environ 0,086 pixel : de l’ordre de la largeur d’une pièce de 2 cm vue à 47 km.

**Ce qui est calculé.** Médiane des 96 distances entre nos positions et celles d’Horizons (écartant 1 appariement ambigu et 21 astéroïdes non trouvés). La fourchette à 95 % vient d’un bootstrap : on retire au sort, 4 000 fois, 6 quadrants-nuits avec remise parmi les 6 et on recalcule la médiane ; on lit les 2,5 % et 97,5 % des 4 000 résultats.

**Formule.**

`médiane = médiane{ d_i, i = 1..96 } = 0,0869″ ; IC95 = [percentile 2,5 ; percentile 97,5] des 4 000 médianes rééchantillonnées par quadrant-nuit`

| Symbole | Sens |
|---|---|
| d_i | distance de la position mesurée n° i à celle d’Horizons, en ″ |
| bootstrap par quadrant-nuit | on tire des quadrants entiers, pas des objets isolés, car les poses d’un même quadrant sont corrélées |

**Pas à pas, avec nos valeurs.**

1. On part des 118 couples éligibles ; 97 ont une position à nous ; 1 est ambigu ; il reste 96 distances.
2. Triées, la 48e et la 49e valeurs encadrent la médiane : 0,0869″ (pipeline/37:24 et verdict).
3. Conversion : 0,0869 / 1,012 = 0,0859 pixel ; 4 125,3 / 0,0869 = 47 472 m : « comme une pièce de 2 cm vue à 47 km ».
4. Bootstrap (graine 0, 4 000 tirages de 6 groupes parmi 6) : percentile 2,5 = 0,0758″, 97,5 = 0,1111″. Le seuil de H1 (0,08″) est dans cette fourchette.
5. Pour ZTF la tuile affiche 0,1764″ (médiane sur les 93 paires) et le rapport 0,1764 / 0,0869 = 2,03.

**Algorithme : Médiane + bootstrap percentile par blocs (quadrants-nuits).** Une médiane seule ne dit pas son incertitude. Le bootstrap rejoue le calcul sur des tirages au hasard des mêmes quadrants (avec remise) et regarde la dispersion des résultats ; on tire des blocs entiers parce que les mesures d’un même bloc se ressemblent.

*Pourquoi lui :* Tirer des objets seuls sous-estimerait l’incertitude (les poses d’un quadrant partagent la calibration). 4 000 tirages sont écrits dans configs/images_test.json.

| Alternative | Résultat | Pourquoi écartée |
|---|---|---|
| Bootstrap sur les objets | non calculé | ignore la corrélation intra-quadrant |
| Intervalle de Student sur les 6 médianes de quadrants | non calculé | 6 valeurs très dispersées (0,079 à 0,203) : peu fiable aussi |

*Référence :* Efron, « Bootstrap methods: another look at the jackknife », Annals of Statistics 7 (1), 1979. Pour le rééchantillonnage de groupes (données hiérarchiques) : Davison et Hinkley, Bootstrap Methods and their Application, Cambridge University Press, 1997, chapitre 3.

**Données.** source : results/test_images.json, résumé dans results/test_images_verdict.json et labo_images_test.json (verdict.erreur_mediane_nous, ic95_bootstrap_quadrants). ; combien : 96 distances (97 trouvés − 1 ambigu), 6 quadrants-nuits. ; periode : 29/01 au 26/02/2026. ; nettoyage : Appariement ≤ 4″ au plus proche voisin ; ambigu si une seconde source < 3″ ; hors cadre (< 20 px du bord) écarté.

**Preuve.**

- code : `pipeline/37_verdict_images.py:17-25 — stats() : écarte les ambigus, médiane des err`
- code : `pipeline/37_verdict_images.py:34-41 — bootstrap par quadrant-nuit, rng(0), 4 000 tirages`
- code : `pipeline/35_essai_images.py:73-78 — appariement à 4″ et drapeau ambigu (< 3″)`
- code : `configs/images_test.json — verdict.bootstrap = 4000, graine_bootstrap = 0`
- test : `tests/test_registre.py::test_empreinte[verdict_test_images_2026-12-09.json]`
- test : `tests/test_configs.py::test_config_dit_la_meme_chose_que_le_script_et_le_prereg[images_test]`
- sceau : registry/verdict_test_images_2026-12-09.json (sha256 des résultats 4a9396bd… vérifié identique à results/test_images.json).
- rejouer : `PYTHONPATH=src .venv/bin/python pipeline/37_verdict_images.py`
- résultat : `results/test_images_verdict.json › erreur_mediane_nous, ic95_bootstrap_quadrants.erreur_mediane`

**Hypothèses.**

- Horizons est la vérité (fiche « vérité JPL Horizons »).
- L’appariement au plus proche voisin à 4″ prend la bonne source dans l’immense majorité des cas : avec 2 400 à 5 500 sources par image (1,2 à 2,9 pour 100 objets, calcul de l’auteur de la fiche : π × 4² × densité), quelques fausses associations (1 à 3 %) sont possibles.

**Limites.**

- L’IC95 n’est tiré que de 6 groupes : il contient 0,08″ (le seuil de H1), donc les données ne séparent pas nettement 0,08 de 0,087.
- Cette médiane est sur 96 positions, celle de ZTF sur 93 paires : pas rigoureusement les mêmes objets (0,0836″ sur les 93 paires).
- Le test porte sur des objets de V < 19,5 : la justesse à la limite de détection n’est pas évaluée.

**Questions du jury.**

- **Un bootstrap avec 6 groupes est-il crédible ?** Peu. Avec 6 quadrants, il n’existe que 462 rééchantillons distincts (multi-ensembles de 6 parmi 6), et un percentile bootstrap sous-estime la dispersion quand le nombre de blocs est petit. L’intervalle [0,076 ; 0,111] doit se lire comme indicatif. Il est cohérent avec les médianes par quadrant (0,079 à 0,203).
- **La médiane globale 0,087 est-elle tirée par les mauvais quadrants ?** Les médianes de quadrants vont de 0,0786 à 0,0898 pour 4 d’entre eux, et 0,1276 (nuageux) et 0,2034 (612-3-2) pour 2. La médiane des 6 médianes est de 0,085. La médiane de 0,087 est donc un peu tirée vers le haut par deux quadrants difficiles : sans eux, elle serait proche de 0,08.
- **Le développement donnait 0,040″ : pourquoi doubler en test et peut-on l’expliquer ?** Non prouvé. La doc avance des objets rapides (traînée), mais je mesure 0,0874″ pour les objets > 10″/h (n = 85) et 0,0864″ pour les autres (n = 11) : aucune différence. Les poses de développement ont environ 950 étoiles de calibration, contre 830 à 1 570 pour 4 des 6 quadrants du test (4 600 et 10 100 pour les 2 autres) : le nombre d’étoiles n’explique pas à lui seul le facteur 2,2.
- **Que vaut cette précision en pixels, et est-elle physiquement plausible ?** 0,086 pixel. Pour une étoile de rapport signal sur bruit S/N et une largeur σ en pixels, la limite théorique est de l’ordre de √2·σ/(S/N) (calcul de l’auteur de la fiche, à vérifier) : avec σ = 0,86 pixel et S/N = 30, 0,04 pixel. Atteindre 0,09 pixel est plausible pour des astéroïdes de S/N 20 à 60 ; elle n’est pas physiquement exceptionnelle.

### Tuile « Paires où nous sommes plus près » (82 % · sur 93 paires · IC95 76 % à 86 % · chip hypothèse H2)

*tuile* · identifiant `ch6-tuile-paires-gagnees`

**En une phrase.** Sur 100 couples où nous et le catalogue ZTF avons tous deux trouvé l’astéroïde, nous sommes plus près de la vérité dans 82 cas.

**Ce qui est calculé.** On range les objets trouvés sans ambiguïté par les deux chaînes dans la même pose (93 paires). Pour chaque paire on regarde qui est le plus près d’Horizons. La part de paires gagnées est 76 / 93. Un test de Wilcoxon apparié dit si cet écart peut s’expliquer par le hasard.

**Formule.**

`part = #{ erreur_nous < erreur_ZTF } / 93 = 76 / 93 = 0,817 ; p = test de Wilcoxon des rangs signés, alternative « nous < ZTF »`

| Symbole | Sens |
|---|---|
| paire | un même astéroïde dans une même pose, mesuré par nous et par ZTF |
| p | probabilité d’observer un écart au moins aussi marqué si les deux chaînes étaient aussi justes l’une que l’autre |

**Pas à pas, avec nos valeurs.**

1. 93 paires = objets trouvés par les deux chaînes sans ambiguïté (sur 118 éligibles : 97 trouvés par nous, 96 par ZTF).
2. Pour chaque paire on a (err_nous, err_ZTF) ; 76 paires ont err_nous < err_ZTF. 76 / 93 = 0,817 (la tuile écrit 82 %).
3. Wilcoxon apparié unilatéral (scipy.stats.wilcoxon, alternative « less ») sur les 93 différences : p = 4,0×10⁻¹¹ (recalculé ; le fichier scellé écrit 0,0 car arrondi à 6 décimales, et le texte « p < 1e-6 »).
4. Bootstrap par quadrant-nuit (graine 0, 4 000 tirages) : IC95 de la part gagnée = 0,756 à 0,859.
5. Contrôle de ma part : par objet (médiane des différences sur les poses), 36 objets sur 44 gagnent ; Wilcoxon p = 5,5×10⁻⁸ ; test des signes p = 1,3×10⁻⁵. Par quadrant : 18/23, 7/8, 20/23, 16/19, 10/12, 5/8 ; tous au-dessus de 62 %.

**Algorithme : Test de Wilcoxon des rangs signés, apparié, unilatéral.** Il compare deux séries de mesures faites sur les mêmes objets, sans supposer une loi normale. Il classe les écarts en valeur absolue puis additionne les rangs des écarts négatifs : si presque tous les écarts vont dans le même sens, la somme est extrême et p est petit.

*Pourquoi lui :* Les erreurs ne sont pas gaussiennes (queues épaisses : voir H4). Un test t apparié serait influencé par quelques grosses erreurs. Le choix est inscrit dans le préenregistrement (H2).

| Alternative | Résultat | Pourquoi écartée |
|---|---|---|
| Test des signes | p = 2,2×10⁻¹⁰ sur 93 paires (recalculé) | plus puissant à écrire mais ignore la taille des écarts ; même conclusion |
| Test t apparié | non calculé | suppose des écarts gaussiens, faux ici |

*Référence :* Wilcoxon, « Individual comparisons by ranking methods », Biometrics Bulletin 1 (6), 80-83 (1945).

**Données.** source : results/test_images.json (champs nous.err et ztf.err). ; combien : 93 paires ; 44 astéroïdes distincts ; 6 quadrants-nuits. ; periode : 29/01 au 26/02/2026. ; nettoyage : Paires sans ambiguïté des deux côtés ; au moins 6 paires exigées pour calculer le test (configs/images_test.json › verdict.paires_min_wilcoxon).

**Preuve.**

- code : `pipeline/37_verdict_images.py:18-20 — construction des paires non ambiguës`
- code : `pipeline/37_verdict_images.py:28-31 — Wilcoxon unilatéral « less » et règle H2 (p < 0,05)`
- code : `pipeline/37_verdict_images.py:34-41 — bootstrap de la part de paires gagnées`
- test : `tests/test_configs.py::test_config_dit_la_meme_chose_que_le_script_et_le_prereg[images_test] — le seuil p < 0,05 est écrit dans le préenregistrement et la config`
- sceau : H2 écrite dans registry/prereg_test_images_2026-12-09.json (tag prereg-test-images) ; verdict dans registry/verdict_test_images_2026-12-09.json (tag verdict-test-images).
- rejouer : `PYTHONPATH=src .venv/bin/python pipeline/37_verdict_images.py`
- résultat : `results/test_images_verdict.json › part_paires_gagnees, wilcoxon_p_unilateral, ic95_bootstrap_quadrants.part_gagnees`

**Hypothèses.**

- Les paires sont des répétitions d’une même expérience : or 93 paires viennent de 44 objets (mesurés sur 2 à 3 poses) ; les poses ne sont pas indépendantes. C’est la raison du contrôle par objet (p = 5,5×10⁻⁸), toujours très petit.

**Limites.**

- Le test dit qu’un écart existe, pas qu’il est grand : l’ampleur est donnée par les médianes (0,087 contre 0,176).
- Les paires où une chaîne échoue ou est ambiguë sont exclues : dans le quadrant nuageux (567-11-2), nous manquons 21 objets et ZTF 19 ; ces cas ne comptent pas dans le test.
- IC95 sur 6 groupes : même réserve que pour la médiane.

**Questions du jury.**

- **Wilcoxon suppose des paires indépendantes. Les vôtres le sont-elles ?** Pas strictement : 93 paires pour 44 astéroïdes. J’ai refait le test par objet (une différence médiane par objet, 44 objets avec paires) : 36 gagnent, p = 5,5×10⁻⁸. La conclusion tient. Il n’y a pas de correction formelle pour la corrélation dans le test scellé, seulement le bootstrap par quadrant pour la part gagnée.
- **Seuil p < 0,05 : pourquoi pas plus strict, et y a-t-il eu des tests multiples ?** Seuil écrit avant le test dans le préenregistrement. 4 hypothèses sont testées, mais chacune a son critère : une correction de Bonferroni (0,0125) ne change rien ici car p ≈ 4×10⁻¹¹.
- **Le test est-il sensible aux quelques paires où nous nous trompons beaucoup ?** Peu : le test des rangs limite l’influence des écarts extrêmes. Exemple : la paire de 2000 CA86 à la pose 2 (nous 2,00″, ZTF 2,44″) compte comme une victoire pour nous bien que les deux erreurs soient grandes ; la paire de la pose 3 est exclue car ZTF y est ambigu (0,17″, seconde source à 2,6″). Une victoire par défaut n’est donc pas une preuve de justesse : l’ampleur vient des médianes.
- **Que vaut ce résultat au développement ?** Sur 18 paires du développement : 78 % gagnées, p = 0,048 (images_essai1.json). Le test préenregistré (p = 4,0×10⁻¹¹ sur 93 paires) est donc beaucoup plus net, ce qui est normal avec cinq fois plus de paires.

### Tuile « Rappel » (82 % · 97 trouvés sur 118 éligibles · assez brillants : 94 sur 95 · chip hypothèse H3)

*tuile* · identifiant `ch6-tuile-rappel`

**En une phrase.** Sur 100 astéroïdes connus présents sur les photos, nous en retrouvons 82 ; mais 21 des 21 manqués viennent d’une seule nuit nuageuse, et parmi les astéroïdes assez brillants pour l’image nous en retrouvons 94 sur 95.

**Ce qui est calculé.** Rappel = nombre d’astéroïdes trouvés (à moins de 4″ de leur vraie position) divisé par le nombre d’astéroïdes éligibles (dans le cadre, V < 19,5). On donne aussi le rappel restreint aux objets plus brillants que la limite de profondeur de leur propre pose.

**Formule.**

`rappel = trouvés / éligibles = 97 / 118 = 0,822 ; rappel_brillants = trouvés(V < limite de la pose) / éligibles(V < limite de la pose) = 94 / 95 = 0,989`

| Symbole | Sens |
|---|---|
| éligible | objet connu (SkyBoT, V < 19,5) dont Horizons place la position à plus de 20 pixels du bord de l’image |
| trouvé | une source détectée à moins de 4″ de la position Horizons |
| limite de la pose | magnitude limite à 5σ donnée par IRSA pour la pose (colonne maglimit) |

**Pas à pas, avec nos valeurs.**

1. 118 couples éligibles ; 97 trouvés ; 21 manqués. 97 / 118 = 0,822. Le seuil de H3 est 90 % : 0,9 × 118 = 106,2, il aurait fallu 107 trouvés, soit 10 de plus.
2. Les 21 manqués sont tous dans le quadrant 567-11-2 (10/02/2026) : 8 astéroïdes distincts sur 3 poses (8, 7 et 6 manqués par pose). Hors de ce quadrant, nous trouvons 85 sur 85 ; ZTF 82 sur 85.
3. Ce quadrant a des limites de profondeur de 16,65, 17,46 et 18,07 (IRSA, maglimit), contre environ 20,5 ailleurs. Point zéro photométrique médian de ces poses (en-tête, ZPMED) : 22,16 (zi) et 23,74 (zr), contre 26,26 pour une pose normale du test (565-14-1 zr, un seul exemple de comparaison) : de 2,5 à 4 magnitudes de lumière perdues. Le point zéro mesure la transparence du ciel ; la Lune (éclairée à 43 %) éclaire le fond du ciel mais ne le change pas : c’est de la nébulosité.
4. Rappel restreint (calcul de l’auteur, sans script dans le dépôt) : on garde les couples dont V est inférieure à la limite de leur propre pose : 95 couples, trouvés par nous 94, par ZTF 91. Rappel 94 / 95 = 98,9 % ; ZTF 91 / 95 = 95,8 %.
5. Le seul manqué parmi les « assez brillants » : 1998 FJ84, V = 18,0 pour une limite de 18,07 (pose 3 du 10/02), donc à la limite.

**Algorithme : Rappel (complétude) sur objets connus, avec appariement au plus proche voisin à 4″.** On part d’une liste d’astéroïdes qu’on sait être là (SkyBoT) et on regarde combien ont une source détectée au bon endroit. C’est la part des vrais objets qu’on retrouve.

*Pourquoi lui :* C’est la mesure standard de complétude, et la seule possible quand on ne connaît que la vérité d’objets connus. La liste vient d’un service externe, indépendant de notre détecteur.

| Alternative | Résultat | Pourquoi écartée |
|---|---|---|
| Injection-récupération d’astéroïdes synthétiques | non fait | prévu dans le protocole (docs/chaine-images.md §2) mais non réalisé ; il donnerait la complétude par magnitude et vitesse |
| Rappel par vitesse ou traînée | non fait | docs/tournoi-images.md liste les objets à traînée comme limite connue |

**Données.** source : results/test_images.json ; limites de profondeur de data/external/ztf/poses2_*.csv (colonne maglimit). ; combien : 118 éligibles (14 poses) ; 95 « assez brillants ». ; periode : 29/01 au 26/02/2026. ; nettoyage : Hors cadre à moins de 20 px du bord : non éligible.

**Preuve.**

- code : `pipeline/37_verdict_images.py:14,22-23 — éligibles et trouvés`
- code : `pipeline/37_verdict_images.py:30,31-32 — rappel et règle H3 (≥ 0,90)`
- code : `pipeline/35_essai_images.py:60-83 — couple vérité/mesure, appariement à 4″`
- code : `/Users/hugob/Dev/artifacts-pages/laboratoire/index.html:1031-1041 — tuile Rappel et phrase « À retenir »`
- test : `tests/test_configs.py::test_config_dit_la_meme_chose_que_le_script_et_le_prereg[images_test] — le seuil de H3 (90 %) est dans le préenregistrement et la config`
- sceau : H3 et le verdict (97/118 = 82,2 %) : registry/prereg_test_images_2026-12-09.json et registry/verdict_test_images_2026-12-09.json. Le rappel « assez brillants » est un diagnostic exploratoire, non scellé.
- rejouer : `Rappel : PYTHONPATH=src .venv/bin/python pipeline/37_verdict_images.py. Rappel restreint : aucun script ne le produit ; je l’ai retrouvé en croisant results/test_images.json (V des objets) et data/external/ztf/poses2_*.csv (maglimit par pose, clé : filefracday + champ + puce + quadrant).`
- résultat : `results/test_images_verdict.json › rappel ; labo_images_test.json › rappel_objets_assez_brillants`

**Hypothèses.**

- Un objet plus faible que la limite de profondeur de sa pose n’est pas détectable par aucune chaîne : le retirer du dénominateur rend le rappel plus juste ; ce choix a été fait après avoir vu les résultats (diagnostic exploratoire).

**Limites.**

- La règle de tirage ne filtrait pas la profondeur : un défaut de protocole, pas de la chaîne, a fait échouer H3.
- H3 reste réfutée selon la règle écrite : il est interdit de la rendre « tenue » en retirant des objets après coup.
- La limite de magnitude : l’en-tête FITS donne MAGLIM = 17,4 pour la pose zi du 10/02, IRSA donne 16,65 : définitions différentes, écart non élucidé. Le décompte 95/94/91 utilise la valeur IRSA.

**Questions du jury.**

- **Retirer les objets trop faibles après coup, n’est-ce pas truquer le rappel ?** C’est un diagnostic exploratoire, étiqueté comme tel ; la règle scellée donne 82 % et H3 reste réfutée. La justification est indépendante de nos résultats : la limite de profondeur vient des métadonnées IRSA, et ZTF manque aussi 19 des 21 objets du quadrant. Mais on pourrait objecter que « V < limite » est un seuil simple et qu’on ne l’a pas préenregistré.
- **Quel est le vrai rappel de la chaîne sur une nuit normale ?** Sur les 5 quadrants à profondeur normale (≥ 19,4) : 85 sur 85 pour nous, 82 sur 85 pour ZTF. Ce 100 % porte sur des objets V < 19,5, bien plus brillants que la limite de profondeur (≈ 20,5) : il ne dit rien de la complétude à la limite.
- **Pourquoi une nuit nuageuse a-t-elle été admise par la règle de tirage ?** La règle filtrait le seeing (< 3″) mais pas la profondeur. Corriger : exiger une limite d’au moins 1 magnitude au-dessus des objets éligibles (docs/chaine-images.md, « À corriger avant un second test »). Cela n’a pas été préenregistré avant le test : c’est un défaut de protocole que le verdict reconnaît.
- **Un « trouvé » à moins de 4″ peut-il être une fausse association ?** Oui : chaque objet a environ 1,2 à 2,9 % de chances d’avoir une étoile à moins de 4″ (π × 16 × densité de sources, calcul de l’auteur). Dans le test, 1 seul trouvé est ambigu (seconde source < 3″). La médiane d’erreur 0,087″ indique que la quasi-totalité sont de vrais appariements, mais 2000 CA86 (2,0 et 2,3″) est suspect : cause non établie.

### Tuile « Écart type des résidus normalisés » (2,87 · version robuste : 0,67 · chip hypothèse H4)

*tuile* · identifiant `ch6-tuile-ecart-type-z`

**En une phrase.** Chaque position annonce sa propre marge d’erreur ; si cette marge est honnête, l’erreur réelle divisée par la marge annoncée doit avoir un écart type de 1. Nous trouvons 2,87 : nos erreurs réelles sont, en moyenne quadratique, près de 3 fois plus grandes que la marge annoncée ; mais presque tout vient d’un seul astéroïde.

**Ce qui est calculé.** Pour chaque astéroïde trouvé et chaque axe (est-ouest et nord-sud) : z = (position mesurée − position Horizons) / σ annoncé. On divise ensuite par 1,56 (facteur d’« inflation » appris sur le développement) et on calcule l’écart type des 192 valeurs (96 objets × 2 axes). Une marge honnête donne un écart type proche de 1 ; la règle H4 exige entre 0,8 et 1,25.

**Formule.**

`z = (mesure − vérité) / σ ; σ = √(σ_centroïde² + σ_cal²) ; σ_centroïde = 1,012 × (fwhm_px/2,3548) / (S/N) ; σ_cal = médiane_VC × 1,4826 / 1,1774 ; z_gonflé = z / 1,56 ; H4 : 0,8 ≤ écart_type(z_gonflé) ≤ 1,25`

| Symbole | Sens |
|---|---|
| σ_centroïde | incertitude de position due au bruit sur l’étoile : largeur de l’étoile divisée par son rapport signal sur bruit, par axe, en ″ |
| σ_cal | incertitude de la calibration : l’erreur médiane en validation croisée des étoiles (0,03 à 0,13″ selon les poses) multipliée par 1,4826 / 1,1774 = 1,259 |
| 1,56 | inflation apprise : écart type de z mesuré sur le développement (1,564, results/images_essai1.json) |
| 2,3548 | = 2√(2 ln 2), pour passer de la largeur à mi-hauteur (FWHM) à σ d’une gaussienne |

**Pas à pas, avec nos valeurs.**

1. Exemple réel (Cindygraber, pose du 19/12/2025 zg). Écart mesuré : dra = 0,0079″, dde = 0,032″.
2. Largeur de l’étoile : seeing 2,061″ / 1,012 = 2,037 pixels de FWHM ; σ_PSF = 2,037 / 2,3548 = 0,865 pixel. S/N du filtre adapté : 163,1. Erreur de centroïde : 0,865 / 163,1 = 0,0053 pixel = 0,0054″.
3. Calibration : erreur médiane de validation croisée du degré 3 = 0,0494″ ; σ_cal = 0,0494 × 1,4826 / 1,1774 = 0,0622″ (le fichier donne sigma_calibration_as = 0,0622).
4. σ = √(0,0054² + 0,0622²) = 0,0624″ (le fichier : sigma_as = 0,0624). z = 0,0079 / 0,0624 = 0,127 et 0,032 / 0,0624 = 0,513, comme dans results/images_essai1.json.
5. Sur le test : 96 objets × 2 axes = 192 valeurs. Sans inflation, l’écart type est de 4,48 ; divisé par 1,56 : 2,873 (le verdict). Moyenne de z : 0,27 (léger biais).
6. La médiane de erreur / σ est de 1,16 sur les 96 objets ; pour une loi gaussienne la valeur attendue est 1,177 : le cœur de la distribution est bien calibré.
7. Version robuste : 1,4826 × médiane(|z/1,56|) = 0,667, soit 0,67 (la page). Sans l’inflation : 1,04.
8. Le coupable : 2000 CA86 (poses 2 et 3 du 23/02/2026) : erreurs de 2,0″ et 2,35″ pour des σ de 0,053″ et 0,051″ ; z = −27,5 / 25,6 et 39,8 / 23,1 avant division par 1,56. Les 6 valeurs de cet astéroïde (dont 4 très grandes) portent 7,55 sur 8,33 de la moyenne des carrés de z/1,56 (91 %).
9. Sans cet astéroïde, l’écart type vaut 0,89 : dans la plage [0,8 ; 1,25]. Avec lui 2,87. C’est un diagnostic fait après coup : la règle scellée donne « réfutée ».

**Algorithme : Résidus normalisés (z-scores) et écart type de z comme test d’honnêteté de l’incertitude.** On compare l’erreur réellement observée à l’erreur que l’on a annoncée. Si on a annoncé la bonne marge, z se comporte comme une loi normale centrée réduite. Un écart type de z supérieur à 1 veut dire que la marge annoncée est trop petite ; inférieur à 1, trop prudente.

*Pourquoi lui :* C’est le même diagnostic que pour les ellipses d’incertitude des orbites (docs/chaine-images.md, protocole n° 3 : « même question que T2, en amont de la chaîne »). L’écart type est sensible aux queues : c’est utile ici, car une incertitude annoncée doit couvrir aussi les grosses erreurs.

| Alternative | Résultat | Pourquoi écartée |
|---|---|---|
| Écart type robuste (MAD) | 0,67 après inflation ; 1,04 avant | mesure le cœur, ignore les queues ; non retenu comme critère, donné en diagnostic |
| QQ-plot et test de Kolmogorov-Smirnov | non fait | annoncés dans le protocole (docs/chaine-images.md §3) mais non produits |
| Modèle à queues épaisses (Student, mélange) | non fait | proposé par la doc comme suite |

*Référence :* Pour la notion de z-score et de calibration d’une incertitude : par ex. Bevington et Robinson, Data Reduction and Error Analysis for the Physical Sciences, 3e éd., McGraw-Hill, 2003 (chi² et résidus normalisés). Pour l’incertitude de position d’une source ponctuelle : King, PASP 95, 163 (1983).

**Données.** source : results/test_images.json (nous.z, nous.sigma_as) ; résumé labo_images_test.json (z_ecart_type_robuste, verdict.ecart_type_z_gonfle). ; combien : 192 valeurs (96 objets non ambigus × 2 axes). ; periode : 29/01 au 26/02/2026. ; nettoyage : Objets ambigus écartés (pipeline/37:19).

**Preuve.**

- code : `pipeline/35_essai_images.py:46 — σ_cal = médiane_VC × 1,4826 / 1,1774`
- code : `pipeline/35_essai_images.py:80-82 — σ_centroïde, σ total, z`
- code : `pipeline/35_essai_images.py:107 et 115 — écart type de z sur le développement (1,564)`
- code : `pipeline/37_verdict_images.py:21,24 — division par l’inflation (INF = 1,56) puis z.std()`
- code : `pipeline/37_verdict_images.py:31-32 — H4 : plage [0,8 ; 1,25]`
- code : `src/trajectoires/images.py:219-220 — σ ≈ largeur / (S/N) par axe`
- test : `tests/test_configs.py::test_config_dit_la_meme_chose_que_le_script_et_le_prereg[images_test] — l’inflation 1,56 et la plage de H4 sont dans le préenregistrement et la config`
- sceau : H4 et l’inflation 1,56 : registry/prereg_test_images_2026-12-09.json ; verdict : registry/verdict_test_images_2026-12-09.json. Le z robuste 0,67 n’est pas scellé.
- rejouer : `PYTHONPATH=src .venv/bin/python pipeline/37_verdict_images.py (écart type 2,873).`
- résultat : `results/test_images_verdict.json › ecart_type_z_gonfle ; labo_images_test.json › z_ecart_type_robuste (le script qui l’a produit n’est pas dans le dépôt ; formule retrouvée : 1,4826 × médiane(|z/1,56|) = 0,667)`

**Hypothèses.**

- Les erreurs sont indépendantes d’un axe à l’autre et d’un objet à l’autre : faux (poses du même quadrant partagent la calibration).
- Une marge annoncée σ = √(centroïde² + calibration²) couvre toutes les sources d’erreur : elle oublie les objets mêlés à une autre source, les traînées, les erreurs d’éphéméride.
- L’inflation unique 1,56 apprise sur un champ se transporterait au test : l’hypothèse a échoué.

**Limites.**

- L’écart type d’une loi à queues épaisses est dominé par quelques points : il ne dit pas si le cœur est honnête. Le cœur l’est (médiane erreur/σ = 1,16 pour 1,18 attendu).
- Le facteur 1,56 vient du développement, où il était lui-même dû à un seul objet : sans Estrada (pose 21/12 zr, z = −7,5 et 3,1) l’écart type du développement vaut 0,83, pas 1,56. Calcul de l’auteur de la fiche.
- Le 0,67 de la page est « après division par 1,56 » ; non gonflé il vaut 1,04. La page ne le dit pas.
- σ_cal = médiane × 1,4826 / 1,1774 mélange deux normalisations : 1,4826 vaut pour la déviation absolue médiane d’une variable signée, 1,1774 pour la médiane d’une norme à deux axes (loi de Rayleigh). Pour une loi gaussienne, σ par axe serait médiane / 1,1774 = 0,0420″ pour la pose du 19/12, et non 0,0622″. Le code n’explique pas ce facteur.

**Questions du jury.**

- **H4 est réfutée : l’incertitude de chaque position est-elle donc inutilisable ?** Pas dans son cœur : la médiane de erreur/σ vaut 1,16 (attendu 1,18) et 90 % des |z| gonflés sont < 1,24, 95 % < 2,2. Mais elle est trop petite pour les grosses erreurs : 2 % des |z/1,56| dépassent 5, 4,7 % dépassent 3. Sans 2000 CA86, l’écart type tombe à 0,89 ; avec, 2,87. Un σ honnête doit couvrir aussi les objets mêlés ou mal appariés.
- **Pourquoi diviser par 1,56 avant de calculer, et que se passerait-il sans ?** L’inflation a été apprise sur le développement (écart type 1,564 sur 36 valeurs) et inscrite dans le préenregistrement. Sans elle l’écart type serait de 4,48 et la médiane robuste de 1,04. Mais sur le développement, 34 valeurs sur 36 donnaient 0,83 : un seul objet (Estrada, z = −7,54) faisait le 1,56. L’inflation a donc été fixée sur un outlier : elle sur-gonfle le cœur (0,67 au lieu de 1) sans couvrir les queues.
- **Pourquoi σ_cal = médiane × 1,4826 / 1,1774 ?** Non justifié dans le code ni dans les docs. 1,4826 convertit une déviation absolue médiane en σ pour une variable gaussienne signée ; 1,1774 est la médiane d’une norme de deux gaussiennes (Rayleigh). Le produit 1,259 sur-estime σ_cal d’environ 48 % par rapport à la seule correction de Rayleigh (σ = 0,0494 / 1,1774 = 0,042″). Cet excès pourrait compenser l’oubli d’autres termes d’erreur ; non démontré.
- **Les 192 valeurs sont-elles indépendantes ?** Non : les 2 axes d’un même objet et les objets d’une même pose partagent σ_cal. L’erreur d’échantillonnage de l’écart type d’une gaussienne vaut 1/√(2n) = 5 % pour n = 192 si tout est indépendant ; avec des queues épaisses et des corrélations, elle est bien plus grande.
- **À quoi correspondent les 2,0″ de 2000 CA86 ?** Non prouvé. L’astéroïde est numéroté (47686), son incertitude d’éphéméride SkyBoT est de 0,006″, sa magnitude 18,8 avec un S/N de 45 et 64 : il n’est ni faible ni mal connu. ZTF s’écarte aussi de 2,4″ (pose 2). Nos écarts changent de signe entre les poses 2 et 3 (−1,47 / +2,03″ en RA). La documentation parle de « source mêlée ou très faible » : cela ne colle pas à ce S/N. À investiguer.

### Résultat par quadrant-nuit

*tableau* · identifiant `ch6-tableau-quadrant-nuit`

**En une phrase.** Le détail, ligne par ligne, des 8 coins de ciel tirés : combien d’astéroïdes on a trouvés, ce que fait le catalogue ZTF et l’erreur de chacun ; les 2 quadrants tombés en panne réseau sont dits.

**Ce qui est calculé.** Pour chaque quadrant-nuit : profondeur limite (la plus faible limite de magnitude à 5 σ des poses de la nuit), nombre d’objets trouvés sur éligibles pour nous et pour ZTF, erreur médiane pour nous et pour ZTF. Une ligne reçoit l’étiquette « la moins profonde » ; une étiquette « ZTF meilleur » signale que l’erreur médiane de ZTF est inférieure à la nôtre.

**Formule.**

`profondeur_min(q) = min sur les poses de la nuit de maglimit_IRSA ; trouvés/éligibles ; err_med(q) = médiane des erreurs`

| Symbole | Sens |
|---|---|
| maglimit | magnitude limite à 5σ de la pose, métadonnée fournie par ZTF/IRSA |

**Pas à pas, avec nos valeurs.**

1. 29/01/2026 · 471-7-2 : limite 20,25 ; nous 8/8 ; ZTF 8/8 ; 0,0786″ contre 0,1794″.
2. 30/01/2026 · 568-6-4 : 19,42 ; nous 26/26 ; ZTF 23/26 ; 0,0806″ contre 0,1386″.
3. 08/02/2026 · 612-3-2 : 20,62 ; 8/8 ; 8/8 ; 0,2034″ contre 0,1656″ → étiquette « ZTF meilleur ».
4. 10/02/2026 · 567-11-2 : 16,65 (« la moins profonde ») ; nous 12/33 ; ZTF 14/33 ; 0,1276″ contre 0,1898″.
5. 23/02/2026 · 565-14-1 : 20,11 ; 20/20 ; 20/20 ; 0,0898″ contre 0,1679″.
6. 26/02/2026 · 469-13-1 : 19,92 ; 23/23 ; 23/23 ; 0,0805″ contre 0,2063″.
7. 17/12/2025 · 610-1-3 et 05/02/2026 · 613-1-3 : « pas de résultat : téléchargement en échec (HTTP Error 408) ». Sommes : 8+26+8+33+20+23 = 118 éligibles ; nous 97 ; ZTF 8+23+8+14+20+23 = 96.
8. Vérification de la colonne profondeur : minimum des maglimit IRSA par quadrant-nuit, tiré du cache : 20,25 ; 19,42 ; 20,62 ; 16,65 ; 20,11 ; 19,92 (identique).

**Algorithme : Tableau récapitulatif par bloc (quadrant-nuit), profondeur = minimum des limites de magnitude IRSA.** Il range les résultats par bloc de corrélation. La profondeur limite dit ce que la nuit permettait de voir : si elle est faible, les astéroïdes faibles sont invisibles pour tout le monde.

*Pourquoi lui :* C’est ce tableau qui a révélé le défaut du protocole : la ligne 567-11-2 est l’unique cause de l’échec de H3.

| Alternative | Résultat | Pourquoi écartée |
|---|---|---|
| Un seul chiffre global | 82 % de rappel, 0,087″ | cache l’hétérogénéité : 5 quadrants à 100 % de rappel, 1 à 36 % |

**Données.** source : labo_images_test.json › quadrants (copie de results/labo_images_test.json). ; combien : 8 lignes : 6 mesurées, 2 en échec. ; periode : 17/12/2025 au 26/02/2026. ; nettoyage : Les erreurs médianes du tableau incluent les objets ambigus trouvés ; la médiane scellée du verdict les écarte (ex. 568-6-4 : 0,0806″ dans le tableau, 0,0737″ sans l’ambigu).

**Preuve.**

- code : `/Users/hugob/Dev/artifacts-pages/laboratoire/index.html:1019-1039 — construction du tableau, étiquettes « la moins profonde » et « ZTF meilleur »`
- code : `Aucun script du dépôt n’écrit results/labo_images_test.json : ajouté par le seul commit 817d738 (09/12/2026 17:38:46). Les valeurs du tableau sont reproduites par recalcul à partir de results/test_images.json et des maglimit IRSA (aucun écart > 0,0001″).`
- test : `Aucun test dédié : non prouvé par test.`
- sceau : non scellé (exploratoire) : le verdict scellé ne contient pas le détail par quadrant.
- rejouer : `Aucune commande dans le dépôt. Recalcul possible avec results/test_images.json : regrouper par (quadrant, nuit) et prendre la médiane des erreurs des objets trouvés.`
- résultat : `results/labo_images_test.json › quadrants`

**Hypothèses.**

- La profondeur d’un quadrant-nuit est celle de sa pose la moins profonde : c’est prudent, mais les poses d’une même nuit peuvent avoir des conditions très différentes (567-11-2 : 16,65, 17,46 et 18,07).

**Limites.**

- Un tableau n’est pas un test : chaque ligne repose sur 8 à 33 objets, et plusieurs sont les mêmes astéroïdes sur 2 ou 3 poses.
- Le tableau mélange des populations différentes de celles du verdict (voir nettoyage).

**Questions du jury.**

- **Pourquoi 2 quadrants sont-ils absents ?** Le téléchargement d’une pose a répondu HTTP 408 (délai dépassé). Les images (sciimg) des 4 poses sont bien sur le disque (37,9 Mo chacune) ; ce qui manque est le catalogue ZTF (psfcat) : l’exception survient dans mesure() après détection et calibration, juste avant de lire le catalogue. Le verdict dit « avant tout calcul sur leurs pixels » : inexact selon l’ordre du code, sans effet sur la sélection puisque l’échec est réseau.
- **La ligne « ZTF meilleur » (612-3-2) est-elle un échec de calibration ?** Non : sa calibration est la meilleure du test (CV 0,027″ avec 10 100 étoiles). L’erreur vient de deux astéroïdes (≈ 0,24 à 0,28″ sur les deux poses), que ZTF mesure aussi mal (UX23). Cause inconnue.
- **Qu’est-ce qui prouve que la profondeur est la bonne explication du rappel bas ?** Les en-têtes de ces poses : point zéro photométrique médian 22,16 et 23,74 contre 26,26 sur une pose normale, 161 et 293 étoiles de référence appariées contre 1 761 : la perte est de 2,5 à 4 magnitudes, typique de nuages. ZTF manque aussi 19 des 21 objets. Pas besoin de supposer un défaut de la chaîne.

### Hypothèse H1 (justesse) : « erreur médiane ≤ 0,08″ » — réfutée

*tuile « Erreur médiane, nous » (étiquette « hypothèse réfutée ») et phrase « À retenir »* · identifiant `ch6-h1-justesse`

**En une phrase.** Avant de voir les images, on avait écrit : « notre erreur médiane sera d’au plus 0,08″ ». On trouve 0,087″ : c’est raté d’un peu moins de 0,007″, donc l’hypothèse est déclarée réfutée.

**Ce qui est calculé.** On compare un nombre (la médiane des erreurs, 0,0869″) à un seuil fixé avant le test (0,08″). Le seuil est « deux fois la valeur du développement » : la médiane du champ de mise au point était de 0,0398″, 2 × 0,0398 = 0,0796 ≈ 0,08. La règle est une décision : médiane ≤ 0,08 → tenue, sinon réfutée. Ce n’est pas un test statistique.

**Formule.**

`H1 tenue ⇔ médiane(erreurs) ≤ 0,08″ ; mesuré : 0,0869″ ⇒ réfutée (écart + 0,0069″, + 8,6 %)`

| Symbole | Sens |
|---|---|
| 0,08″ | seuil écrit dans le préenregistrement : 2 × la médiane de développement (0,0398″) |
| médiane(erreurs) | médiane des distances nos positions – Horizons, 96 positions non ambiguës |

**Pas à pas, avec nos valeurs.**

1. Développement (champ 520-11-4, 18 objets × poses, exploratoire) : médiane de nos erreurs = 0,0398″ (results/images_essai1.json › synthese).
2. Seuil : 2 × 0,0398 = 0,0796, arrondi à 0,08″ et écrit dans registry/prereg_test_images_2026-12-09.json (« deux fois la valeur de développement »).
3. Test : 96 positions non ambiguës, médiane 0,0869″. 0,0869 > 0,08 donc H1 = réfutée (pipeline/37:31).
4. Écart au seuil : 0,0869 − 0,08 = 0,0069″, soit 8,6 %. L’IC95 par quadrant-nuit [0,0758 ; 0,1111] contient le seuil ; sur les 93 paires, la médiane vaut 0,0836″, aussi au-dessus.
5. Par quadrant : 0,0786 ; 0,0805 ; 0,0806 ; 0,0898 ; 0,1276 ; 0,2034. Un seul quadrant est sous 0,08.
6. Rapport test / développement = 0,0869 / 0,0398 = 2,18 : la précision est environ deux fois moins bonne sur des champs jamais vus.

**Algorithme : Règle de décision préenregistrée sur une médiane (seuil = 2 × développement).** On fixe à l’avance un seuil de réussite. Si le résultat le franchit dans le mauvais sens, l’hypothèse est réfutée, même de peu. Cela interdit d’ajuster le seuil après avoir vu les résultats.

*Pourquoi lui :* Un seuil écrit avant le test protège de la tentation de le déplacer. La marge « × 2 » devait absorber le passage du développement au test ; elle n’a pas suffi (× 2,18).

| Alternative | Résultat | Pourquoi écartée |
|---|---|---|
| Test d’hypothèse sur la médiane (borne supérieure d’un intervalle) | non fait | non prévu au préenregistrement ; avec l’IC [0,076 ; 0,111] le test n’aurait pas tranché non plus |

**Données.** source : results/test_images.json ; seuil : registry/prereg_test_images_2026-12-09.json (hypotheses.H1). ; combien : 96 positions non ambiguës, 6 quadrants-nuits. ; periode : 29/01 au 26/02/2026. ; nettoyage : Ambigus écartés ; objets non trouvés exclus (ils pèsent sur H3, pas sur H1).

**Preuve.**

- code : `pipeline/37_verdict_images.py:24,31 — err_med et règle H1 : S['err_med'] <= HYP['erreur_med_max_arcsec']`
- code : `configs/images_test.json — hypotheses.erreur_med_max_arcsec = 0,08`
- test : `tests/test_configs.py::test_config_dit_la_meme_chose_que_le_script_et_le_prereg[images_test] — « ≤ 0,08″ » figure dans le texte de H1 du préenregistrement et dans la config`
- sceau : registry/prereg_test_images_2026-12-09.json (tag prereg-test-images) ; verdict : registry/verdict_test_images_2026-12-09.json (« H1 : RÉFUTÉE… »).
- rejouer : `PYTHONPATH=src .venv/bin/python pipeline/37_verdict_images.py`
- résultat : `results/test_images_verdict.json › hypotheses.H1`

**Hypothèses.**

- Le développement est un bon prédicteur du test, à un facteur 2 près : ce n’est pas le cas (facteur 2,18).

**Limites.**

- Le seuil 0,08″ est un choix : la science ne dit pas qu’il faille ≤ 0,08″. Il mesure la fidélité à une promesse, pas une qualité absolue.
- Dire « réfutée de peu » n’est pas une correction : la règle scellée reste réfutée.

**Questions du jury.**

- **Pourquoi 0,08″ ? N’est-ce pas arbitraire ?** C’est 2 × la médiane de développement (0,0398″). Le facteur 2 est une marge de sécurité, non justifiée par une loi. Elle aurait dû couvrir le passage à des champs plus difficiles, ce qui n’a pas été le cas.
- **L’intervalle de confiance contient le seuil : peut-on vraiment dire « réfutée » ?** Selon la règle fixée (comparer l’estimation ponctuelle au seuil), oui. Statistiquement, les données ne séparent pas 0,08 de 0,087 : IC95 [0,076 ; 0,111] (sur 6 quadrants). Il faut donc lire « réfutée de peu » et ne pas conclure que la vraie précision est strictement supérieure à 0,08″.
- **La dégradation 0,040 → 0,087 vient-elle d’un sur-apprentissage sur le développement ?** Partiellement possible : le degré 3 et l’inflation 1,56 ont été choisis ou mesurés sur les 3 poses du développement, avec des astéroïdes évalués contre la vérité (tournoi). Mais la chaîne du test choisit le degré par validation croisée sur les étoiles, pas sur les astéroïdes. Non prouvé : l’effet du sur-apprentissage n’a pas été isolé.
- **Les objets rapides (traînée) expliquent-ils la dégradation ?** La documentation le suggère ; mon recalcul sur les données du test ne le montre pas : médiane 0,0874″ pour les objets à plus de 10″/h (n = 85) contre 0,0864″ pour les autres (n = 11). Non prouvé.

### Hypothèse H2 (meilleur que la base) : « test de Wilcoxon apparié, p < 0,05 en faveur de nos positions » — tenue

*tuile « Paires où nous sommes plus près » (étiquette « hypothèse tenue ») et phrase « À retenir »* · identifiant `ch6-h2-meilleur-que-ztf`

**En une phrase.** On avait écrit : « sur les astéroïdes trouvés par les deux chaînes, nous serons plus près de la vérité que ZTF, avec moins d’une chance sur 20 que ce soit un hasard ». C’est le cas, avec une chance sur environ 25 milliards.

**Ce qui est calculé.** Test de Wilcoxon des rangs signés, unilatéral, sur les 93 paires (erreur nous, erreur ZTF). La règle : p < 0,05 ⇒ tenue. Résultat : p = 4,0×10⁻¹¹.

**Formule.**

`H2 tenue ⇔ p_Wilcoxon(err_nous < err_ZTF ; 93 paires) < 0,05 ; mesuré p = 4,0×10⁻¹¹`

| Symbole | Sens |
|---|---|
| p | probabilité d’un écart au moins aussi extrême si nos erreurs et celles de ZTF étaient de même loi |

**Pas à pas, avec nos valeurs.**

1. 93 paires ; 76 favorables à nous (81,7 %).
2. p unilatéral (alternative « less ») = 4,008×10⁻¹¹ (recalcul scipy 1.17.1 ; le verdict scellé écrit « wilcoxon_p_unilateral: 0.0 » car arrondi à 6 décimales, et « p < 1e-6 » dans le texte).
3. p < 0,05 ⇒ H2 = tenue (pipeline/37:31).
4. Taille d’effet : médiane 0,0836″ contre 0,1764″ sur les mêmes paires ; rapport 2,11.
5. Au développement (18 paires) : p = 0,048, à peine sous 0,05 : le test préenregistré est donc beaucoup plus net.

**Algorithme : Wilcoxon des rangs signés, apparié, unilatéral (voir la fiche de la tuile).** Compare nos erreurs à celles de ZTF, objet par objet, sans supposer de loi particulière.

*Pourquoi lui :* Test non paramétrique, robuste aux queues épaisses ; choisi avant les résultats.

| Alternative | Résultat | Pourquoi écartée |
|---|---|---|
| Test des signes | p = 2,2×10⁻¹⁰ | ignore la taille des écarts |

*Référence :* Wilcoxon, Biometrics Bulletin 1 (6), 80-83 (1945).

**Données.** source : results/test_images.json ; combien : 93 paires ; periode : 29/01 au 26/02/2026 ; nettoyage : paires sans ambiguïté des deux côtés

**Preuve.**

- code : `pipeline/37_verdict_images.py:28-32 — Wilcoxon « less » et règle p < p_wilcoxon_max (0,05)`
- test : `tests/test_configs.py::test_config_dit_la_meme_chose_que_le_script_et_le_prereg[images_test] — p < 0,05 écrit dans H2 du préenregistrement et dans la config`
- sceau : registry/prereg_test_images_2026-12-09.json ; registry/verdict_test_images_2026-12-09.json (« H2 : TENUE »).
- rejouer : `PYTHONPATH=src .venv/bin/python pipeline/37_verdict_images.py`
- résultat : `results/test_images_verdict.json › hypotheses.H2`

**Hypothèses.**

- Les erreurs de nos mesures et celles de ZTF sont comparables objet par objet (même objet, même pose, même vérité).
- Les paires sont à peu près indépendantes : à nuancer (93 paires pour 51 objets). Vérification par objet : p = 5,5×10⁻⁸.

**Limites.**

- H2 ne dit pas que nos mesures sont bonnes en absolu, seulement meilleures que celles de ZTF. H1 est précisément celle qui dit si elles sont assez bonnes.
- Le seuil p < 0,05 est faible ; la force du résultat vient de la taille d’effet et du nombre de paires.
- La base à battre (catalogue ZTF) n’a pas été conçue pour l’astrométrie fine d’astéroïdes.

**Questions du jury.**

- **H2 tenue avec p = 4×10⁻¹¹ : est-ce trop beau pour être vrai ?** Les deux chaînes partent des mêmes pixels, mais le catalogue ZTF a un biais d’ensemble d’environ 0,1″ par rapport à Gaia (voir « Champ des résidus ») que notre calibration enlève ; sur les 3 poses du développement ce biais est du même ordre et de même sens ((0,06 ; 0,07)″ environ), ce qui rend les écarts très systématiques (non mesuré sur les poses du test). Le contrôle par objet (44 objets, 36 gagnent, p = 5,5×10⁻⁸) confirme.
- **Avez-vous tiré avantage du choix de la base ?** On a pris le catalogue livré avec chaque pose, la base annoncée avant le test. On n’a pas essayé d’autres catalogues (par exemple un autre logiciel d’astrométrie) : non prouvé que nous battrions une base plus fine.
- **Pourquoi un test unilatéral ?** L’hypothèse était dirigée (nous mieux que ZTF), écrite avant. Un test bilatéral aurait un p double (8×10⁻¹¹), même conclusion.
- **Que dit H2 des 21 objets non trouvés ?** Rien : H2 ne porte que sur les paires trouvées sans ambiguïté par les deux chaînes. Les non-trouvés pèsent sur H3.

### Hypothèse H3 (rappel) : « au moins 90 % des objets éligibles trouvés à moins de 4″ » — réfutée

*tuile « Rappel » (étiquette « hypothèse réfutée ») et phrase « À retenir »* · identifiant `ch6-h3-rappel`

**En une phrase.** On avait écrit qu’on retrouverait au moins 9 astéroïdes sur 10 : on en trouve 8,2 sur 10, parce qu’une nuit nuageuse que la règle de tirage laissait passer a fait disparaître 21 astéroïdes. Hors de cette nuit, on les trouve tous.

**Ce qui est calculé.** Rappel = trouvés / éligibles = 97 / 118 = 82,2 %. La règle H3 : rappel ≥ 90 %, donc réfutée.

**Formule.**

`H3 tenue ⇔ trouvés / éligibles ≥ 0,90 ; mesuré 97 / 118 = 0,822`

| Symbole | Sens |
|---|---|
| éligibles | 118 couples objet-pose dans le cadre |
| trouvés | 97 couples dont une source est à ≤ 4″ de la vérité |

**Pas à pas, avec nos valeurs.**

1. Il fallait ≥ 0,9 × 118 = 106,2, donc 107 trouvés ; on en a 97, soit 10 de moins que requis.
2. Les 21 manqués sont tous dans le quadrant 567-11-2 (10/02/2026), nuageux : limites de profondeur 16,65 / 17,46 / 18,07 contre ≈ 20,5 ailleurs. ZTF manque 19 des 33 objets de ce quadrant (14 trouvés).
3. Hors de ce quadrant : 85 sur 85 pour nous (100 %), 82 sur 85 pour ZTF.
4. Parmi les objets assez brillants pour leur pose (V < limite) : 94 sur 95 (98,9 %), ZTF 91 sur 95. Diagnostic exploratoire, non scellé.
5. La règle ne vérifiait pas la profondeur de la nuit : c’est le défaut du protocole que le verdict reconnaît. Correction à écrire avant un second test : exiger une limite au moins 1 magnitude au-dessus des objets éligibles.

**Algorithme : Rappel contre une liste d’objets connus (voir la fiche de la tuile).** Compte la part des astéroïdes connus que la chaîne retrouve.

*Pourquoi lui :* Mesure directe de la complétude sur de vrais objets.

| Alternative | Résultat | Pourquoi écartée |
|---|---|---|
| Injection-récupération synthétique | non fait | voir fiche tuile « Rappel » |

**Données.** source : results/test_images.json ; poses2_*.csv pour la profondeur ; combien : 118 éligibles, 97 trouvés ; periode : 29/01 au 26/02/2026 ; nettoyage : hors cadre écarté

**Preuve.**

- code : `pipeline/37_verdict_images.py:22-23,30-32 — rappel et règle H3`
- code : `configs/images_test.json — hypotheses.rappel_min = 0,9`
- test : `tests/test_configs.py::test_config_dit_la_meme_chose_que_le_script_et_le_prereg[images_test] — « au moins 90 % » dans H3 du préenregistrement et dans la config`
- sceau : registry/prereg_test_images_2026-12-09.json ; registry/verdict_test_images_2026-12-09.json (« H3 : RÉFUTÉE : 97 objets trouvés sur 118… »).
- rejouer : `PYTHONPATH=src .venv/bin/python pipeline/37_verdict_images.py`
- résultat : `results/test_images_verdict.json › hypotheses.H3`

**Hypothèses.**

- Un objet de V < 19,5 doit être visible sur toute pose : faux quand la nuit est nuageuse. Cette hypothèse implicite du protocole est celle qui a échoué.

**Limites.**

- H3 reste réfutée : on ne peut pas la déclarer tenue après coup en retirant des objets.
- Le 100 % hors du quadrant nuageux porte sur des objets de V < 19,5 : il ne dit rien de la complétude près de la limite de profondeur (≈ 20,5).

**Questions du jury.**

- **Si l’on retire le quadrant nuageux, le rappel est de 100 % : n’est-ce pas du biais de sélection ?** Oui, si on le présentait comme résultat. Ici il est présenté comme diagnostic exploratoire, à côté du verdict scellé (réfutée). Le retrait est motivé par une raison mesurée a priori (limite de profondeur IRSA, point zéro photométrique de l’en-tête) ; la règle à adopter pour le prochain test devrait l’écrire avant.
- **Le rappel mesuré est-il celui qu’un utilisateur aurait ?** Non : il est mesuré pour des astéroïdes connus de V < 19,5 avec la position attendue connue. Il ne mesure pas la capacité à découvrir un objet inconnu (hors périmètre, docs/chaine-images.md « Ce qu’on ne fera pas »).
- **À moins de 4″ : pourquoi ce rayon ?** Valeur fixée avant le test (configs/images_dev.json › appariement.asteroide_arcsec). Elle est large devant l’erreur typique de 0,09″ : cela évite de rater un objet mal placé, mais laisse 1 à 3 % de fausses associations possibles (calcul de la densité de sources).

### Hypothèse H4 (honnêteté de l’incertitude) : « écart type des résidus normalisés, divisés par 1,56, dans [0,8 ; 1,25] » — réfutée

*tuile « Écart type des résidus normalisés » (étiquette « hypothèse réfutée ») et phrase « À retenir »* · identifiant `ch6-h4-honnetete`

**En une phrase.** On avait promis que la marge d’erreur annoncée pour chaque position serait honnête, c’est-à-dire que l’erreur réelle divisée par la marge aurait un écart type d’environ 1. On trouve 2,87 : la marge annoncée est trop petite d’un facteur près de 3, à cause de quelques erreurs grandes.

**Ce qui est calculé.** Écart type des 192 résidus normalisés z/1,56 (voir la fiche de la tuile). La règle H4 : valeur entre 0,8 et 1,25. Mesuré : 2,873. Réfutée.

**Formule.**

`H4 tenue ⇔ 0,8 ≤ écart_type(z/1,56) ≤ 1,25 ; mesuré 2,873`

| Symbole | Sens |
|---|---|
| z | (mesure − vérité) / σ annoncé, par axe |
| 1,56 | inflation de σ apprise sur le développement |

**Pas à pas, avec nos valeurs.**

1. Écart type brut de z sur 192 valeurs : 4,482 ; divisé par 1,56 : 2,873 (le verdict).
2. 2,873 est hors de [0,8 ; 1,25] ⇒ H4 = réfutée.
3. Sans les 6 valeurs de 2000 CA86 : écart type 0,893 (dans la plage) ; sans 2000 CA86 ni 2004 FV83 : 0,886. Avant division par 1,56, sans 2000 CA86 : 1,394.
4. Écart type robuste 1,4826 × médiane|z/1,56| = 0,667 ; sans inflation 1,04 : le cœur de la distribution est correct, les queues ne le sont pas.
5. Au développement : écart type 1,564 sur 36 valeurs ; sans l’objet Estrada de la pose 21/12 zr (z = −7,54 et 3,10) : 0,827.

**Algorithme : Critère d’honnêteté par l’écart type des résidus normalisés (voir la fiche de la tuile).** Vérifie si l’incertitude annoncée couvre l’erreur réelle.

*Pourquoi lui :* Même critère que pour l’incertitude des orbites (T2) ; simple et lisible.

| Alternative | Résultat | Pourquoi écartée |
|---|---|---|
| Critère robuste (MAD) ou couverture à 68/95 % | 0,67 après inflation, 1,04 avant | non retenu avant les résultats ; donnerait « tenue » ou presque |

**Données.** source : results/test_images.json ; combien : 192 valeurs ; periode : 29/01 au 26/02/2026 ; nettoyage : ambigus écartés

**Preuve.**

- code : `pipeline/37_verdict_images.py:21,24,31-32 — z/INF, écart type, règle H4`
- code : `pipeline/35_essai_images.py:80-82 — σ et z par objet`
- test : `tests/test_configs.py::test_config_dit_la_meme_chose_que_le_script_et_le_prereg[images_test] — plage [0,8 ; 1,25] et inflation 1,56 présentes dans le préenregistrement et la config`
- sceau : registry/prereg_test_images_2026-12-09.json ; registry/verdict_test_images_2026-12-09.json (« H4 : RÉFUTÉE : écart type… 2,87 après l’inflation de 1,56… »).
- rejouer : `PYTHONPATH=src .venv/bin/python pipeline/37_verdict_images.py`
- résultat : `results/test_images_verdict.json › hypotheses.H4, ecart_type_z_gonfle`

**Hypothèses.**

- L’écart type est le bon critère d’honnêteté : il pénalise fortement les queues épaisses, ce qui est voulu pour une incertitude de sécurité, mais il est instable avec 192 valeurs corrélées.

**Limites.**

- Le verdict dit « trop petite d’un facteur ≈ 2,9 » : c’est l’écart type, dominé par un seul astéroïde ; la médiane indique plutôt une marge trop grande (0,67).
- L’inflation 1,56 est elle-même un artefact d’un seul objet du développement : « l’inflation apprise sur un seul champ ne se transporte pas » est correct, mais le motif est plus précisément « apprise sur un seul point ».

**Questions du jury.**

- **Que doit-on conclure sur l’usage des incertitudes annoncées ?** Qu’il faut un modèle à queues épaisses (loi de Student ou mélange) et un drapeau « source contaminée », comme le propose la doc, plutôt qu’un facteur d’inflation unique. L’incertitude actuelle est bonne pour le cœur (médiane erreur/σ = 1,16 pour 1,18 attendu), mauvaise pour les rares grosses erreurs.
- **Retirer 2000 CA86 est-il légitime ?** Non pour le verdict (H4 reste réfutée) ; oui comme diagnostic pour savoir pourquoi. La cause de ses erreurs (2,0 et 2,35″ avec un S/N de 45 et 64) n’est pas établie.
- **L’intervalle [0,8 ; 1,25] est-il justifié ?** Non justifié par un calcul. Pour 192 valeurs gaussiennes indépendantes, l’écart type d’échantillon a une erreur d’environ 5 % ; la plage ± 20-25 % est large dans ce cas idéal, mais pas pour des queues épaisses.

### Vérité terrain « JPL Horizons » (le « + » blanc des vignettes, l’origine de toutes les erreurs du chapitre)

*pour aller plus loin (légende des vignettes) et base de tous les graphiques d’erreur* · identifiant `ch6-verite-horizons`

**En une phrase.** Pour savoir si notre position est juste, il faut une réponse correcte venue d’ailleurs : on demande à un service de la NASA où l’astéroïde se trouvait exactement à l’instant de la photo.

**Ce qui est calculé.** Pour chaque astéroïde connu (liste fournie par SkyBoT), on demande à JPL Horizons sa position RA/Dec vue de la station ZTF (code I41, Palomar) à l’instant du milieu de la pose. Horizons intègre l’orbite de l’astéroïde, ajustée par JPL sur des centaines ou milliers d’observations passées. Cette position sert de vérité.

**Formule.**

`erreur = distance_angulaire( position_mesurée , Horizons(astéroïde, I41, t_milieu) ) ; t_milieu = ½ (SHUTOPEN + SHUTCLSD)`

| Symbole | Sens |
|---|---|
| I41 | code d’observatoire du MPC pour Palomar Mountain (ZTF) ; « @399 » = sur la Terre |
| QUANTITIES = 1 | RA et Dec astrométriques : position corrigée du temps de lumière, sans aberration, comme les positions d’un catalogue d’étoiles |
| t_milieu | instant du milieu de l’exposition en jours juliens UTC, lu sur l’en-tête de l’obturateur |

**Pas à pas, avec nos valeurs.**

1. SkyBoT (IMCCE) liste les astéroïdes connus dans un cône de 0,62° autour du centre de la pose et donne leur magnitude V et l’incertitude de leur éphéméride (images.py:159-168).
2. On ne garde que V < 19,5 (config v_max). Pour chacun, images.horizons() appelle l’API ssd.jpl.nasa.gov/api/horizons.api avec CENTER = I41@399, TLIST = JD du milieu de pose, TIME_TYPE = UT, EXTRA_PREC = YES, QUANTITIES = 1 (images.py:171-188).
3. Exemple : Cindygraber, pose du 19/12/2025 zg, JD = 2461029,0242447 ⇒ RA = 149,593270583°, Dec = 12,15754775° (cache Horizons).
4. Notre position calibrée donne RA = 149,59327283°, Dec = 12,15755665° ⇒ écart de 0,0330″. Contrôle : ΔRA·cos(Dec) = 0,0079″ et ΔDec = 0,032″, √(0,0079² + 0,032²) = 0,0330″.
5. Incertitude de la vérité : SkyBoT donne 0,006″ pour (47686) 2000 CA86 ; sur les 51 astéroïdes du test, le maximum relevé est de 0,013″ et la médiane de 0,007″ (caches skybot_*.txt), contre 0,087″ d’erreur médiane.

**Algorithme : Éphéméride de l’orbite de JPL (service Horizons) comme vérité externe.** Horizons calcule, à partir d’une orbite ajustée sur toutes les observations passées de l’astéroïde, sa position à n’importe quel instant. Cette orbite n’utilise jamais nos mesures ; elle ne dépend de notre chaîne en aucun point.

*Pourquoi lui :* Indépendante de nous : la calibration de notre chaîne n’utilise que Gaia ; Horizons n’est employé qu’à la fin, pour juger. Pour les objets numérotés, la précision est de l’ordre de 0,01″ ou mieux.

| Alternative | Résultat | Pourquoi écartée |
|---|---|---|
| Positions du MPC (observations d’autres observatoires) | non utilisé comme vérité | elles ont leurs propres erreurs et leurs propres dates ; elles servent de concurrent dans la chaîne orbite (chapitre 7) |
| Notre propre orbite ajustée | non utilisé | circulaire : on jugerait notre chaîne avec elle-même |

*Référence :* Giorgini et al., « JPL’s On-Line Solar System Data Service », Bulletin of the American Astronomical Society 28, 1158 (1996). Pour SkyBoT : Berthier et al., ASP Conf. Series 351, 367 (2006).

**Données.** source : JPL Horizons (réponses JSON en cache data/external/ztf/horizons_*.json) ; liste SkyBoT (cache skybot_*.txt). ; combien : 51 astéroïdes distincts dans le test ; 7 dans le développement. ; periode : instants des poses de décembre 2025 à février 2026. ; nettoyage : Objet sans éphéméride ou erreur réseau : marqué « erreur » et exclu ; hors cadre : à moins de 20 px du bord.

**Preuve.**

- code : `src/trajectoires/images.py:159-168 — skybot() : liste des astéroïdes connus`
- code : `src/trajectoires/images.py:171-188 — horizons() : requête et lecture de RA/Dec`
- code : `pipeline/35_essai_images.py:57-66 — liste V < 19,5, position Horizons au milieu de pose, test du cadre`
- test : `tests/test_configs.py::test_config_dit_la_meme_chose_que_le_script_et_le_prereg[images_dev] — rayon SkyBoT (0,62°) et v_max (19,5) de la config sont ceux du script 35`
- test : `Aucun test ne vérifie la lecture de la réponse Horizons : non prouvé par test.`
- sceau : Script 35 et images.py scellés par le préenregistrement du test (empreintes).
- rejouer : `Les réponses sont en cache : le rejeu ne touche pas au réseau. Un appel neuf : .venv/bin/python -c "from trajectoires import images as I; print(I.horizons('47686',[2461029.0242447]))" (nécessite le réseau si le cache est vide).`
- résultat : `data/external/ztf/horizons_*.json ; results/test_images.json (champs dra, dde, err)`

**Hypothèses.**

- Horizons est plus juste que notre mesure d’au moins un ordre de grandeur : vérifié pour les 51 objets (0,013″ au plus contre 0,087″).
- Les poses sont datées en UTC dans l’en-tête ; Horizons est appelé en temps UT sur le même repère : pas de décalage système.

**Limites.**

- Horizons est indépendant de notre calcul, pas forcément de ZTF : JPL ajuste ses orbites sur les observations du MPC, dont celles de ZTF. Non vérifié pour ces nuits-là. Si c’était le cas, ZTF serait avantagé.
- L’incertitude d’éphéméride vient de SkyBoT (« Err ») : c’est une estimation du service, pas une mesure indépendante.
- Un astéroïde binaire ou actif (queue de comète) peut avoir un photocentre décalé du centre de masse : non examiné.

**Questions du jury.**

- **En quoi cette vérité est-elle indépendante ?** Notre calibration n’emploie que Gaia DR3 et les images ; Horizons n’entre dans aucune étape d’apprentissage. Il sert à juger. Il n’est toutefois pas indépendant de ZTF (MPC) : voir limites. Cela avantage ZTF, pas nous.
- **Horizons est-il juste à 0,05″ pour un astéroïde faible ?** Pour les 51 objets du test, SkyBoT donne 0,013″ au plus. Tous sont numérotés. Pour un astéroïde non numéroté, l’incertitude serait plus grande ; le test n’en contient pas. Hypothèse à vérifier si on élargit le tirage.
- **Le choix de la station I41 change-t-il le résultat ?** Oui : la parallaxe diurne d’un astéroïde de la ceinture (≈ 2 UA) vaut jusqu’à plusieurs secondes d’arc entre le centre de la Terre et la station. Horizons est interrogé pour Palomar (I41@399), pas pour le centre de la Terre. Le test en tient compte.
- **La lecture de la réponse d’Horizons est-elle fragile ?** La fonction lit les deux premiers nombres de chaque ligne après la date (images.py:184-187) ; des colonnes de drapeaux non numériques sont ignorées. Aucun test unitaire. Une erreur médiane de 0,087″ sur 96 positions indique que la lecture est correcte (une inversion RA/Dec donnerait des erreurs de plusieurs degrés).

### Décalage d’horloge et instant de mi-pose (absent de la page ; fichier labo_images.json : decalage_horloge_s = −10,89 s, IC95 −29,7 à +9,2 s)

*non affiché sur la page ; calculé dans le développement et utilisé implicitement par toutes les erreurs du chapitre* · identifiant `ch6-horloge`

**En une phrase.** Un astéroïde bouge : pour comparer sa position à la vérité, il faut savoir à la seconde près à quel instant la photo a été prise ; on utilise le milieu de la pose et on vérifie, avec les données, que cet instant est le bon.

**Ce qui est calculé.** (1) L’instant du milieu de pose : moyenne de l’ouverture et de la fermeture de l’obturateur, lues dans l’en-tête. (2) Un décalage d’horloge estimé : on regarde si les erreurs des astéroïdes, le long de leur mouvement, croissent avec leur vitesse. Si l’heure était fausse de Δt, l’erreur le long du mouvement serait vitesse × Δt.

**Formule.**

`t_milieu = ½ (SHUTOPEN + SHUTCLSD) ; r_∥ = Δt · v + b ; Δt (s) = 3 600 × pente de la droite (r_∥ en ″, v en ″/h)`

| Symbole | Sens |
|---|---|
| r_∥ | composante de l’écart (mesure − vérité) le long du mouvement de l’astéroïde, en ″ |
| v | vitesse de l’astéroïde en ″/h, tirée d’Horizons à t et t + 1 h |
| Δt | instant réel de la photo moins instant supposé ; s’il est nul, la pente est nulle |

**Pas à pas, avec nos valeurs.**

1. En-tête de la pose du 19/12/2025 zg : SHUTOPEN = 2025-12-19T12:34:39.725, SHUTCLSD = 12:35:09.752. Milieu = 12:34:54.7385 ⇒ JD UTC 2461029,0242447.
2. L’en-tête OBSJD = 2461029,0240625 est l’ouverture : l’écart est de 15,74 s. Pour un astéroïde à 15″/h, 15,74 s font 15 × 15,74 / 3 600 = 0,066″ : comparable à l’erreur de 0,087″ qu’on mesure. Se tromper d’instant ne serait pas anodin.
3. Développement : 18 mesures, toutes de vitesse > 1″/h. Régression r_∥ = Δt·v + b : pente × 3 600 = −10,89 s.
4. Intervalle à 95 % par bootstrap (4 000 rééchantillonnages des 18 points, graine 2026) : −29,7 à +9,2 s : 0 est dedans.
5. Si on avait utilisé l’ouverture à la place du milieu, la pente attendue serait de +15,7 s : au-dessus de 9,2 s, donc exclue à 95 % (faiblement).

**Algorithme : Instant de mi-pose et régression de l’erreur longitudinale sur la vitesse.** Un décalage d’horloge produit une erreur proportionnelle à la vitesse de l’astéroïde, alors qu’une erreur de calibration ne dépend pas de la vitesse. La pente de la droite mesure donc le décalage de temps.

*Pourquoi lui :* Il distingue un problème d’heure d’un problème de position, sans autre source de temps.

| Alternative | Résultat | Pourquoi écartée |
|---|---|---|
| Utiliser OBSJD (ouverture) | écart de 15,7 s, soit 0,07″ à 15″/h | l’astéroïde bouge pendant les 30 s de pose : la position moyenne correspond au milieu |

**Données.** source : En-têtes FITS (SHUTOPEN, SHUTCLSD, EXPTIME) ; results/images_essai1.json (decalage_horloge_s, decalage_ic95_s). ; combien : 18 mesures du développement ; aucune estimation sur les 14 poses du test. ; periode : 19 et 21/12/2025 ; nettoyage : vitesse > 1″/h seulement

**Preuve.**

- code : `src/trajectoires/images.py:51-54 — instant_milieu : moyenne des deux instants d’obturateur en JD UTC`
- code : `pipeline/35_essai_images.py:70 — vitesse en ″/h à partir de deux positions Horizons à 1 h d’intervalle`
- code : `pipeline/35_essai_images.py:90-102 — estimation du décalage et bootstrap`
- test : `Aucun test : non prouvé par test ; recalcul : np.polyfit sur les 18 points de results/images_essai1.json redonne −10,89 s.`
- sceau : non scellé (exploratoire, développement). instant_milieu() est dans images.py scellé par le préenregistrement.
- rejouer : `make images (lance 35 qui réécrit results/images_essai1.json ; nécessite 700 Mo de cache ou le réseau).`
- résultat : `results/images_essai1.json › decalage_horloge_s, decalage_ic95_s`

**Hypothèses.**

- Les en-têtes SHUTOPEN et SHUTCLSD sont en UTC et exacts à la seconde près : non vérifié indépendamment.
- Le mouvement de l’astéroïde est rectiligne et uniforme pendant 30 s : à 44″/h, la traînée est de 0,37″.

**Limites.**

- 18 mesures seulement : un intervalle de ± 20 s est trop large pour dire que l’instant est « le bon » : il dit seulement qu’un décalage de 0 est compatible et qu’un décalage de +15,7 s est improbable.
- Le préenregistrement du test promettait « décalage d’horloge estimé et son intervalle » en complément : le verdict ne le contient pas ; non calculé sur le test.
- La documentation écrit « le milieu de pose lu sur l’obturateur est le bon instant » : affirmation plus forte que les données.

**Questions du jury.**

- **Pourquoi −10,9 s et pas zéro ?** L’intervalle [−29,7 ; +9,2] contient 0 : l’écart est compatible avec le hasard. Avec 18 points et des erreurs de ≈ 0,05″ (≈ 12 s à 15″/h), l’incertitude sur la pente est de l’ordre de 10-20 s.
- **Une erreur de 11 s changerait-elle les chiffres du chapitre ?** À 15″/h, 11 s font 0,046″ ; à la vitesse maximale du test (44″/h) 0,13″. Cela serait visible sur les objets rapides : or les erreurs ne dépendent pas de la vitesse (0,0874″ au-dessus de 10″/h contre 0,0864″ en dessous), ce qui plaide contre un décalage notable.
- **Le calcul du milieu de pose est-il exact ?** images.py:53 convertit la date ISO en secondes Unix puis en JD (+ 2 440 587,5) : exact à la microseconde. Les deux instants durent 30,027 s, soit EXPTIME + 27 ms. Un temps de traversée de l’obturateur n’est pas modélisé : effet de l’ordre de 0,01 s.

### Les astéroïdes de la pose (vignettes 41 × 41 pixels, bouton « Loupe », « Loupe sur toutes les vignettes »)

*pour aller plus loin (bloc « Une image vue de près : les pixels »)* · identifiant `ch6-vignettes-loupe`

**En une phrase.** Chaque petite image montre un astéroïde tel que le télescope l’a vu, avec trois repères : le + blanc est sa vraie position, le rond bleu notre mesure, le carré orange celle de ZTF ; la loupe zoome sur 9 pixels pour séparer des marques qui se confondent.

**Ce qui est calculé.** Une découpe de 41 × 41 pixels de l’image autour de la vraie position, éclaircie (étirement de contraste), et les positions des trois repères converties en pixels de la découpe. Les erreurs écrites sous la vignette (nous, ZTF) sont les distances en secondes d’arc à la vérité.

**Formule.**

`v' = clip((v − p5) / (p99,5 − p5), 0, 1)^0,5, puis × 255 ; position vignette = (x_pixel − x0, y_pixel − y0), x0 = round(x_vérité) − 20`

| Symbole | Sens |
|---|---|
| p5, p99,5 | percentiles 5 et 99,5 % des valeurs de la découpe : noir et blanc de l’affichage |
| exposant 0,5 | étirement « gamma » : éclaircit les parties faibles pour voir les étoiles |
| loupe | zoom sur 9 × 9 pixels centraux (demi-fenêtre 4,5 pixels) au lieu de 41 × 41 ; barre d’échelle 1″ au lieu de 5″ |

**Pas à pas, avec nos valeurs.**

1. Exemple (pose du 19/12 zg, Cindygraber, V = 17,2, S/N 163,1). Dans la découpe : vérité (19,920 ; 20,448), notre mesure (19,912 ; 20,416), ZTF (19,855 ; 20,306), coordonnées en pixels.
2. Écart nous : (−0,008 ; −0,032) pixel ⇒ 0,033 pixel ≈ 0,033″ ; écart ZTF : (−0,065 ; −0,142) pixel ⇒ 0,156 pixel × 1,012 = 0,158″ (la page affiche 0,033″ et 0,158″).
3. Pourquoi tout se confond en vue entière : 0,033 pixel sur une fenêtre de 41 pixels = 0,08 % de la largeur ; même 0,16 pixel ne fait que 0,4 %. En loupe (9 pixels), 0,16 pixel = 1,8 % de la largeur.
4. Sur les 3 poses du développement, aucune erreur ne dépasse un pixel (1,012″) ; la plus grande est 0,36″ (Estrada, 21/12 zr).
5. Mise en garde sur le dessin : la vérité, notre position et celle de ZTF sont placées sur la découpe par le WCS livré par ZTF. Ce WCS a un biais d’ensemble d’environ 0,1″ par rapport à Gaia. Notre mesure est calibrée contre Gaia, elle apparaît donc légèrement décalée du pic lumineux de l’étoile (ici 0,1 pixel en y : 20,416 contre 20,319 pour le pic mesuré), alors que le point de ZTF tombe près du pic (20,306). L’erreur chiffrée est mesurée sur le ciel, pas dans l’image.

**Algorithme : Découpe d’image, étirement de contraste par percentiles et gamma, affichage sans lissage.** On recadre l’image, on choisit le noir et le blanc d’après les valeurs de la découpe elle-même, on éclaircit les zones faibles, puis on agrandit sans lisser pour voir les vrais pixels.

*Pourquoi lui :* Une image astronomique a un contraste énorme (étoiles brillantes, fond sombre) : sans étirement, on ne voit rien. L’absence de lissage évite de faire croire qu’il existe une information plus fine que le pixel.

| Alternative | Résultat | Pourquoi écartée |
|---|---|---|
| Étirement linéaire | non essayé | le fond serait noir, l’astéroïde faible invisible |
| Lissage (interpolation bilinéaire) | non essayé | masquerait les pixels, objet même de la vue |

**Données.** source : labo_images.json › poses[].objets[] (pixels, verite, nous, ztf, err_nous, err_ztf, snr, V, vitesse_as_h). ; combien : 3 poses × 6 astéroïdes = 18 vignettes (6 par pose). ; periode : 19 et 21/12/2025. ; nettoyage : Seuls les astéroïdes dans le cadre et dont Horizons rend la position.

**Preuve.**

- code : `pipeline/38_labo_images.py:27-31 — vignette() : découpe, percentiles [5 ; 99,5], gamma 0,5, valeurs 0-255`
- code : `pipeline/38_labo_images.py:68-84 — positions vérité, nous, ZTF en pixels de la découpe`
- code : `/Users/hugob/Dev/artifacts-pages/laboratoire/index.html:838-860 — sprite() et drawThumb() : agrandissement sans lissage, marqueurs, barre d’échelle`
- code : `configs/labo_images.json — demi_vignette_px = 20, percentiles_vignette = [5 ; 99,5], gamma_vignette = 0,5`
- test : `tests/test_configs.py::test_scripts_migres_lisent_leur_config[38_labo_images] — le script 38 lit ses paramètres dans configs/labo_images.json`
- test : `Aucun test des images elles-mêmes : non prouvé par test.`
- sceau : non scellé (exploratoire, pédagogique).
- rejouer : `.venv/bin/python pipeline/38_labo_images.py (réécrit results/labo_images.json ; lit seulement le cache data/external/ztf/ et results/images_essai1.json).`
- résultat : `results/labo_images.json (identique octet pour octet à celui de la page)`

**Hypothèses.**

- L’étirement des vignettes n’est qu’une aide visuelle : il n’intervient dans aucun calcul d’erreur.

**Limites.**

- Les marqueurs de la vignette sont placés avec le WCS de ZTF : la comparaison relative nous / ZTF / vérité est exacte, la position absolue par rapport au pic de lumière est à ≈ 0,1 pixel près.
- Une vignette ne prouve rien : 18 exemples du développement, sur lesquels la chaîne a été réglée.
- Le détail de la vitesse (jusqu’à 15″/h) fait une traînée de 0,12″ : invisible ici, mais pas à 44″/h dans le test.

**Questions du jury.**

- **Pourquoi la vérité (+) n’est-elle pas exactement sur le pic de l’étoile ?** Parce que la vérité est tracée avec le WCS livré par ZTF, biaisé d’environ 0,1″ par rapport à Gaia ; le pic lumineux est à (19,909 ; 20,319), le + à (19,920 ; 20,448) : 0,13 pixel d’écart. L’image et le ciel ne sont pas dans le même repère à cette précision. L’erreur chiffrée (0,033″) vient de la comparaison dans le repère du ciel après calibration.
- **Les vignettes ont-elles été choisies ?** Non : ce sont tous les astéroïdes dans le cadre pour chaque pose du développement. Mais le développement sert à régler la chaîne : elles sont favorables par construction (18 sur 18 trouvés, erreur médiane 0,040″). Le test jamais vu est dans le tableau par quadrant.
- **La loupe sur 9 pixels n’est-elle pas un trucage visuel ?** C’est un simple agrandissement (nearest-neighbor) sans interpolation : chaque carré est un pixel réel ; le conseil est de la lire comme une aide, la précision (0,03 pixel) ne se lit pas à l’œil.

### Tuile « Notre erreur médiane » (pose choisie : 0,055″ · 0,05 pixel · 6 astéroïdes appariés)

*tuile* · identifiant `ch6-tuile-erreur-nous-pose`

**En une phrase.** Sur la pose choisie, l’écart typique entre notre position et la vraie est de quelques centièmes de pixel.

**Ce qui est calculé.** Médiane des distances à la vérité de nos positions pour les 6 astéroïdes de la pose (appariés avec ZTF). Divisée par 1,012 pour l’exprimer en pixels.

**Formule.**

`médiane{ err_nous_i } sur les astéroïdes de la pose ; en pixels : / 1,012`

| Symbole | Sens |
|---|---|
| 1,012 | échelle de ZTF en secondes d’arc par pixel (PIXSCALE de l’en-tête ; constante PX de la page) |

**Pas à pas, avec nos valeurs.**

1. Pose 19/12 zg : erreurs triées 0,0268 ; 0,033 ; 0,0374 ; 0,0724 ; 0,129 ; 0,1434. Médiane = (0,0374 + 0,0724) / 2 = 0,0549″ ⇒ 0,0549 / 1,012 = 0,054 pixel.
2. Pose 21/12 zg : 0,0071 ; 0,0293 ; 0,0422 ; 0,0957 ; 0,1807 ; 0,0169 → médiane 0,0358″ (0,035 pixel).
3. Pose 21/12 zr : médiane 0,0424″ (0,042 pixel).
4. Médiane des 18 valeurs : 0,0398″ (synthèse du développement).

**Algorithme : Médiane des erreurs à la vérité (voir la fiche « chapitre 6 »).** Résume 6 erreurs en un chiffre.

*Pourquoi lui :* Robuste ; 6 valeurs seulement, donc à lire comme un exemple.

**Données.** source : labo_images.json › poses[].objets[].err_nous ; combien : 6 astéroïdes par pose ; periode : 19 et 21/12/2025 ; nettoyage : astéroïdes dans le cadre

**Preuve.**

- code : `pipeline/35_essai_images.py:73-77 — err = distance Horizons-mesure`
- code : `/Users/hugob/Dev/artifacts-pages/laboratoire/index.html:864,869 — médiane et conversion en pixels (PX = 1,012, l. 267)`
- test : `Aucun test : non prouvé par test.`
- sceau : non scellé (exploratoire, développement).
- rejouer : `.venv/bin/python pipeline/38_labo_images.py (relit images_essai1.json)`
- résultat : `results/labo_images.json › poses[].objets[].err_nous`

**Hypothèses.**

- Les 6 astéroïdes d’une pose représentent la pose.

**Limites.**

- Médiane de 6 valeurs : très variable (0,036 à 0,055″ selon la pose).
- Données de développement : pas un test.

**Questions du jury.**

- **Pourquoi la page donne-t-elle des pixels ?** Pour montrer qu’on mesure à une petite fraction du pixel : 0,04 à 0,05 pixel. C’est cohérent avec la limite théorique (σ_PSF/(S/N) × √2 ≈ 0,04 pixel pour un S/N de 30).
- **L’erreur dépend-elle du S/N ?** Oui, en principe : Cindygraber (S/N 163) a 0,033″ et Hoshitori (S/N 19,5) 0,129″ à la pose 1. Mais Estrada (S/N 57) a 0,36″ à la pose 3 : l’erreur n’est pas expliquée par le S/N seul.
- **6 objets suffisent-ils ?** Non pour conclure ; oui pour illustrer. La conclusion repose sur le test à 96 positions.

### Tuile « Erreur médiane de ZTF » (pose choisie : 0,172″ · 0,17 pixel)

*tuile* · identifiant `ch6-tuile-erreur-ztf-pose`

**En une phrase.** Sur la même pose, la position donnée par le catalogue livré avec l’image est typiquement à 0,10 à 0,17″ de la vérité, soit trois à quatre fois plus loin que la nôtre.

**Ce qui est calculé.** Médiane des distances à la vérité des positions du catalogue ZTF (fichier psfcat, mesures par ajustement de PSF) pour les astéroïdes de la pose.

**Formule.**

`médiane{ err_ZTF_i } ; en pixels / 1,012`

| Symbole | Sens |
|---|---|
| catalogue ZTF | positions de sources ajustées par la chaîne officielle de ZTF, calibrées par son WCS |

**Pas à pas, avec nos valeurs.**

1. Pose 19/12 zg : erreurs triées 0,1026 ; 0,1555 ; 0,158 ; 0,1865 ; 0,1974 ; 0,2527. Médiane = (0,158 + 0,1865) / 2 = 0,1723″ = 0,170 pixel.
2. Pose 21/12 zg : 0,0978″ ; pose 21/12 zr : 0,1639″.
3. Médiane des 18 valeurs : 0,1447″ (synthèse).
4. Pour comparaison, le WCS livré par ZTF s’écarte de Gaia de 0,116 à 0,118″ en médiane sur les étoiles : de l’ordre de l’erreur du catalogue.

**Algorithme : Catalogue psfcat de ZTF : positions par ajustement de la fonction d’étalement du point (PSF).** ZTF mesure ses sources en ajustant un modèle de l’étoile, puis convertit les pixels en ciel avec son WCS.

*Pourquoi lui :* C’est la base livrée à tout utilisateur. On ne l’a pas refaite.

*Référence :* Masci et al., PASP 131, 018003 (2019).

**Données.** source : labo_images.json › poses[].objets[].err_ztf ; combien : 6 par pose ; periode : 19 et 21/12/2025 ; nettoyage : appariement ≤ 4″

**Preuve.**

- code : `pipeline/35_essai_images.py:56,72-78 — catalogue ZTF, appariement et erreur`
- code : `/Users/hugob/Dev/artifacts-pages/laboratoire/index.html:864,870 — médiane ZTF`
- test : `Aucun test : non prouvé par test.`
- sceau : non scellé (développement).
- rejouer : `.venv/bin/python pipeline/38_labo_images.py`
- résultat : `results/labo_images.json`

**Hypothèses.**

- Le catalogue psfcat représente bien ce que ZTF livre pour les positions d’astéroïdes.

**Limites.**

- On n’a pas lu la documentation interne de ZTF pour savoir si son WCS propage les mouvements propres : la similitude de 0,12″ entre le WCS et notre ablation « sans mouvements propres » le suggère sans le prouver.

**Questions du jury.**

- **Pourquoi le catalogue ZTF fait-il parfois mieux (Astaf’ev à 0,021″ le 21/12) ?** Parce que les erreurs individuelles sont dispersées : le catalogue a un biais d’ensemble de ≈ 0,1″ mais un bruit aléatoire faible pour les astéroïdes brillants ; en 4 cas sur 18 il fait mieux que nous, sans signification. La médiane compte.
- **Peut-on déduire que le catalogue ZTF est « mauvais » ?** Non : il est fait pour la photométrie et la détection d’événements, pas pour 0,05″ d’astrométrie sur les astéroïdes. Il est correct à 0,1-0,2″, soit 0,1 à 0,2 pixel.
- **La comparaison est-elle faite aux mêmes objets ?** Oui dans la vue pose : 6 astéroïdes, tous deux appariés (18/18 au développement).

### Tuile « Seeing de la pose » (2,06″ · filtre zg · 6 astéroïdes)

*tuile* · identifiant `ch6-tuile-seeing`

**En une phrase.** Le flou de l’atmosphère le soir de la photo : une étoile ponctuelle s’étale sur environ 2 secondes d’arc, soit 2 pixels.

**Ce qui est calculé.** Valeur de l’en-tête SEEING de l’image (largeur à mi-hauteur des étoiles, en ″). Aucun calcul : le chiffre est copié.

**Formule.**

`FWHM_pixels = SEEING / 1,012 ; σ_PSF = FWHM / 2,3548`

| Symbole | Sens |
|---|---|
| 2,3548 | 2√(2 ln 2) : rapport FWHM / σ d’une gaussienne |

**Pas à pas, avec nos valeurs.**

1. Pose 19/12 zg : SEEING = 2,061″ ⇒ 2,061 / 1,012 = 2,037 pixels ⇒ σ_PSF = 0,865 pixel.
2. Pose 21/12 zg : 2,288″ ⇒ 2,261 pixels. Pose 21/12 zr : 2,115″ ⇒ 2,090 pixels.
3. Ce FWHM sert à construire le noyau gaussien du filtre adapté (5 × 5 pixels, rayon 2σ arrondi au-dessus) et la largeur de la fenêtre du centroïde.

**Algorithme : Seeing de l’en-tête FITS.** ZTF mesure la largeur typique des étoiles de la pose et l’écrit dans l’en-tête.

*Pourquoi lui :* Adapter le filtre à la largeur réelle de la pose augmente la détection ; c’est le principe du filtre adapté.

**Données.** source : en-tête de sciimg.fits (SEEING) → labo_images.json › poses[].seeing ; combien : 3 valeurs ; periode : 19 et 21/12/2025 ; nettoyage : aucun

**Preuve.**

- code : `pipeline/35_essai_images.py:53 — fwhm_px = SEEING / 1,012 passé à detecter()`
- code : `src/trajectoires/images.py:58-61 — noyau_gaussien(fwhm_px)`
- code : `pipeline/38_labo_images.py:85 — seeing recopié dans labo_images.json`
- test : `Aucun test : non prouvé par test.`
- sceau : non scellé (affichage).
- rejouer : `.venv/bin/python -c "from astropy.io import fits; print(fits.getheader('data/external/ztf/ztf_20251219524051_000520_zg_c11_o_q4_sciimg.fits')['SEEING'])"`
- résultat : `results/labo_images.json › poses[].seeing`

**Hypothèses.**

- Le seeing de l’en-tête est la largeur de la PSF au centre du quadrant : approximation, la PSF varie dans le champ.

**Limites.**

- Une seule valeur par pose ; la PSF réelle varie d’un bord à l’autre du quadrant.

**Questions du jury.**

- **Une étoile de 2 pixels de large est-elle bien échantillonnée ?** À la limite : le critère de Nyquist demande un FWHM d’au moins 2 pixels. C’est pourquoi un barycentre simple perd de la précision (0,073″ contre 0,038″ pour le centroïde fenêtré, 18 astéroïdes).
- **Le seeing change-t-il les résultats ?** Plausible, non quantifié : dans le test, les poses zr de seeing voisin de 2,0″ ont une erreur de validation croisée de 0,036 à 0,040″, alors que des poses zg de seeing 2,6 à 2,8″ en ont 0,067 à 0,069″. Le filtre et le seeing varient ensemble : on ne peut pas séparer les deux effets avec ces données (contre-exemple : 469-13-1 zr, seeing 2,90″, erreur 0,042″).
- **Le filtre est-il adapté à chaque pose ?** Oui : la largeur du noyau change avec le seeing de la pose (images.py:53).

### Tuile « Astéroïde le plus rapide » (14,8 ″/h · Cindygraber)

*tuile* · identifiant `ch6-tuile-asteroide-rapide`

**En une phrase.** L’astéroïde qui se déplace le plus vite dans le ciel pendant cette pose, en secondes d’arc par heure.

**Ce qui est calculé.** On demande à Horizons la position de l’astéroïde à l’instant de la pose puis une heure plus tard ; la différence donne la vitesse en RA (× cos Dec) et en Dec ; la tuile affiche la norme du plus rapide.

**Formule.**

`v = √( (Δα·cos δ·3600)² + (Δδ·3600)² ) par heure`

| Symbole | Sens |
|---|---|
| Δα, Δδ | variations de RA et de Dec en degrés entre t et t + 1 h |

**Pas à pas, avec nos valeurs.**

1. Pose 19/12 zg, Cindygraber : vitesse (RA, Dec) = (−6,493 ; −13,335) ″/h ⇒ √(6,493² + 13,335²) = 14,83″/h.
2. Pose 21/12 zg : Cindygraber 15,34″/h ; pose 21/12 zr : 15,41″/h.
3. Pendant une pose de 30 s, il parcourt 14,83 × 30 / 3 600 = 0,124″ = 0,12 pixel : la traînée est négligeable pour le développement. Dans le test, la vitesse monte à 44″/h (1997 AK12, 1988 CE2, 2000 WU69) : 0,37″ de traînée en 30 s.

**Algorithme : Différence finie de deux éphémérides Horizons (pas de 1 h).** Approche la dérivée de la position par un taux d’accroissement sur une heure.

*Pourquoi lui :* Suffisant pour un trajet quasi rectiligne sur une heure.

**Données.** source : labo_images.json › poses[].objets[].vitesse_as_h ; combien : 6 astéroïdes par pose ; periode : 19 et 21/12/2025 ; nettoyage : aucun

**Preuve.**

- code : `pipeline/35_essai_images.py:62-63,70 — deux requêtes Horizons à t et t + 1 h, vitesse en ″/h`
- code : `/Users/hugob/Dev/artifacts-pages/laboratoire/index.html:359,865 — speed() et choix du plus rapide`
- test : `Aucun test : non prouvé par test.`
- sceau : non scellé.
- rejouer : `.venv/bin/python pipeline/38_labo_images.py`
- résultat : `results/labo_images.json › poses[].objets[].vitesse_as_h`

**Hypothèses.**

- Le mouvement est uniforme sur une heure.

**Limites.**

- Aucune mesure d’effet de la traînée : le centroïde fenêtré gaussien suppose une source ponctuelle. Test non fait avec des traînées synthétiques (limite connue de docs/tournoi-images.md).

**Questions du jury.**

- **Pourquoi un tel chiffre intéresse-t-il l’erreur ?** Une erreur d’horloge de Δt crée une erreur v·Δt ; une traînée de v·30 s étale l’objet. Dans le test, les erreurs ne dépendent pas de la vitesse (0,0874″ au-dessus de 10″/h, 0,0864″ en dessous).
- **Les 44″/h du test sont-ils mesurés aussi bien ?** Médiane 0,087″ pour les objets de plus de 10″/h : oui en médiane. Un cas isolé (1997 AK12) donne 0,67″ à une pose, avec un S/N de 11,7.
- **La vitesse vient-elle de nous ?** Non : d’Horizons, donc de la vérité ; elle n’intervient pas dans notre mesure.

### Tuile « Détecter » (16 fausses détections · 74 % des étoiles G 19-20 retrouvées · ZTF : 71 %)

*tuile (première des trois étapes ; sert de bouton pour afficher le détail de la détection)* · identifiant `ch6-tuile-detecter`

**En une phrase.** Détecter, c’est trouver dans l’image les sources de lumière : à 4,5 fois le bruit, on retrouve 74 % des étoiles faibles de la pose choisie, et on se trompe environ 16 fois sur 3 144 détections.

**Ce qui est calculé.** Deux chiffres pour la pose choisie : le nombre de fausses détections (détections trouvées sur l’image retournée) et la part des étoiles Gaia de magnitude G entre 19 et 20 que le détecteur retrouve (à moins de 1,5 pixel), comparée à celle du catalogue ZTF.

**Formule.**

`S/N(pixel) = (D ⋆ k)(pixel) / √( (σ² ⋆ k²)(pixel) ) ; détection = maximum local de S/N sur 5 × 5 pixels avec S/N > 4,5 ; fausses détections = mêmes maxima sur −S/N`

| Symbole | Sens |
|---|---|
| D | image moins le fond du ciel (sep.Background) |
| k | noyau gaussien de la largeur de l’étoile de la pose (σ = FWHM / 2,3548), de somme 1, 5 × 5 pixels |
| ⋆ | convolution : on glisse k sur l’image et on additionne |
| σ | bruit local de l’image (sep.Background(...).rms()) |

**Pas à pas, avec nos valeurs.**

1. Pose 19/12/2025 zg : FWHM = 2,061 / 1,012 = 2,037 pixels ; σ_PSF = 0,865 pixel ; rayon du noyau = ⌈2 × 0,865⌉ = 2 ⇒ noyau 5 × 5 ; somme des carrés des poids = 0,1076 ; le bruit après filtrage est √0,1076 = 0,328 fois le bruit d’un pixel.
2. L’image est convoluée par k puis divisée par l’écart type du bruit filtré, ce qui donne une carte de rapport signal sur bruit (S/N).
3. On garde les maxima locaux de la carte au-dessus de 4,5 : 3 339 pics ; on retire ceux dont le pixel brut dépasse 80 % de la saturation (48 566) : 195 ⇒ 3 144 sources.
4. Les mêmes maxima de la carte −S/N au-dessus de 4,5 : 16 : ce sont les fausses détections (bruit symétrique : une source réelle n’a pas de jumeau négatif). 16 / 3 144 = 0,51 %.
5. Complétude : sur 484 étoiles Gaia de G 19 à 20 présentes dans le cadre, 74 % ont une détection à moins de 1,5 pixel (0,736), 71 % pour le catalogue ZTF (0,709). Pose du 21/12 zg : 52 % / 49 % ; pose du 21/12 zr : 97 % / 96 %.
6. Fausses détections par pose : 16, 15, 13 ; à comparer à 3 144, 2 402, 5 549 détections au total.

**Algorithme : Filtre adapté (matched filter) + maxima locaux sur carte de rapport signal sur bruit.** On cherche dans l’image des taches qui ressemblent à une étoile floue. Pour cela, on « glisse » sur l’image un petit modèle de l’étoile : là où l’image ressemble au modèle, la valeur est grande. On normalise par le bruit pour lire directement un nombre de fois le bruit (σ).

*Pourquoi lui :* Pour un signal de forme connue noyé dans un bruit blanc, c’est le détecteur linéaire de meilleur rapport signal sur bruit. Mesuré sur le développement : à 4,5 σ, 74 / 52 / 97 % des étoiles G 19-20 retrouvées contre 7 / 2 / 34 % pour SEP par défaut (voir fiche « Le tournoi de détection »).

| Alternative | Résultat | Pourquoi écartée |
|---|---|---|
| SEP, réglage par défaut (noyau 3×3, 5σ, 5 pixels connexes) | G 19-20 : 7 %, 2 %, 34 % ; astéroïdes 5/6, 4/6, 6/6 | exige 5 pixels connexes au-dessus du seuil : une source faible ne les a pas |
| Filtre adapté à 3,5σ | 86 %, 67 %, 97 % mais 755, 616, 504 fausses détections | 40 fois plus de fausses détections pour 0 à 15 points de complétude |

*Référence :* Turin, « An introduction to matched filters », IRE Transactions on Information Theory 6 (3), 311-329 (1960). Pour SEP : Barbary, « SEP: Source Extractor as a library », Journal of Open Source Software 1 (6), 58 (2016) ; Bertin et Arnouts, A&AS 117, 393 (1996).

**Données.** source : Images ZTF du développement ; étoiles Gaia DR3 (G < 21) pour la complétude ; results/tournoi_images.json et labo_images.json. ; combien : 3 poses ; 2 402 à 5 549 sources par pose. ; periode : 19 et 21/12/2025 ; nettoyage : bord de 10 pixels exclu ; pics saturés (> 80 %) exclus ; centroïde fenêtré non convergé (écart > 1,5 pixel) : on garde la position du pic.

**Preuve.**

- code : `src/trajectoires/images.py:58-61 — noyau_gaussien`
- code : `src/trajectoires/images.py:191-198 — carte_snr : convolution et normalisation par le bruit filtré`
- code : `src/trajectoires/images.py:201-218 — detecter : maxima locaux, comptage sur l’image inversée, saturation, winpos`
- code : `pipeline/39_tournoi_images.py:119-129 — complétude et fausses détections de chaque détecteur`
- test : `tests/test_configs.py::test_le_candidat_retenu_du_tournoi_est_la_chaine_de_developpement — le candidat « retenu » du tournoi est le filtre adapté à 4,5σ de la chaîne`
- test : `Aucun test unitaire de detecter() : non prouvé par test.`
- sceau : images.py est scellé par le préenregistrement du test (empreinte 4080d1ed…) ; le tournoi (script 39) n’est pas scellé (exploratoire).
- rejouer : `.venv/bin/python pipeline/39_tournoi_images.py (réécrit results/tournoi_images.json ; lit le cache).`
- résultat : `results/tournoi_images.json › poses[].detection ; results/labo_images.json › poses[].seuils, completude`

**Hypothèses.**

- Le bruit est à peu près blanc et gaussien après soustraction du fond : sinon le filtre n’est plus optimal.
- L’étoile est ponctuelle et sa forme est proche d’une gaussienne de largeur SEEING : approximation de la PSF réelle.
- Le bruit est symétrique autour de zéro : une détection sur l’image inversée est une fausse alerte. Elle ne compte pas les artefacts uniquement positifs (rayons cosmiques, pixels chauds).

**Limites.**

- Les fausses détections sont un minimum : les défauts à signe positif ne sont pas dans l’image inversée.
- La complétude est mesurée sur des étoiles, pas sur des astéroïdes, et en magnitude G de Gaia, différente de la bande zg ou zr : ce qui explique que la même magnitude G se retrouve moins bien en zg (52 %) qu’en zr (97 %).
- Le catalogue ZTF a son propre seuil, inconnu ici : « 74 contre 71 % » compare deux points de fonctionnement différents, pas deux détecteurs à fausses alertes égales (celles de ZTF sont non mesurables).

**Questions du jury.**

- **Peut-on dire que votre détecteur bat ZTF ?** Pas strictement. 74 contre 71 % (pose 1) est un écart faible, et le taux de fausses détections de ZTF n’est pas mesurable : on ne compare pas à fausses alertes égales. La conclusion honnête : à 4,5 σ nous faisons au moins aussi bien que ZTF en complétude, en connaissant notre taux de fausses alertes (0,5 %).
- **Le seuil 4,5σ a-t-il été choisi en regardant les astéroïdes ?** Le code et la doc disent que non : seuil fixé sur l’image inversée (≈ 0,5 % de fausses détections). Aucune trace ne permet de le vérifier (pas de préenregistrement du développement) ; le seuil a été écrit dans le script 35 le jour du développement.
- **La détection est-elle optimale pour un astéroïde qui bouge ?** Non : le filtre est celui d’une source ponctuelle. À 15″/h, la traînée en 30 s est de 0,12″ (0,12 pixel) : négligeable ; à 44″/h : 0,37″, non testé séparément.
- **Pourquoi 74, 52 et 97 % selon la pose ?** Les deux premières poses sont en filtre zg (bleu-vert), où une étoile rouge de G donné est plus faible ; la 3e est en zr. La complétude à G donné dépend donc de la couleur des étoiles et du filtre. Non quantifié séparément.

### Complétude selon la magnitude G

*pour aller plus loin (étape « Détecter », graphique de gauche)* · identifiant `ch6-completude`

**En une phrase.** Pour chaque brillance d’étoile, la courbe montre la part des étoiles réellement présentes que l’on retrouve ; au-delà de la magnitude 19, on en perd de plus en plus, et notre courbe (trait plein, bleu) suit de près celle du catalogue ZTF (pointillés, orange), un peu au-dessus aux magnitudes faibles.

**Ce qui est calculé.** On prend les étoiles Gaia (positions propagées à la date de la pose), on les place dans l’image grâce au WCS, et pour chaque tranche de 0,5 magnitude on compte la part des étoiles qui ont une détection à moins de 1,5 pixel. Même calcul pour le catalogue de ZTF.

**Formule.**

`complétude(G) = #{ étoiles de la tranche G avec une détection à ≤ 1,5 px } / #{ étoiles Gaia de la tranche dans le cadre (marge 30 px) }`

| Symbole | Sens |
|---|---|
| G | magnitude de Gaia (bande large visible), ici de 14 à 21 par tranches de 0,5 |
| 1,5 px | rayon de recherche (configs/labo_images.json › rayon_completude_px) |

**Pas à pas, avec nos valeurs.**

1. Pose 19/12 zg : 33 étoiles Gaia dans la tranche 14-14,5 (milieu 14,25) ; 97 % retrouvées par nous et par ZTF.
2. Tranche 19,5-20 (milieu 19,75) : 267 étoiles Gaia ; 59,6 % retrouvées par nous (≈ 159) comme par ZTF.
3. Tranche 19-19,5 (milieu 19,25) : 217 étoiles ; nous 90,8 %, ZTF 84,8 %.
4. Contrôle avec la table du tournoi : G 19-20 = (217 × 0,908 + 267 × 0,596) / 484 = 0,736, soit les 74 % de la tuile.
5. Tranche 20,5-21 : 422 étoiles ; nous 33,4 %, ZTF 34,4 % : au-delà de G ≈ 20, les deux chaînes décrochent ensemble.
6. Pose 21/12 zr : 96 à 98 % jusqu’à G 20 ; 83 % (nous) contre 72 % (ZTF) en 20,5-21 : la pose rouge est plus profonde.

**Algorithme : Complétude par tranche de magnitude avec étoiles Gaia comme vérité.** Utiliser un catalogue plus profond et indépendant (Gaia) pour dire combien d’étoiles réelles on rate. Les milliers d’étoiles du champ donnent une courbe lisse.

*Pourquoi lui :* Les astéroïdes ne sont que 6 par pose : trop peu pour une courbe. Les étoiles, nombreuses, fournissent la statistique ; c’est la complétude du détecteur pour des sources ponctuelles.

| Alternative | Résultat | Pourquoi écartée |
|---|---|---|
| Injection-récupération de sources synthétiques | non fait | plus propre (couleur et position contrôlées) mais non réalisé ; annoncé au protocole |

**Données.** source : labo_images.json › poses[].completude (n, nous, ztf par tranche) ; étoiles Gaia DR3 G < 21 ; catalogue psfcat ZTF. ; combien : 14 tranches de 0,5 mag par pose ; entre 33 et 424 étoiles par tranche. ; periode : 19 et 21/12/2025 ; nettoyage : étoiles à moins de 30 pixels du bord exclues.

**Preuve.**

- code : `pipeline/38_labo_images.py:39-47 — tranches de magnitude, plus proche détection (cKDTree) à ≤ rayon_completude_px`
- code : `/Users/hugob/Dev/artifacts-pages/laboratoire/index.html:890-897 — drawCompl : courbes nous (disque, plein) et ZTF (carré, pointillé)`
- code : `configs/labo_images.json — magnitudes {min 14, max 21,01, pas 0,5}, rayon_completude_px = 1,5, marge_bord_px = 30, gaia_g_max_completude = 21`
- test : `tests/test_configs.py::test_config_valide_et_sourcee[labo_images] — le schéma de la config est valide et sourcé`
- test : `Aucun test des résultats : non prouvé par test.`
- sceau : non scellé (exploratoire).
- rejouer : `.venv/bin/python pipeline/38_labo_images.py`
- résultat : `results/labo_images.json › poses[].completude`

**Hypothèses.**

- Les étoiles Gaia au-delà de G ≈ 20,7 sont elles-mêmes incomplètes : la courbe y est à interpréter avec prudence.
- Un détecteur qui retrouve une étoile Gaia à moins de 1,5 pixel l’a « trouvée » : les étoiles très proches d’une autre peuvent être appariées à tort.

**Limites.**

- La complétude mesurée est celle des étoiles, pas des astéroïdes. Les astéroïdes laissent une traînée.
- La magnitude G n’est pas la magnitude dans le filtre de la pose ; la couleur de l’étoile joue.
- 3 poses d’un même quadrant : pas de statistique sur d’autres champs ou densités.

**Questions du jury.**

- **Pourquoi la courbe ZTF est-elle parfois au-dessus de la nôtre ?** Pour G < 18, les deux sont à 95-100 % et la différence est du bruit (ex. G 16,25, pose 1 : 96,0 % pour nous, 98,7 % pour ZTF). Sur les poses zg, nous sommes au-dessus de G 19 à 20,5 (égalité à 19,75 en pose 1). Sur la pose zr, ZTF est un peu au-dessus entre G 18 et 19,5 (0,2 à 2 points : 98,1 % contre 96,8 % à 19,25 par exemple) puis nous le dépassons : 97,0 contre 93,6 % à 19,75, 96,0 contre 86,9 % à 20,25, 83,2 contre 71,9 % à 20,75. Aucun test de significativité n’est fait.
- **Comment sait-on que la complétude des étoiles s’applique aux astéroïdes ?** On ne le sait pas : c’est une hypothèse. Un astéroïde en mouvement est légèrement étalé (0,12″ de traînée à 15″/h, 0,37″ à 44″/h), donc un peu moins détectable qu’une étoile de même magnitude. Les astéroïdes trouvés (18/18 au développement ; 97/118 au test) sont brillants (V < 19,5).
- **Que vaut la comparaison avec le catalogue ZTF ?** Elle suppose que le catalogue ZTF est jugé à son seuil par défaut. Son seuil de S/N n’est pas connu ici : si ZTF coupait plus haut, il serait moins complet par choix, avec moins de fausses détections. Nous n’avons pas le moyen de mesurer ses fausses détections.

### Fausses détections selon le seuil (échelle logarithmique, « retenu : 4,5 σ »)

*pour aller plus loin (étape « Détecter », graphique de droite)* · identifiant `ch6-fausses-detections-seuil`

**En une phrase.** Plus on baisse le seuil (le nombre de fois le bruit qu’un signal doit dépasser), plus on trouve de faux astres : on compte les fausses détections sur une image retournée, où il ne reste que du bruit, et on retient 4,5 σ.

**Ce qui est calculé.** Pour chaque seuil de 3,5 à 6 σ : le nombre de maxima de la carte −S/N au-dessus du seuil. Le bruit est symétrique : tout pic positif a un jumeau négatif en nombre ; une vraie source n’en a pas.

**Formule.**

`fausses(s) = #{ maxima locaux 5×5 de (−S/N) avec −S/N > s } ; taux(s) = fausses(s) / détections(s)`

| Symbole | Sens |
|---|---|
| s | seuil de détection en σ (nombre de fois le bruit) |
| −S/N | la carte signal sur bruit retournée : les creux deviennent des pics |

**Pas à pas, avec nos valeurs.**

1. Pose 19/12 zg, 3 144 détections à 4,5 σ : fausses détections à 3,5 σ : 755 ; 4,0 : 101 ; 4,5 : 16 ; 5,0 : 6 ; 5,5 : 4 ; 6,0 : 4.
2. Taux de fausses détections = fausses / détections : 755 / 5 347 = 14,1 % à 3,5 σ ; 101 / 3 799 = 2,7 % à 4,0 σ ; 16 / 3 144 = 0,51 % à 4,5 σ ; 6 / 2 745 = 0,22 % à 5,0 σ.
3. Comparaison avec un bruit gaussien indépendant : P(Z > 4,5) = 3,4×10⁻⁶ ; sur 3 072 × 3 080 = 9,46 millions de pixels cela donnerait 32 pics à 4,5 σ si les pixels étaient indépendants ; à 3,5 σ : 2 201 ; à 4 σ : 300 ; à 5 σ : 2,7 ; à 5,5 σ : 0,2 ; à 6 σ : 0,01. Observé : 16 ; 755 ; 101 ; 6 ; 4 ; 4.
4. Lecture : aux seuils bas, le comptage observé est de 2 à 3 fois plus faible que le calcul gaussien indépendant (les pixels sont corrélés par le filtre et seuls les maxima locaux comptent). Aux seuils élevés (≥ 5 σ), le comptage plafonne à 4-6 : un plancher d’artefacts négatifs (non gaussiens), pas du bruit.
5. Pose 21/12 zg, seuils 3,5 ; 4 ; 4,5 ; 5 ; 5,5 ; 6 : 616 ; 77 ; 15 ; 6 ; 4 ; 3. Pose 21/12 zr : 504 ; 65 ; 13 ; 6 ; 3 ; 2.
6. Choix de 4,5 σ : compromis entre 4,0 (101 fausses, 2,7 %) et 5,0 (6 fausses mais 399 détections de moins à la pose 1 : 3 144 → 2 745). Le seuil retenu est celui du « 0,5 % ». Aucune règle chiffrée n’en fait un optimum.

**Algorithme : Estimation du taux de fausses alertes par détection sur l’image inversée.** On exécute le détecteur sur l’image multipliée par −1. Comme le bruit est symétrique, les « détections » obtenues ne peuvent pas être de vraies étoiles : on obtient directement le nombre de fausses détections attendues dans l’image normale.

*Pourquoi lui :* Permet de fixer le seuil sans regarder les astéroïdes ni la vérité : seul le bruit sert. C’est une pratique courante pour estimer la contamination d’un catalogue de détections.

| Alternative | Résultat | Pourquoi écartée |
|---|---|---|
| Seuil fixe à 5σ (usage courant) | 6 fausses (pose 1) mais 399 détections de moins | perd des étoiles faibles pour gagner 10 fausses détections |
| Seuil à 3,5σ | 755 / 616 / 504 fausses, +0 à +15 points de complétude | multiplie les fausses détections par 39 à 47 |

*Référence :* Bertin et Arnouts, « SExtractor: Software for source extraction », A&AS 117, 393 (1996) pour la détection ; l’usage de l’image inversée pour estimer la contamination est une pratique courante, sans référence unique retenue ici.

**Données.** source : labo_images.json › poses[].seuils (seuil, detections, faux) ; tournoi_images.json pour les valeurs à 3,5 et 4,5 σ. ; combien : 6 seuils × 3 poses. ; periode : 19 et 21/12/2025 ; nettoyage : bord de 10 pixels exclu ; saturation exclue des détections (pas des fausses : le comptage inversé porte sur toute l’image).

**Preuve.**

- code : `src/trajectoires/images.py:207-211 — pics() et comptage n_faux sur −snr`
- code : `pipeline/38_labo_images.py:48-51 — boucle sur les seuils de configs/labo_images.json (3,5 à 6,0)`
- code : `/Users/hugob/Dev/artifacts-pages/laboratoire/index.html:898-906 — drawSeuil : échelle logarithmique, trait « retenu »`
- code : `configs/labo_images.json — seuils_detection = [3,5 ; 4 ; 4,5 ; 5 ; 5,5 ; 6]`
- test : `tests/test_configs.py::test_config_dit_la_meme_chose_que_le_script_et_le_prereg[images_dev] — detection.seuil_sigma = 4,5 est l’argument de I.detecter dans le script 35`
- sceau : seuil 4,5 σ scellé via le script 35 (empreinte) ; le balayage des seuils (script 38) n’est pas scellé.
- rejouer : `.venv/bin/python pipeline/38_labo_images.py`
- résultat : `results/labo_images.json › poses[].seuils`

**Hypothèses.**

- Le bruit de l’image est symétrique : vrai pour du bruit de lecture et de photons à fond soustrait, faux pour les défauts positifs seuls.
- Les fausses détections d’une image inversée ont la même loi que celles d’une image normale.

**Limites.**

- Les rayons cosmiques, pixels chauds, traînées de satellites et reflets sont positifs : ils échappent à l’image inversée. Les 16 fausses détections sont un minimum.
- Les 4 à 6 fausses détections qui restent à 5-6 σ montrent que des artefacts non gaussiens existent : ils pèsent à tout seuil.
- Le taux est calculé par image entière ; il peut être bien plus élevé près des étoiles brillantes.

**Questions du jury.**

- **Qu’est-ce qui prouve que 4,5 σ n’a pas été choisi pour le résultat final ?** Seule la déclaration (doc et commentaire du code : « seuil 4,5 choisi sur l’image inversée (≈ 0,5 % de fausses détections) ») ; le dépôt ne conserve pas de trace antérieure. Le test préenregistré a gelé 4,5 σ avant de voir les images de test, donc il ne peut plus avoir été ajusté sur elles.
- **Pourquoi les comptages ne suivent-ils pas la loi gaussienne ?** Parce que le filtre corrèle les pixels voisins et que seuls les maxima locaux sont comptés (donc moins de pics que de pixels), et parce que des artefacts non gaussiens fixent un plancher d’environ 4-6 pics. Les comptages à 3,5 et 4 σ sont 3 fois en dessous du calcul gaussien ; ce rapport n’est pas modélisé ici.
- **16 fausses détections sur 3 144 : est-ce négligeable pour l’astrométrie ?** Elles ne comptent que si elles tombent à moins de 4″ d’un astéroïde attendu : probabilité par objet ≈ π × 16 × (16 / 9,7×10⁶ arcsec²) ≈ 8×10⁻⁵ par image. Négligeable devant les vraies sources voisines (1,6 % à 4″). Les vraies étoiles voisines sont le vrai risque de fausse association.
- **Pourquoi une échelle logarithmique ?** Les comptages vont de 755 à 4 : l’échelle linéaire écraserait les seuils élevés. Le tracé logarithmique montre la chute rapide et le palier.

### Le tournoi de détection, pose du … (tableau des 5 candidats et de la base ZTF)

*pour aller plus loin (étape « Détecter », tableau)* · identifiant `ch6-tournoi-detection`

**En une phrase.** On a mis en concurrence cinq façons de détecter les étoiles sur les mêmes images ; le tableau donne pour chacune la part d’étoiles retrouvées, le nombre de fausses détections, les astéroïdes trouvés et le temps de calcul.

**Ce qui est calculé.** Pour chaque candidat : complétude des étoiles Gaia par tranche de 1 magnitude (G 17-18 à 20-21), nombre de détections sur l’image inversée, astéroïdes connus retrouvés à moins de 4 pixels, durée de calcul. Le catalogue ZTF est ajouté comme base (ses fausses détections ne sont pas mesurables).

**Formule.**

`mêmes cas pour tous les candidats ; complétude = trouvées / présentes (≤ 1,5 px) ; astéroïdes trouvés = #{ détection à < 4 px de la vérité } / 6`

| Symbole | Sens |
|---|---|
| candidat | un détecteur : SEP 3×3 5σ, SEP 3×3 3σ, SEP noyau PSF 5σ, filtre adapté 4,5σ, filtre adapté 3,5σ |

**Pas à pas, avec nos valeurs.**

1. Pose 19/12 zg, complétude G 19-20 : SEP défaut 5σ : 6,8 % ; SEP 3σ : 24,2 % ; SEP noyau PSF 5σ : 5,2 % ; filtre adapté 4,5σ (retenu) : 73,6 % ; filtre adapté 3,5σ : 85,5 % ; catalogue ZTF : 70,9 %.
2. Fausses détections : 3 ; 3 ; 3 ; 16 ; 755 ; non mesurable. Astéroïdes trouvés : 5/6 ; 6/6 ; 4/6 ; 6/6 ; 6/6 ; 6/6. Temps : 0,88 ; 0,85 ; 0,93 ; 3,03 ; 3,40 secondes.
3. Pose 21/12 zg : G 19-20 : 2,3 ; 8,9 ; 1,9 ; 52,1 ; 66,7 ; ZTF 49,2 %. Pose 21/12 zr : 34,0 ; 78,5 ; 26,7 ; 96,9 ; 97,1 ; ZTF 95,7 %.
4. Pourquoi 4,5 σ : de 4,5 à 3,5 σ, la complétude G 19-20 gagne 11,9 points (pose 1), 14,6 (pose 2) mais 0,2 (pose 3) ; les fausses détections sont multipliées par 47, 41 et 39 (755/16 ; 616/15 ; 504/13).
5. Ce qui explique l’écart avec SEP : SEP ne garde une source que si elle a au moins 5 pixels connexes au-dessus du seuil. Une étoile faible de 2 pixels de large n’en a pas 5. Notre détecteur garde les maxima de la carte S/N sans exiger de surface.
6. Attention : SEP avec un noyau de la largeur de la PSF fait aussi mal (5 %) que SEP avec le noyau 3×3 par défaut (7 %). Ce n’est donc pas le filtre en lui-même, mais l’abandon de la contrainte de 5 pixels connexes qui produit le gain. Aucun candidat n’isole ce facteur (SEP avec une surface minimale de 1 n’a pas été essayé).

**Algorithme : Tournoi de candidats sur les mêmes cas, avec une ablation par facteur.** Chaque variante est jugée sur les mêmes étoiles et les mêmes astéroïdes, avec les mêmes métriques ; on choisit la gagnante selon la complétude à fausses détections contrôlées.

*Pourquoi lui :* Le choix d’un détecteur ne doit pas se faire sur une impression : 5 candidats sont mis face à face sur 3 poses, avec une base (le catalogue ZTF). Le tournoi est mené sur le développement seulement, pour ne pas toucher au test.

| Alternative | Résultat | Pourquoi écartée |
|---|---|---|
| SEP défaut 5σ | 6,8 / 2,3 / 34,0 % (G 19-20) | seuil à 5 pixels connexes |
| SEP défaut 3σ | 24 / 9 / 79 %, 3 / 8 / 7 fausses | toujours très en dessous du filtre adapté à 4,5σ (74 / 52 / 97 %) |
| SEP noyau PSF 5σ | 5,2 / 1,9 / 26,7 % | même contrainte de surface |
| Filtre adapté 3,5σ | 86 / 67 / 97 %, mais 755 / 616 / 504 fausses | fausses détections × 39 à 47 |

*Référence :* Barbary 2016 (SEP, JOSS 1 (6), 58) ; Bertin et Arnouts 1996 (SExtractor).

**Données.** source : results/tournoi_images.json › poses[].detection (le fichier de la page tournoi_images.json lui est identique). ; combien : 5 candidats + 1 base × 3 poses ; 6 astéroïdes par pose. ; periode : 19 et 21/12/2025 ; nettoyage : mêmes images pour tous ; pas de filtre de saturation dans le comptage SEP (seule la chaîne retenue en applique un).

**Preuve.**

- code : `pipeline/39_tournoi_images.py:40-55 — det_sep, det_filtre, candidat : les 5 détecteurs`
- code : `pipeline/39_tournoi_images.py:117-129 — complétude, fausses détections, astéroïdes trouvés, temps`
- code : `configs/tournoi_images.json — liste des détecteurs, graine 7, complétude (magnitudes 17-20, rayon 1,5 px, astéroïde 4 px)`
- code : `/Users/hugob/Dev/artifacts-pages/laboratoire/index.html:940-960 — vueTournois (sous-onglet « détecter »)`
- test : `tests/test_configs.py::test_le_candidat_retenu_du_tournoi_est_la_chaine_de_developpement — un seul candidat est « retenu » : le filtre adapté, au seuil de la chaîne`
- sceau : non scellé (exploratoire, développement uniquement).
- rejouer : `.venv/bin/python pipeline/39_tournoi_images.py (réécrit results/tournoi_images.json ; ≈ quelques minutes depuis le cache).`
- résultat : `results/tournoi_images.json`

**Hypothèses.**

- Les candidats sont comparés dans leur « réglage naturel » : SEP au réglage par défaut de ses auteurs, le filtre avec son seuil ; aucun balayage fin des paramètres de SEP (par exemple minarea) n’a été fait.

**Limites.**

- Les fausses détections de SEP comptent des objets (régions connexes), celles du filtre des maxima : deux unités différentes, comparées dans une même colonne.
- Trois poses d’un seul champ, sans intervalle de confiance : l’avantage est net (74 contre 7 %), mais les écarts fins (74 contre 71 % pour ZTF) ne sont pas significatifs.
- Le chiffre de la doc « 80 % de complétude » contre « 71 % pour ZTF » (docs/chaine-images.md) n’est pas retrouvé (74 / 52 / 97 % ; ZTF 71 / 49 / 96 %).

**Questions du jury.**

- **Le tournoi compare-t-il bien le filtre adapté ou la suppression de minarea ?** Les deux à la fois : le candidat « SEP noyau PSF 5σ » est aussi un filtre adapté (noyau gaussien) mais garde minarea = 5 ; il fait 5,2 % contre 73,6 % pour le nôtre. La différence vient donc au moins en grande partie de la contrainte de 5 pixels, pas du filtre. Le texte de la doc (« pourquoi le filtre adapté gagne ») attribue le gain au filtre ; l’expérience ne le sépare pas.
- **Pourquoi SEP à 3σ a-t-il autant de fausses détections que SEP à 5σ ?** 3 ; 8 ; 7 dans les deux cas : le comptage porte sur des régions d’au moins 5 pixels connexes dans l’image inversée, ce qui élimine le bruit gaussien ; il reste des artefacts à fort signal, indépendants du seuil. Interprétation non vérifiée.
- **Le temps de calcul est-il un critère ?** Marginal : 3 secondes pour le filtre adapté contre 0,9 s pour SEP (une pose de 9,5 millions de pixels). Non retenu comme critère.
- **Pourquoi ne pas avoir comparé sur les images de test ?** Pour ne pas faire du test un second développement : choisir une variante après avoir vu leurs résultats biaiserait le verdict (docs/tournoi-images.md).

### Tuile « Centrer » (0,038″ · erreur médiane · pixel le plus brillant : 0,319″)

*tuile (deuxième des trois étapes)* · identifiant `ch6-tuile-centrer`

**En une phrase.** Centrer, c’est trouver le centre exact d’une tache lumineuse, à une fraction de pixel : notre méthode est 8 fois plus précise que de prendre simplement le pixel le plus brillant.

**Ce qui est calculé.** Médiane, sur les 18 astéroïdes des 3 poses du développement, de l’erreur contre Horizons quand on utilise le centroïde retenu (fenêtré gaussien), à comparer au pixel le plus brillant. La page affiche la valeur « réunie » des 3 poses.

**Formule.**

`rapport = 0,3186″ / 0,0378″ = 8,4 ; page : 8 fois`

| Symbole | Sens |
|---|---|
| centroïde | position du centre d’une tache lumineuse, calculée avec une précision très inférieure au pixel |

**Pas à pas, avec nos valeurs.**

1. Médiane sur 18 astéroïdes : pixel le plus brillant 0,3186″ ; barycentre 5×5 : 0,0734″ ; fenêtré gaussien : 0,0378″ ; ajustement gaussien 2D : 0,0378″.
2. Rapport naïf / retenu = 0,3186 / 0,0378 = 8,43 ; la page arrondit à « 8 fois ».
3. Sur les étoiles tenues à l’écart (même calibration de degré 3 pour tous) : 0,41 ; 0,41 ; 0,40 (naïf) contre 0,049 ; 0,055 ; 0,033 (fenêtré) selon la pose.

**Algorithme : Centroïde fenêtré gaussien itératif (sep.winpos) : voir la fiche « Erreur médiane du centroïde ».** Calcule le centre d’une tache en pondérant les pixels par la lumière qu’ils portent et par une cloche gaussienne centrée sur la position courante, puis recommence jusqu’à convergence.

*Pourquoi lui :* Précision identique à l’ajustement gaussien 2D (0,0378″ les deux) pour 55 fois moins de temps de calcul mesuré (une exécution : 0,073 s contre 3,99 s pour 3 144 sources).

| Alternative | Résultat | Pourquoi écartée |
|---|---|---|
| Pixel le plus brillant | 0,319″ | erreur de quantification : un pixel entier |

*Référence :* Bertin et Arnouts, A&AS 117, 393 (1996) pour la position fenêtrée (XWIN) ; Barbary 2016 pour sep.winpos.

**Données.** source : results/tournoi_images.json › poses[].centroide ; combien : 18 astéroïdes (3 poses × 6) ; environ 950 étoiles de calibration par pose. ; periode : 19 et 21/12/2025 ; nettoyage : voir la fiche des centroïdes

**Preuve.**

- code : `src/trajectoires/images.py:214-217 — winpos puis rejet si flag ≠ 0 ou décalage > 1,5 px`
- code : `pipeline/39_tournoi_images.py:62-99 — les 4 centroïdes`
- code : `/Users/hugob/Dev/artifacts-pages/laboratoire/index.html:957-960,970-974 — tuile « Centrer » et phrase constat`
- test : `Aucun test unitaire du centroïde : non prouvé par test.`
- sceau : non scellé (exploratoire).
- rejouer : `.venv/bin/python pipeline/39_tournoi_images.py`
- résultat : `results/tournoi_images.json › poses[].centroide`

**Hypothèses.**

- La source est ponctuelle et symétrique : ce n’est plus vrai pour une traînée.

**Limites.**

- Le gain 8× compare à une méthode volontairement naïve : le vrai rival est l’ajustement gaussien 2D (égalité).

**Questions du jury.**

- **Le rapport 8 est-il un résultat honnête ?** C’est un rapport à une base volontairement naïve, utile pour la pédagogie ; il reflète surtout la quantification du pixel entier (médiane 0,41 pour les étoiles = la distance médiane d’un point au centre de son pixel, soit 0,399 pixel). Le résultat qui compte est l’égalité avec l’ajustement gaussien 2D.
- **Pourquoi les poses ne donnent-elles pas le même chiffre ?** Le seeing, le filtre et le bruit varient : étoiles 0,049 ; 0,055 ; 0,033″ selon la pose.
- **Que se passe-t-il pour une source mêlée ?** Le centroïde fenêtré peut diverger (avertissement dans la documentation de sep) ; le code rejette si le décalage dépasse 1,5 pixel et garde alors le pixel du pic : 3 à 4 sources par pose, soit 0,1 %.

### Erreur médiane du centroïde, contre JPL

*pour aller plus loin (étape « Centrer », graphique à barres)* · identifiant `ch6-centroides`

**En une phrase.** Quatre façons de trouver le centre d’une étoile ou d’un astéroïde sont comparées : plus la barre est courte, plus la méthode est juste ; la méthode retenue (fenêtré gaussien) fait aussi bien que la plus coûteuse (ajustement gaussien 2D).

**Ce qui est calculé.** Pour chaque méthode, depuis les mêmes positions de départ : médiane de l’erreur sur les 18 astéroïdes contre Horizons, après calibration de degré 3. Sous la barre : médiane sur les étoiles tenues à l’écart (validation croisée) pour la pose choisie.

**Formule.**

`fenêtré : x_{n+1} = Σ w_i · x_i · I_i / Σ w_i · I_i, avec w_i = exp(−|p_i − x_n|² / 2σ²), dans un cercle de rayon 4σ ; σ = FWHM / 2,3548 ; arrêt à convergence`

| Symbole | Sens |
|---|---|
| I_i | valeur du pixel i (image moins le fond) |
| w_i | poids gaussien : un pixel proche de la position courante compte plus |
| σ | σ_PSF de la pose, 0,865 pixel pour la pose du 19/12 |

**Pas à pas, avec nos valeurs.**

1. Exemple réel : Cindygraber, pose du 19/12. Le pic de la carte S/N est le pixel (2680 ; 1991) FITS, S/N = 163,1. winpos converge vers (2679,909 ; 1991,319) : décalage de 0,33 pixel par rapport au pic.
2. Sur la pose 1 : décalage médian 0,38 pixel entre pic et position fenêtrée ; 4 sources sur 3 144 sont rejetées (décalage > 1,5 pixel ou drapeau) et gardent la position du pic.
3. Résultats sur les astéroïdes (médiane de 18) : pixel brillant 0,3186″ ; barycentre 5 × 5 (pixels négatifs mis à zéro, poids = flux) 0,0734″ ; fenêtré 0,0378″ ; ajustement gaussien 2D (moindres carrés de Levenberg-Marquardt, fenêtre 9×9, 5 paramètres) 0,0378″.
4. Étoiles tenues à l’écart, pose 19/12 : 0,4109 ; 0,0811 ; 0,0493 ; 0,0496 (dans le même ordre). Pose 21/12 zg : 0,414 ; 0,0988 ; 0,0553 ; 0,0555. Pose 21/12 zr : 0,4019 ; 0,0669 ; 0,0333 ; 0,0324.
5. Rapport barycentre / fenêtré : 1,65 ; 1,79 ; 2,0 sur les étoiles ; 1,94 sur les astéroïdes.
6. Temps (une exécution de ma part, 3 144 sources) : fenêtré 0,073 s ; ajustement gaussien 2D 3,99 s : ×55.

**Algorithme : Centroïde fenêtré gaussien itératif (sep.winpos / XWIN de SExtractor).** Au lieu de moyenner tous les pixels (le barycentre, qui pèse autant les pixels de bord, bruités, que le cœur), on pèse chaque pixel par une cloche gaussienne de la largeur de l’étoile, centrée sur la position courante, et on itère. Le bruit des bords pèse peu.

*Pourquoi lui :* Même précision que l’ajustement gaussien 2D, sans ajustement itératif non linéaire coûteux : 0,0378″ pour les deux (étoiles 0,049 / 0,055 / 0,033 contre 0,050 / 0,056 / 0,032). Deux fois moins d’erreur que le barycentre.

| Alternative | Résultat | Pourquoi écartée |
|---|---|---|
| Pixel le plus brillant | 0,319″ (étoiles 0,41″) | résolution d’un pixel entier ; équivaut à la distance médiane d’un point au centre de son pixel (0,399 px × 1,012) |
| Barycentre 5 × 5 | 0,073″ (étoiles 0,081 / 0,099 / 0,067) | poids égaux entre bord et cœur : bruit de fond amplifié |
| Ajustement gaussien 2D | 0,0378″ (égal) | 55 fois plus lent (une mesure) ; peut échouer à converger |

*Référence :* Bertin et Arnouts, A&AS 117, 393 (1996) ; Barbary, JOSS 1 (6), 58 (2016) ; pour la précision d’une position sur matrice de pixels : King, PASP 95, 163 (1983).

**Données.** source : results/tournoi_images.json › poses[].centroide (etoiles_mediane, asteroides, asteroides_mediane). ; combien : 18 astéroïdes ; environ 950 étoiles tenues à l’écart par pose (validation croisée à 5 plis). ; periode : 19 et 21/12/2025 ; nettoyage : mêmes positions de départ (pics arrondis du détecteur retenu) pour les 4 méthodes ; rejet des décalages > 1,5 px.

**Preuve.**

- code : `pipeline/39_tournoi_images.py:62-99 — c_pic, c_barycentre (r = 2), c_fenetre (sep.winpos), c_gauss (scipy.optimize.least_squares, méthode lm, r = 4)`
- code : `pipeline/39_tournoi_images.py:138-153 — évaluation : validation croisée sur étoiles puis astéroïdes, degré 3 fixé`
- code : `/Users/hugob/Dev/artifacts-pages/laboratoire/index.html:961-965 — barres des centroïdes`
- code : `configs/tournoi_images.json — centroides {barycentre_demi_px 2, gauss_demi_px 4, rejet_px 1,5, degre_calibration 3}`
- test : `Aucun test unitaire : non prouvé par test.`
- sceau : non scellé (exploratoire). Le centroïde retenu est celui de images.py:214-217, scellé.
- rejouer : `.venv/bin/python pipeline/39_tournoi_images.py`
- résultat : `results/tournoi_images.json`

**Hypothèses.**

- Le meilleur centroïde pour une étoile l’est pour un astéroïde : vrai tant que la traînée est négligeable (≤ 0,12 pixel pour le développement).
- Les positions de départ identiques n’avantagent aucune méthode.

**Limites.**

- 18 astéroïdes : un écart de 0,0378 à 0,0378″ prouve l’égalité à cette précision, pas au-delà.
- Un centroïde fenêtré peut échouer pour des sources mêlées ou à traînée (docs/tournoi-images.md, « Ce que le tournoi ne dit pas encore »).
- La doc écrit « environ 20 fois moins de calcul » et « aucun échec de convergence possible » : la durée n’est pas dans les résultats (ma mesure : ×55) et le centroïde fenêtré peut échouer (sa documentation le dit) ; le code rejette 3 à 4 cas par pose.

**Questions du jury.**

- **Pourquoi l’égalité exacte 0,0378 / 0,0378 ?** Médianes pondérées de 18 valeurs presque identiques : 0,0378 pour les deux, c’est l’arrondi à 4 décimales. Les valeurs individuelles diffèrent (étoiles : 0,0493 contre 0,0496 pose 1). L’égalité signifie « pas de différence mesurable à 18 objets », sans test de significativité.
- **Pourquoi le barycentre est-il deux fois moins juste ?** Il additionne tous les pixels positifs d’une fenêtre 5 × 5 avec le même poids, y compris les bords où le bruit domine. L’explication de la doc est plausible et cohérente avec le chiffre 1,94 ; non testée par un barycentre pondéré.
- **Quelle précision théorique vise-t-on ?** Pour une étoile gaussienne dans un bruit blanc, la borne de Cramér-Rao est σ_x = √2 × σ_PSF / (S/N) par axe (dérivation faite pour cette fiche, à vérifier) : 0,04 pixel à S/N = 30 ; 0,008 pixel à S/N = 163 (Cindygraber). Les centroïdes fenêtrés atteignent à peu près cette limite ; la calibration (0,05″) domine l’erreur finale.
- **La première position de départ (pic entier) pèse-t-elle ?** Elle est corrigée de 0,38 pixel en médiane. Si le pic était faux de plus de 1,5 px (source très étalée), le résultat est rejeté. Non dépendant de la graine.

### Tuile « Calibrer » (0,038″ · meilleur polynôme · WCS livré par ZTF : 0,123″) — la calibration astrométrique par régression contre Gaia

*tuile (troisième des trois étapes)* · identifiant `ch6-tuile-calibrer`

**En une phrase.** Calibrer, c’est apprendre la règle qui transforme une position en pixels en une position dans le ciel, en s’appuyant sur des étoiles dont Gaia connaît la place ; notre règle ramène l’erreur sur les astéroïdes de 0,123″ (règle livrée par ZTF) à 0,038″.

**Ce qui est calculé.** On met en correspondance environ 950 étoiles de l’image avec les étoiles de Gaia DR3, dont les positions sont ramenées à la date de la pose. On cherche deux polynômes en (x, y) qui donnent leurs coordonnées sur le plan tangent (ξ, η). Le degré du polynôme est choisi par validation croisée. On applique ensuite la règle aux astéroïdes et on compare à Horizons. La tuile donne la médiane sur 18 astéroïdes du meilleur polynôme et celle du WCS de ZTF.

**Formule.**

`ξ(x, y) = Σ_{i+j ≤ d} a_ij · u^i · v^j ; η(x, y) = Σ_{i+j ≤ d} b_ij · u^i · v^j ; u = (x − 1540) / 1540, v = (y − 1540) / 1540 ; (a, b) = argmin Σ_étoiles gardées ‖(ξ, η)_modèle − (ξ, η)_Gaia‖² ; rejet itératif à 3 σ_robuste (5 itérations)`

| Symbole | Sens |
|---|---|
| (x, y) | position de la source dans l’image, en pixels |
| (ξ, η) | coordonnées sur le plan tangent (voir la fiche « plan tangent »), en radians |
| d | degré du polynôme : nombre de termes (d+1)(d+2)/2 par coordonnée (3, 6, 10, 15, 21 pour d = 1 à 5) |
| σ_robuste | 1,4826 × médiane des résidus (en ″), avec un plancher de 0,02″ pour le seuil |

**Pas à pas, avec nos valeurs.**

1. Pose 19/12 zg : 3 144 sources détectées ; on garde celles qui, placées avec le WCS livré, tombent à moins de 2″ d’une étoile Gaia de G < 19 sans autre étoile Gaia à moins de 6″ (étoile isolée) : 957 étoiles.
2. Gaia donne les positions en 2016,0. Date de la pose : JD 2461029,0242 ; (2461029,0242 − 2457389,0) / 365,25 = 9,966 ans. Chaque étoile est avancée de pm × 9,966 ans (pmra/cos δ en RA) ; 32 étoiles sur 2 503 sans mouvement propre mesuré gardent leur position de 2016 (images.py:101 : nan_to_num).
3. Projection sur le plan tangent centré sur (149,92° ; 12,29°) : ξ et η en radians (fiche suivante).
4. Degré par validation croisée à 5 plis : médianes 0,1029 ; 0,0507 ; 0,0494 ; 0,0498 ; 0,0497″ pour d = 1 à 5 ⇒ d = 3 (20 coefficients : 10 pour ξ, 10 pour η).
5. Ajustement final sur les 957 étoiles par lstsq avec rejet à 3 σ : 903 étoiles gardées. σ_cal = 0,0494 × 1,4826 / 1,1774 = 0,0622″.
6. Application à Cindygraber : pixel (2679,909 ; 1991,319) ⇒ u = 0,7402, v = 0,2931 ⇒ (ξ, η) = (−1 149,86″ ; −476,14″) ⇒ retour au ciel RA = 149,59327283°, Dec = 12,15755665° ⇒ erreur de 0,0330″ contre Horizons (149,593270583° ; 12,15754775°).
7. Médiane sur les 18 astéroïdes (tournoi) : degré 3 = 0,0378″ ; WCS livré par ZTF = 0,1228″ : rapport 3,25.

**Algorithme : Régression polynomiale par moindres carrés avec rejet itératif, étiquettes Gaia DR3 propagées à la date, degré par validation croisée.** On voit la calibration comme un problème d’apprentissage : les entrées sont les positions en pixels, les « bonnes réponses » (étiquettes) sont les positions Gaia dans le ciel. On ajuste une fonction lisse (un polynôme) qui reproduit les étiquettes, en écartant d’abord les étoiles qui s’en écartent de plus de 3 fois l’erreur typique (doubles, mal mesurées).

*Pourquoi lui :* Les mesures du tournoi : polynôme de degré 3 = 0,038″ contre 0,123″ pour le WCS livré par ZTF sur les 18 astéroïdes ; sans propager les mouvements propres 0,094″ (× 2,5) ; degré 1 : 0,126″ ; degrés 2, 4, 5 : 0,043 ; 0,044 ; 0,044″.

| Alternative | Résultat | Pourquoi écartée |
|---|---|---|
| WCS livré par ZTF (base) | 0,123″ sur les astéroïdes, 0,116 à 0,118″ sur les étoiles | base à battre : biais d’ensemble d’environ (0,06 ; 0,07)″ par rapport à Gaia à la date de la pose |
| Polynôme de degré 1 (affine) | 0,126″ (étoiles 0,103 ; 0,113 ; 0,099) | ne suit pas la distorsion optique : à peine mieux que le WCS livré |
| Logiciels dédiés d’astrométrie (astrometry.net, SCAMP) | non essayés | citation au protocole, non réalisée ; pas de comparaison |

*Référence :* Gaia : Gaia Collaboration, Vallenari et al., A&A 674, A1 (2023) ; astrométrie : Lindegren et al., A&A 649, A2 (2021). Plan tangent : Calabretta et Greisen, A&A 395, 1077 (2002). Convention des polynômes de distorsion (SIP) : Shupe et al., ASP Conf. Ser. 347, 491 (2005).

**Données.** source : Gaia DR3 (ESA, TAP gea.esac.esa.int, G < 19, rayon 0,75°) ; images ZTF ; Horizons. ; combien : environ 950 étoiles de calibration par pose du développement ; 830 à 10 100 dans le test. ; periode : 19 et 21/12/2025 (développement) ; 17/12/2025 au 26/02/2026 (test) ; nettoyage : étoiles isolées (aucune autre Gaia à moins de 6″) ; appariement ≤ 2″ ; rejet itératif à 3 σ (903 gardées sur 957) ; étoiles sans mouvement propre gardées avec pm = 0.

**Preuve.**

- code : `src/trajectoires/images.py:98-104 — gaia_a_la_date : propagation des mouvements propres, sans parallaxe`
- code : `src/trajectoires/images.py:108-121 — plan_tangent et retour_ciel`
- code : `src/trajectoires/images.py:124-144 — _base, ajuste_calibration (lstsq, rejet à 3σ, 5 itérations), applique`
- code : `pipeline/35_essai_images.py:21-46 — appariement WCS/Gaia, isolement, validation croisée à 5 plis, choix du degré, σ_cal`
- code : `configs/images_dev.json — gaia {rayon 0,75° ; g_max 19}, appariement {calibration 2″, isolement 6″}, degres_candidats [1..5], k_blocs 5`
- test : `tests/test_configs.py::test_config_dit_la_meme_chose_que_le_script_et_le_prereg[images_dev] — rayon Gaia, G max, 2″, 6″, degrés candidats, nombre de plis : mêmes valeurs dans la config et dans le script 35`
- test : `Aucun test unitaire de la régression ni du plan tangent : non prouvé par test.`
- sceau : images.py (empreinte 4080d1ed…) et script 35 scellés par registry/prereg_test_images_2026-12-09.json.
- rejouer : `make images (35, 36, 37). Pour le tournoi de calibration : .venv/bin/python pipeline/39_tournoi_images.py.`
- résultat : `results/images_essai1.json › poses[].calibration ; results/tournoi_images.json › poses[].calibration`

**Hypothèses.**

- La distorsion du télescope est lisse : un polynôme de degré ≤ 5 la représente à 0,03″ près sur 0,86°.
- Les étoiles Gaia (G < 19) sont connues à 0,1 à 0,5 mas en position et à 0,1 à 0,5 mas/an en mouvement propre (ordre de grandeur de la littérature, Lindegren et al. 2021, non revérifié ici), soit moins de 0,01″ après 10 ans : négligeable devant 0,05″.
- La parallaxe est négligeable : à 1 mas typique pour G < 19, 0,001″ ; quelques étoiles proches (> 10 mas) peuvent peser, mais le rejet à 3σ les écarte.

**Limites.**

- Une calibration par pose : la chaîne recalibre à chaque pose et ne réutilise pas la calibration d’une autre pose (voir la fiche « calibration d’une nuit pour l’autre »).
- La mesure 0,038″ porte sur 18 astéroïdes du développement : le test donne 0,087″.
- σ_cal = médiane × 1,4826 / 1,1774 n’est pas justifié (voir la fiche H4).

**Questions du jury.**

- **Une régression contre Gaia n’est-elle pas circulaire, puisque Gaia sert aussi d’étiquette dans la validation ?** La validation croisée tient à l’écart des étoiles : le polynôme est ajusté sur 4/5 et évalué sur 1/5. Les astéroïdes, eux, sont jugés contre Horizons, qui n’utilise pas Gaia. Il n’y a donc pas de circularité sur le chiffre 0,038″. Mais la validation tient à l’écart des étoiles tirées au hasard dans la pose, pas des zones du champ.
- **Pourquoi rejeter les étoiles à 3σ ?** Les étoiles doubles, saturées ou à mouvement propre faux tirent les moindres carrés. Le rejet itératif (5 passes, seuil 3 × 1,4826 × médiane) en écarte 5,6 % (54 sur 957 à la pose 1). Le choix du seuil n’est pas testé par ablation.
- **Avec 20 coefficients pour 957 étoiles, y a-t-il sur-ajustement ?** Peu : 48 étoiles par coefficient, et la validation croisée juge l’erreur sur des étoiles non utilisées (0,049″ au lieu de l’erreur d’apprentissage). Le degré 5 (42 coefficients) ne dégrade pas (0,0497″).
- **Que vaut cette calibration près des bords ?** Les étoiles sont réparties sur tout le quadrant ; le champ des résidus par case (8 × 8) ne montre pas de dérive aux bords pour notre régression (≤ 0,05″). Les cases sont toutefois évaluées sur les étoiles qui ont servi à l’ajuster.

### Plan tangent (ξ, η) : le repère dans lequel on calibre (mentionné dans les axes « ξ vers la droite, η vers le haut » du champ des résidus)

*pour aller plus loin (légende du champ des résidus, étape « Calibrer »)* · identifiant `ch6-plan-tangent`

**En une phrase.** Le ciel est une sphère, l’image est plate : on pose une feuille plane tangente à la sphère au centre de l’image, on projette les étoiles dessus (comme un rayon lumineux qui part du centre de la sphère), et c’est sur cette feuille qu’on calibre.

**Ce qui est calculé.** Pour chaque étoile ou astéroïde de coordonnées (RA α, Dec δ), la projection gnomonique autour du centre (α0, δ0) donne ξ et η, en radians ; la fonction réciproque retrouve (α, δ).

**Formule.**

`c = sin δ sin δ0 + cos δ cos δ0 cos(α − α0) ; ξ = cos δ sin(α − α0) / c ; η = (sin δ cos δ0 − cos δ sin δ0 cos(α − α0)) / c ; réciproque : ρ = √(ξ² + η²), c' = arctan ρ ; δ = arcsin(cos c' sin δ0 + η sin c' cos δ0 / ρ) ; α = α0 + arctan2(ξ sin c', ρ cos δ0 cos c' − η sin δ0 sin c')`

| Symbole | Sens |
|---|---|
| (α0, δ0) | point de tangence : le centre du quadrant (149,92° ; 12,29° au développement ; le pixel (1536,5 ; 1540,5) au test) |
| ξ, η | coordonnées sur la feuille plane ; ξ vers l’est (ascension droite croissante), η vers le nord ; 1 ″ = 4,848×10⁻⁶ radian |

**Pas à pas, avec nos valeurs.**

1. Cindygraber, vérité Horizons : α = 149,593270583°, δ = 12,15754775° ; centre α0 = 149,92°, δ0 = 12,29° ; Δα = −0,32673°.
2. c = sin δ sin δ0 + cos δ cos δ0 cos Δα = 0,99998180 (cos du petit angle entre les deux directions : 0,35° du centre).
3. ξ = cos δ sin Δα / c = −1 149,86″ ; η = −476,14″.
4. Sans projection (approximation linéaire naïve ΔαcosΔ0, Δδ) on aurait (−1 149,27″ ; −476,83″), soit 0,59″ et 0,69″ d’écart pour un objet à 0,35° du centre ; dans un coin du quadrant (0,43° le long de chaque axe, 0,61° du centre), l’écart atteint 2,5″ (calcul avec images.plan_tangent) : cent fois la précision visée (0,03″).
5. Retour au ciel : retour_ciel(ξ, η) rend (149,59327058° ; 12,15754775°) : l’aller-retour est exact à 10⁻⁸ degré.

**Algorithme : Projection gnomonique (plan tangent) et sa réciproque.** Elle met les directions du ciel proches du centre sur un plan où les lignes droites du ciel (grands cercles) restent droites et où la distorsion est connue : on peut alors calibrer avec un polynôme.

*Pourquoi lui :* C’est la projection standard des images de télescope (le WCS de ZTF utilise la forme TPV : plan tangent plus termes de distorsion). Elle évite le problème de la ligne 360°→0° de l’ascension droite et le facteur cos δ.

| Alternative | Résultat | Pourquoi écartée |
|---|---|---|
| Différences brutes (α − α0) cos δ0, δ − δ0 | 0,6 à 0,7″ d’erreur à 0,35° du centre, 2,5″ au coin | un polynôme pourrait absorber une partie de l’écart, mais pas proprement ; la projection standard est plus sûre |

*Référence :* Calabretta et Greisen, « Representations of celestial coordinates in FITS », A&A 395, 1077 (2002).

**Données.** source : RA/Dec de Gaia (propagées) et d’Horizons ; centre du quadrant. ; combien : tous les objets de la pose ; periode : — ; nettoyage : aucun

**Preuve.**

- code : `src/trajectoires/images.py:108-113 — plan_tangent(ra, de, ra0, de0)`
- code : `src/trajectoires/images.py:116-121 — retour_ciel(xi, eta, ra0, de0)`
- code : `pipeline/35_essai_images.py:15,26,55 — centre RA0, DE0 et appels`
- code : `pipeline/36_test_images.py:50-53,60 — centre du quadrant au test : WCS du pixel (1536,5 ; 1540,5)`
- test : `tests/test_configs.py::test_config_dit_la_meme_chose_que_le_script_et_le_prereg[images_dev] — le centre (149,92 ; 12,29) de la config est celui du script 35`
- test : `Aucun test d’aller-retour du plan tangent : non prouvé par test (vérifié ici par calcul : ΔRA = 10⁻⁸ °).`
- sceau : images.py scellé (empreinte du préenregistrement).
- rejouer : `PYTHONPATH=src .venv/bin/python -c "import numpy as np; from trajectoires import images as I; x,e=I.plan_tangent(np.array([149.593270583]),np.array([12.15754775]),149.92,12.29); print(x/I.AS,e/I.AS)" (résultat −1149,86 ; −476,14).`
- résultat : `— (fonction pure)`

**Hypothèses.**

- Le champ est assez petit (0,86°) pour qu’une feuille plane tangente représente bien le ciel : la distorsion de la projection est exactement décrite par les formules.

**Limites.**

- Les étoiles proches de l’horizon ou du pôle auraient besoin d’autres projections : non concerné ici (Dec 12°).
- L’aberration stellaire (≈ 20″ en tout) est la même pour toutes les étoiles d’un si petit champ : la différence entre étoiles du champ est de l’ordre de 0,0003″ (20″ × 0,015 rad) ; Horizons est interrogé en position astrométrique (QUANTITIES = 1) pour rester dans le même repère que les étoiles. Raisonnement non testé numériquement.

**Questions du jury.**

- **La régression sur ξ, η fait-elle la même chose que le WCS ?** Elle est de même nature : le WCS de ZTF est un plan tangent avec un polynôme de distorsion (forme TPV). Nous recalculons le polynôme sur la pose elle-même. Le gain (0,05″ contre 0,12″) semble venir pour l’essentiel d’un décalage global de ≈ 0,1″ lié aux mouvements propres (explication cohérente, non prouvée) (voir « Ce qu’on perd en retirant un facteur »).
- **Pourquoi diviser par c ?** La projection gnomonique projette depuis le centre de la sphère sur le plan tangent : la distance au point de tangence est tan θ, d’où la division par cos θ = c.
- **Où est le centre du plan tangent pour le test ?** Pour chaque pose du test, le pixel (1536,5 ; 1540,5) passé au WCS livré (pipeline/36:52). Il est identique à CRPIX de l’en-tête. L’effet du choix du centre sur le résultat n’a pas été testé (la régression polynomiale en absorbe l’essentiel).

### Champ des résidus, pose du … (boutons « WCS livré par ZTF » / « Notre régression »)

*pour aller plus loin (étape « Calibrer », graphique de gauche)* · identifiant `ch6-champ-residus`

**En une phrase.** On découpe l’image en 64 cases ; dans chacune, une flèche montre de combien et dans quel sens la règle pixel → ciel s’écarte de Gaia en moyenne : la règle de ZTF pousse partout dans le même sens, la nôtre laisse des flèches minuscules.

**Ce qui est calculé.** Pour chaque case de 384 × 385 pixels contenant au moins 5 étoiles de calibration : médiane des écarts en ξ et en η entre la position donnée par la règle (WCS de ZTF, ou notre régression) et celle de Gaia à la date de la pose, en secondes d’arc. La flèche est grossie ×500 ; l’étalon est de 0,1″. Le texte donne le résidu médian par case.

**Formule.**

`flèche(case) = ( médiane_étoiles(ξ_règle − ξ_Gaia), médiane_étoiles(η_règle − η_Gaia) ) / 1″ ; résidu médian = médiane_cases ‖flèche‖`

| Symbole | Sens |
|---|---|
| ξ_règle | coordonnée prédite par le WCS livré (boutons « ZTF ») ou par notre polynôme (« nous ») |
| ×500 | grossissement choisi par la page pour que la plus grande flèche (0,189″) tienne dans l’image |

**Pas à pas, avec nos valeurs.**

1. Pose 19/12 zg : 957 étoiles de calibration dans une grille de 8 × 8 cases (64 cases, en moyenne 957 / 64 ≈ 15 étoiles par case, 11 dans la première) ; chaque flèche est la médiane de ses étoiles.
2. WCS livré : résidu médian par case = 0,1008″ ; biais d’ensemble (moyenne des cases) = (0,063 ; 0,074)″. Notre régression : 0,0172″ ; biais (0,008 ; 0,003)″.
3. Pose 21/12 zg : ZTF 0,0986″, biais (0,056 ; 0,072) ; nous 0,0172″, (0,008 ; 0,002). Pose 21/12 zr : ZTF 0,1137″, (0,068 ; 0,084) ; nous 0,0127″, (0,007 ; 0,000).
4. La plus grande flèche de ZTF : 0,189″ ; la plus grande des nôtres : 0,050″.
5. Mécanisme du biais : les étoiles de ce champ ont un mouvement propre moyen de (−6,5 ; −7,2) mas/an ; sur 9,97 ans cela fait (−0,065 ; −0,072)″, soit l’opposé, à 0,002″ près, du biais du WCS de ZTF (+0,063 ; +0,074)″ (pose 19/12). Calcul de l’auteur de la fiche : cohérent avec un WCS de ZTF rattaché aux positions de Gaia sans propagation à la date de la pose ; non prouvé (on n’a pas lu la documentation interne de ZTF).

**Algorithme : Résidus de calibration par case (médiane de cellule) sur étoiles Gaia isolées.** On regarde, case par case, si l’erreur de la règle de conversion est la même partout (un décalage d’ensemble) ou si elle varie (une distorsion). La médiane par case écarte les étoiles aberrantes.

*Pourquoi lui :* Un décalage d’ensemble de 0,1″ se voit tout de suite ; une carte d’erreurs montre si la forme (distorsion) est bien suivie. C’est un outil de diagnostic standard en astrométrie.

| Alternative | Résultat | Pourquoi écartée |
|---|---|---|
| Un seul chiffre global | médiane 0,05″ (étoiles tenues à l’écart) | ne dit pas si l’erreur est un biais d’ensemble ou une distorsion |

**Données.** source : labo_images.json › poses[].residus_calibration (x, y, n, ztf, nous par case). ; combien : 64 cases par pose ; 949 à 958 étoiles par pose. ; periode : 19 et 21/12/2025 ; nettoyage : étoiles isolées ≥ 6″, appariées à ≤ 2″, G < 19 ; cases à moins de 5 étoiles écartées (aucune ici).

**Preuve.**

- code : `pipeline/38_labo_images.py:52-67 — étoiles isolées, résidus WCS et régression, médiane par case 384 × 385`
- code : `/Users/hugob/Dev/artifacts-pages/laboratoire/index.html:907-928 — facteurFleche et drawArrows ; l. 939 : biais d’ensemble`
- code : `configs/labo_images.json — residus_calibration {cases 8, largeur 384, hauteur 385, n_min 5}`
- test : `Aucun test : non prouvé par test.`
- sceau : non scellé (exploratoire).
- rejouer : `.venv/bin/python pipeline/38_labo_images.py`
- résultat : `results/labo_images.json › poses[].residus_calibration`

**Hypothèses.**

- La médiane de ~15 étoiles par case estime la composante lisse de l’erreur de la règle.

**Limites.**

- Les résidus « nous » sont calculés sur les étoiles qui ont servi à ajuster la calibration (non tenues à l’écart) : ils sous-estiment l’erreur hors échantillon. La médiane par case (0,017″) n’est pas l’erreur d’une étoile (0,049″ en validation croisée) : c’est la part systématique, avec un bruit divisé environ par √15.
- Le WCS de ZTF n’est pas ajusté sur ces étoiles : ses résidus sont hors échantillon : la comparaison n’est donc pas parfaitement symétrique.
- Les flèches sont tracées sur le plan tangent (ξ à droite, η en haut), pas dans les axes x, y de l’image.

**Questions du jury.**

- **Comparer des résidus dans l’échantillon (nous) et hors échantillon (ZTF) n’est-il pas injuste pour ZTF ?** Oui, pour les cartes. Le chiffre qui tranche est celui des astéroïdes (hors échantillon pour les deux : 0,038 contre 0,123″), et la validation croisée à étoiles tenues à l’écart (0,049 contre 0,116″). La carte sert à montrer la forme de l’erreur (décalage d’ensemble pour ZTF), pas à la mesurer.
- **Pourquoi le biais de ZTF est-il le même sur les trois poses ?** Les trois poses sont du même champ, 2 jours d’écart : le décalage dû aux mouvements propres (≈ 10 mas/an × 10 ans) est le même. Non vérifié sur les 14 poses du test.
- **Une carte à 64 cases, est-ce assez résolu ?** 384 pixels par case, soit 6,5′. Des variations de la distorsion plus fines (par exemple près du centre optique) ne seraient pas vues. La validation croisée par étoile, elle, voit tout.

### Validation croisée du degré

*pour aller plus loin (étape « Calibrer », graphique de droite, en haut)* · identifiant `ch6-validation-croisee-degre`

**En une phrase.** Pour savoir quel degré de polynôme choisir sans tricher, on cache à chaque fois un cinquième des étoiles, on ajuste sur le reste, et on mesure l’erreur sur les étoiles cachées ; le cercle montre le degré retenu pour chaque pose.

**Ce qui est calculé.** Pour chaque degré de 1 à 5 : on tire au hasard 5 groupes d’étoiles (un étoile → un groupe) ; 5 fois, on ajuste le polynôme sur 4 groupes et on mesure l’erreur de position sur le 5e ; la médiane des erreurs de toutes les étoiles cachées est le score du degré. On retient le degré de plus petit score.

**Formule.**

`score(d) = médiane{ ‖(ξ,η)_prédit(d) − (ξ,η)_Gaia‖ / 1″ } sur les étoiles tenues à l’écart ; d* = argmin_d score(d) ; pli(étoile) = permutation_aléatoire(n) mod 5`

| Symbole | Sens |
|---|---|
| pli | numéro du groupe (0 à 4) attribué à une étoile |
| d | degré du polynôme : 1 = affine, 2 à 5 = distorsion de plus en plus souple |

**Pas à pas, avec nos valeurs.**

1. Pose 19/12 zg (957 étoiles, groupes d’environ 191) : scores 0,1029 ; 0,0507 ; 0,0494 ; 0,0498 ; 0,0497″ pour d = 1 à 5 ⇒ d* = 3.
2. Pose 21/12 zg : 0,1133 ; 0,0578 ; 0,0563 ; 0,0553 ; 0,0559 ⇒ d* = 4. Pose 21/12 zr : 0,0982 ; 0,0385 ; 0,0332 ; 0,0335 ; 0,0330 ⇒ d* = 5.
3. Passage du degré 1 au degré 2 : division par 2,03 ; 1,96 ; 2,55 selon la pose (médiane 2,03 = « par 2,0 » sur la page). Au-delà du degré 2, courbe presque plate : écart de 2,6 %, 4,5 % et 16,7 % entre les degrés 2 et 5 (la page indique 17 % au plus).
4. Entre les degrés 3, 4 et 5, les scores diffèrent de moins de 1 % pour 2 poses sur 3 (0,0494 ; 0,0498 ; 0,0497) : le degré « choisi » 3, 4 ou 5 est presque arbitraire.
5. Le script 39 fixe le degré à 3 (config tournoi : degre_calibration = 3) parce que c’est le meilleur sur les astéroïdes (0,0378″ contre 0,0432 ; 0,0443 ; 0,0437″) : un choix par les astéroïdes, pas par la validation croisée.
6. La chaîne du test (36 → 35.calibration) choisit le degré par validation croisée pose par pose : 2 à 5 selon la pose (par exemple 5 pour 612-3-2, 2 pour 567-11-2).

**Algorithme : Validation croisée à 5 plis (K-fold) pour choisir le degré d’un polynôme.** Mesure l’erreur sur des données jamais vues par l’ajustement, pour chaque degré. Un polynôme trop souple colle au bruit des étoiles apprises et se trompe sur les autres ; un polynôme trop raide ne suit pas la distorsion.

*Pourquoi lui :* Standard pour régler un hyperparamètre sans jeu de test séparé ; 5 plis donnent un bon compromis biais/variance. Les scores du degré 1 (0,103″) et du degré 2 (0,051″) montrent que la distorsion est nécessaire, puis la courbe est plate.

| Alternative | Résultat | Pourquoi écartée |
|---|---|---|
| Critère d’information (AIC/BIC) sur l’erreur d’apprentissage | non fait | supposerait des résidus gaussiens ; la validation croisée est directe |
| Choisir le degré sur les astéroïdes (tournoi) | degré 3 : 0,0378″ | sélection sur 18 objets servant aussi d’évaluation : optimiste ; non retenu dans la chaîne du test |
| Validation croisée par blocs spatiaux | non fait | les plis aléatoires mesurent surtout l’interpolation entre étoiles voisines |

*Référence :* Stone, « Cross-validatory choice and assessment of statistical predictions », Journal of the Royal Statistical Society B 36 (2), 111-147 (1974) ; Hastie, Tibshirani et Friedman, The Elements of Statistical Learning, 2e éd., Springer, 2009, chapitre 7.

**Données.** source : labo_images.json › poses[].validation_croisee (rms, mediane, rms_robuste par degré) et degre. ; combien : 5 degrés × 3 poses ; environ 950 étoiles par pose. ; periode : 19 et 21/12/2025 ; nettoyage : mêmes étoiles isolées ≥ 6″, appariées à ≤ 2″ ; rejet à 3σ dans chaque ajustement d’apprentissage ; les erreurs sont évaluées sur toutes les étoiles tenues à l’écart (sans rejet).

**Preuve.**

- code : `pipeline/35_essai_images.py:33-46 — plis aléatoires (rng.permutation(n) % 5), erreur pooled sur étoiles tenues à l’écart, degré = argmin de la médiane`
- code : `/Users/hugob/Dev/artifacts-pages/laboratoire/index.html:929-938 — drawCV : une courbe par pose, cercle sur le degré choisi`
- code : `configs/images_dev.json — degres_candidats = [1, 2, 3, 4, 5], k_blocs = 5, graine = 2026`
- test : `tests/test_configs.py::test_le_candidat_retenu_du_tournoi_est_la_chaine_de_developpement — les degrés et le nombre de plis du tournoi sont ceux de la chaîne`
- sceau : script 35 scellé (empreinte). Le graphique vient de labo_images.json, non scellé.
- rejouer : `.venv/bin/python pipeline/38_labo_images.py (recalcule la validation croisée ; elle ne se refait pas à l’identique si l’on appelle 35.calibration dans un autre ordre, voir limites).`
- résultat : `results/images_essai1.json › poses[].calibration.validation_croisee ; labo_images.json`

**Hypothèses.**

- Les étoiles tenues à l’écart sont représentatives des positions des astéroïdes : elles sont plus nombreuses et plus faibles en moyenne ; nos astéroïdes brillent à V 17-19,5.

**Limites.**

- La tirage des plis est aléatoire et dépend de l’état d’un générateur global rng (graine 2026) : le résultat dépend de l’ordre des appels (poses). Reproductible à ordre fixe.
- Les différences entre degrés 3, 4 et 5 sont sous 1 % : l’ordre du classement est sans signification.
- Les plis aléatoires mesurent l’interpolation entre étoiles voisines ; l’erreur à un endroit sans étoile ou au bord pourrait être plus grande.

**Questions du jury.**

- **Pourquoi le degré retenu change-t-il d’une pose à l’autre ?** Parce que les scores des degrés 3, 4 et 5 sont presque égaux (écart < 1 % à la pose 1 et 2) : le plus petit est tiré par le bruit. La validation croisée n’a pas la puissance pour trancher ; le choix a peu de conséquence sur l’erreur finale (0,0494 contre 0,0497).
- **Le degré 3 du tournoi contredit-il la validation croisée ?** Non : il vient du critère « astéroïdes », avec les deux autres degrés tout proches (0,043 à 0,044″). Un tel écart entre 3 et 4/5 est de l’ordre de 0,005″, sur 18 objets : non significatif. La doc le dit : « un choix de simplicité justifié par les astéroïdes ».
- **Une validation croisée sur des étoiles de la même pose prouve-t-elle quelque chose pour une autre nuit ?** Non, c’est une validation dans la pose. L’exploratoire pipeline/45 teste le transfert d’une pose à une autre : transférée brute, la calibration donne 9,3″ (le pointage change) ; avec la distorsion gardée et seule l’affine réajustée, 0,054″ contre 0,050″ en recalibrant tout (voir la fiche « calibration d’une nuit pour l’autre »).
- **Pourquoi la médiane et pas le RMS pour choisir ?** La médiane (0,0494″) est robuste aux étoiles aberrantes ; le RMS (0,1058″) double à cause d’étoiles très écartées (leur part n’est pas mesurée). Le RMS donnerait un classement des degrés presque identique (0,1579 ; 0,1072 ; 0,1058 ; 0,1059 ; 0,1059″) mais dominé par les mauvaises étoiles.

### Ce qu’on perd en retirant un facteur

*pour aller plus loin (étape « Calibrer », graphique à barres, en bas à droite)* · identifiant `ch6-ablations`

**En une phrase.** On retire un seul ingrédient à la fois pour voir ce qu’il apporte : sans propager le mouvement des étoiles, l’erreur est multipliée par 2,5 ; avec un polynôme trop simple, par 3,3 ; avec le WCS de ZTF, par 3,2.

**Ce qui est calculé.** Erreur médiane sur les 18 astéroïdes contre JPL (poses réunies) pour 8 calibrations : WCS livré par ZTF, polynômes de degré 1 à 5, et deux ablations du degré 3 (sans mouvements propres ; avec les seules étoiles G < 16,5). Le facteur affiché est relatif au meilleur polynôme.

**Formule.**

`facteur(candidat) = médiane_astéroïdes(candidat) / médiane_astéroïdes(meilleur polynôme) ; ablation = même chaîne moins un facteur`

| Symbole | Sens |
|---|---|
| ablation | retirer un composant de la chaîne et mesurer ce que l’on perd |

**Pas à pas, avec nos valeurs.**

1. Médianes sur 18 astéroïdes : WCS livré 0,1228″ ; degré 1 0,1264″ ; degré 2 0,0432″ ; degré 3 0,0378″ (meilleur) ; degré 4 0,0443″ ; degré 5 0,0437″ ; degré 3 sans mouvements propres 0,0936″ ; degré 3 avec étoiles G < 16,5 seulement 0,0625″.
2. Facteurs relatifs au degré 3 : WCS 0,1228 / 0,0378 = 3,25 ; degré 1 : 3,34 ; degré 2 : 1,14 ; degré 4 : 1,17 ; degré 5 : 1,16 ; sans mouvements propres : 0,0936 / 0,0378 = 2,48 (« × 2,5 ») ; étoiles brillantes seules : 1,65.
3. Pourquoi les mouvements propres comptent : Gaia DR3 donne les positions au 1er janvier 2016 ; les poses datent de décembre 2025 (9,97 ans). Les étoiles de ce champ (G < 19) bougent d’environ 10 mas/an en médiane (90 % des étoiles sous 31 mas/an), soit 0,100″ en médiane et 0,305″ au 90e centile sur 9,97 ans.
4. Ces déplacements ne sont pas centrés sur zéro : mouvement propre moyen (−6,5 ; −7,2) mas/an, soit (−0,065 ; −0,072)″ en 9,97 ans, norme 0,097″. Un polynôme appris sur les positions de 2016 place donc tout le système de repères à environ 0,1″ de sa position de 2025 : un décalage d’ensemble, que l’on retrouve presque tel quel sur les astéroïdes (0,094″ en ablation). Calcul de l’auteur de la fiche.
5. Étoiles tenues à l’écart, ablation sans mouvements propres : 0,1116 ; 0,1195 ; 0,0934″ contre 0,0493 ; 0,0553 ; 0,0333″ avec. Le WCS livré donne 0,116 ; 0,118 ; 0,117″ : du même ordre que l’ablation.
6. Étoiles brillantes seules (G < 16,5) : 306 à 329 étoiles au lieu de 950 ; l’erreur sur les étoiles reste de 0,032 à 0,055″, mais celle sur les astéroïdes monte de 0,038 à 0,063″.

**Algorithme : Ablation : retirer un facteur à la fois, juger sur les mêmes cas.** Mesure la part de la performance qui revient à chaque ingrédient. On refait la chaîne identique, sauf le facteur retiré.

*Pourquoi lui :* Dit sans équivoque que les mouvements propres sont le facteur principal (× 2,5), devant le nombre d’étoiles (× 1,65) et le degré (× 1,2 entre 3 et 4 ou 5).

| Alternative | Résultat | Pourquoi écartée |
|---|---|---|
| Étudier chaque facteur en variant plusieurs à la fois (plan factoriel) | non fait | plus lourd ; l’ablation à un facteur est lisible |

**Données.** source : results/tournoi_images.json › poses[].calibration (etoiles_mediane, asteroides, asteroides_mediane). ; combien : 8 calibrations × 3 poses × 6 astéroïdes = 18 valeurs par candidat. ; periode : 19 et 21/12/2025 ; nettoyage : mêmes positions de départ pour toutes les calibrations ; centroïde fenêtré partout (la base WCS est jugée sur les mêmes centroïdes).

**Preuve.**

- code : `pipeline/39_tournoi_images.py:138-148 — evalue() : validation croisée sur étoiles et astéroïdes`
- code : `pipeline/39_tournoi_images.py:157-168 — calibrations : WCS, degrés 1 à 5, ablation sans mouvements propres (xi0 depuis g19['ra'], g19['dec']), ablation G < 16,5`
- code : `/Users/hugob/Dev/artifacts-pages/laboratoire/index.html:964-967 — barres et facteurs relatifs au meilleur polynôme`
- code : `configs/tournoi_images.json — calibration {plis 5, degres [1..5], etoiles_brillantes_g_max 16,5}`
- test : `Aucun test : non prouvé par test.`
- sceau : non scellé (exploratoire, développement).
- rejouer : `.venv/bin/python pipeline/39_tournoi_images.py`
- résultat : `results/tournoi_images.json`

**Hypothèses.**

- Les astéroïdes du développement (18 mesures, 7 objets) représentent ceux du test : en fait le test donne 0,087″, plus de deux fois plus.
- Dans l’ablation sans mouvements propres, les étoiles tenues à l’écart sont jugées contre Gaia à la date, alors que l’apprentissage a reçu les positions de 2016 : c’est voulu (juger contre la vérité à la date).

**Limites.**

- 18 mesures, 7 astéroïdes distincts, sans intervalle de confiance : les écarts entre degrés 2, 4 et 5 et le degré 3 (0,043 à 0,044 contre 0,038″) ne sont pas significatifs ; le seul écart net est celui des mouvements propres, du degré 1 et du WCS.
- Le choix du degré 3 est fait a posteriori sur les mêmes 18 astéroïdes qui servent à l’évaluer : le 0,0378″ du « meilleur polynôme » est un minimum sur 5 degrés, donc un peu optimiste.
- La doc explique l’ablation « étoiles brillantes » par « la calibration se dégrade loin des étoiles brillantes » : non prouvé. Il y a aussi trois fois moins d’étoiles (≈ 310 pour 20 coefficients) : le bruit statistique suffit à l’expliquer.

**Questions du jury.**

- **Comment pouvez-vous affirmer que les mouvements propres expliquent le gain sur ZTF ?** Trois faits : (1) l’ablation sans mouvements propres donne 0,094″ contre 0,038″ ; (2) le WCS livré, comparé à Gaia propagé, a un biais d’ensemble (0,063 ; 0,074)″, égal à l’opposé du mouvement propre moyen des étoiles du champ multiplié par 9,97 ans, (+0,065 ; +0,072)″ ; (3) le WCS livré (0,123″) et l’ablation (0,094″) sont du même ordre. Ce n’est pas une preuve que ZTF omet les mouvements propres, seulement une explication cohérente.
- **Un facteur 2,5 sur 18 mesures est-il fiable ?** L’ordre de grandeur est fiable : les 3 poses donnent un facteur de 2,2 à 2,8 sur les étoiles tenues à l’écart (0,1116 / 0,0493 = 2,26 ; 0,1195 / 0,0553 = 2,16 ; 0,0934 / 0,0333 = 2,80) et les médianes d’astéroïdes vont dans le même sens. Il n’y a pas d’intervalle de confiance.
- **Qu’est-ce qu’on aurait pu perdre sans l’isolement des étoiles (> 6″) ?** Non mesuré : pas d’ablation sur l’isolement ni sur le rejet à 3σ. Ces deux choix sont conservateurs mais non testés.
- **Le test (champs jamais vus) confirme-t-il l’ablation ?** Non : les ablations n’ont été faites que sur le développement, volontairement, pour ne pas faire du test un second développement. Les gains sont des gains du développement.

### Calibration d’une pose pour une autre (exploratoire ; les chiffres se retrouvent au chapitre 8, « calibration d’une nuit pour une autre »)

*chapitre 8 (pour aller plus loin) ; liée à l’étape « Calibrer » du chapitre 6* · identifiant `ch6-calibration-nuit-a-lautre`

**En une phrase.** La chaîne recalibre chaque photo ; on a vérifié si une calibration faite une nuit pouvait servir une autre nuit : brute, non (9″ d’erreur, le télescope ne pointe jamais exactement au même endroit) ; mais la forme de la distorsion se transfère, et il suffit de réajuster 6 nombres.

**Ce qui est calculé.** Erreur médiane sur des étoiles tenues à l’écart pour 4 schémas : même pose (validation croisée), autre pose transférée brute, autre pose avec distorsion gardée et partie affine réajustée, témoin affine seul.

**Formule.**

`affine réajustée : (ξ, η) = A · (ξ_p, η_p, 1) où (ξ_p, η_p) est la sortie du polynôme appris sur l’autre pose ; A est une matrice 2 × 3 (6 paramètres)`

| Symbole | Sens |
|---|---|
| A | translation, rotation et échelle : ce qui change d’une pose à l’autre (pointage) |

**Pas à pas, avec nos valeurs.**

1. 3 poses du développement (19/12 zg, 21/12 zg, 21/12 zr) : 2 degrés × 3 poses × (même pose) ; 6 couples (appris, appliqué) pour les deux autres schémas.
2. Degré 3, médiane des poses : même pose 0,0498″ (0,033 à 0,055) ; autre pose brute 9,28″ (7,81 à 10,46) ; distorsion gardée + affine 0,0538″ (0,035 à 0,062) ; témoin affine seul 0,1024″ (0,099 à 0,113).
3. Part du gain de la distorsion récupérée : (0,1024 − 0,0538) / (0,1024 − 0,0498) = 0,92 : 92 %.

**Algorithme : Transfert de la distorsion avec réajustement affine, évalué par validation croisée sur la pose cible.** Sépare ce qui change à chaque pose (pointage) de ce qui est propre au télescope (distorsion), pour voir si la seconde est stable.

*Pourquoi lui :* Piste pour les poses pauvres en étoiles : réutiliser une distorsion connue et n’ajuster que 6 paramètres au lieu de 20.

**Données.** source : results/calibration_dans_le_temps.json ; combien : 3 poses, 2 nuits rapprochées, 2 filtres. ; periode : 19 et 21/12/2025 ; nettoyage : mêmes étoiles isolées que la chaîne.

**Preuve.**

- code : `pipeline/45_calibration_dans_le_temps.py:21-28 — étoiles Gaia isolées par pose`
- code : `pipeline/45_calibration_dans_le_temps.py:40-48 — affine_sur : distorsion gardée, affine réajustée`
- code : `pipeline/45_calibration_dans_le_temps.py:51-77 — les quatre schémas`
- code : `docs/cross-contre-temps.md, section 2`
- test : `Aucun test : non prouvé par test.`
- sceau : non scellé (exploratoire).
- rejouer : `make validation (lance 44 puis 45).`
- résultat : `results/calibration_dans_le_temps.json`

**Hypothèses.**

- La distorsion optique ne change pas entre deux nuits rapprochées.

**Limites.**

- Un seul champ, trois poses, deux nuits : la stabilité sur des mois ou après une intervention sur la caméra n’est pas mesurée.

**Questions du jury.**

- **Pourquoi 9 secondes d’arc d’erreur en brut ?** Le télescope n’est pas pointé deux fois exactement au même endroit : translation, rotation et échelle changent à chaque pose. Les 9″ ne sont pas de la dérive.
- **À quoi sert ce résultat dans le chapitre 6 ?** À dire que le choix de recalibrer chaque pose est prudent, mais que la distorsion est stable : on pourrait calibrer des poses pauvres en étoiles (nuage), comme celles du quadrant 567-11-2. Non essayé sur le test.
- **Les 0,054″ sont-ils comparables aux 0,050″ de la même pose ?** À 0,004″ près, sur 3 poses : la différence n’est pas testée.
