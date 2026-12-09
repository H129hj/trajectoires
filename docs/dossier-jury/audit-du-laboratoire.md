# Audit de la page « Laboratoire » (v3, 8 chapitres)

Page : `/Users/hugob/Dev/artifacts-pages/laboratoire/index.html` (1 658 lignes, 199 Ko), lue en entier côté code. Rendue à 390 px de large sur le chapitre 3 seulement. Les autres chapitres n'ont été lus que dans le code (non rendus).
Données de référence : les JSON du même dossier. Dépôt : `/Users/hugob/Dev/trajectoires` (listé, non audité en détail).

## 0. Constats mesurés

| Constat | Valeur | Où |
|---|---|---|
| Termes du glossaire dans le code | **64** (et non 63) | `index.html` const `GL`, lignes ~1160-1230 |
| Entrée mal nommée | id `astrometrie` pour le terme « astéroïde » | idem |
| Soulignements au chapitre 3, 390 px | 23 mots soulignés | mesuré au rendu |
| Défilement horizontal à 390 px | aucun (scrollWidth = 390) | mesuré |
| Textes de moins de 13 px au chapitre 3 | 11 éléments | mesuré |
| Graphiques avec alternative texte | tous les `canvas` ont un `aria-label` (par ex. « Nuage de 500 positions prédites à J+1,7 ; la vérité est au rang 0,66 ») | mesuré |
| Formules affichées dans la page | 0 | recherche de texte |
| Mentions de SHA-256, tag git, `make`, `registry/`, graine, code source | 0 (« git » n'apparaît que dans du code JS) | recherche de texte |
| Mention du modèle de force (N corps, DE440, perturbations) | 0 | recherche de texte |
| Erreur console au chargement | 1 (non diagnostiquée) | mesuré |
| Fichiers de preuve existants dans le dépôt | `registry/` (prereg, loi v2 scellée, additifs, Apophis 2029), 11 fichiers `tests/`, `docs/` | listé, hors page |

Constat central : le dépôt contient les preuves (scellés, tests, tournois) mais la page n'en montre presque rien. Elle est honnête sur les résultats et muette sur la méthode.

## 1. Notes (sur 20)

### Compréhension débutant : 12/20
Pour :
- Chaque chapitre suit le même ordre : « La question », « La réponse », graphique, « Comment lire ce graphique », « À retenir », puis « Pour aller plus loin ». Le chapitre 1 reformule en clair (« où sera cet astéroïde dans un mois, et de combien peut-on se tromper ? »).
- Les unités sont traduites : « 1″ ≈ une pièce de 2 cm vue à 4 125 m » (calcul vérifié : 0,02 / (π/648 000) = 4 125 m), « 80 % = 8 fois sur 10 », « facteur 2,7 plutôt que 0,43 dex » (chapitre 1, « Quatre repères »).
Contre :
- La réponse du chapitre 8 emploie « dex », « validation croisée naïve », « extrapolation en durée » avant toute définition intégrée.
- Le chapitre 7 empile « rapport médian nous sur MPC », « IC95 », « Wilcoxon », « H1/H2 » : un débutant décroche (« Pour aller plus loin », sous-bloc « Le verdict de la réplication »).
- On ne dit jamais ce qu'est une orbite en pratique (six nombres, ellipse). La phrase « l'orbite colle aux mesures à 0,0X″ près » suppose qu'on sache.
- Aucun exemple « à la main » : jamais un calcul simple suivi pas à pas.

### Définitions au fil de la lecture : 11/20
- Mécanisme : `glossifier()` souligne en pointillé la première occurrence de chaque terme, par zone (`#zone-haut` et `#slot-plus`), puis ouvre une bulle (bottom sheet sur mobile). Bonne idée, accessible au clavier (`role=button`, `tabindex=0`, Entrée/Espace).
- Limites : la définition n'est pas dans le texte, il faut toucher. Un lecteur qui lit en diagonale ne voit jamais « dex ». Les titres, les tuiles (`.lib`, `.src`), les boutons et les légendes sont exclus (`GL_SKIP`), donc les termes des chiffres clés ne sont jamais expliqués au point où on les voit.
- Une seule définition par terme, la même pour tous les niveaux.
- Termes employés mais absents : algorithme, modèle, paramètre, échantillon, distribution, aléatoire, graine, seuil, hypothèse nulle, p-valeur, préenregistrement, SHA-256, JSON, Soleil, gravitation, N corps, éphéméride, régression, biais, incertitude.
- Regex risquées : motifs insensibles à la casse (`iu`) pour `UA`, `SEP`, `ESS`, `rang`, `grille`, `champ`, `loi`. Faux positifs possibles (« rang », « champ » dans un sens courant).

### Qualité du glossaire : 10/20
- 64 entrées, une définition de 1 à 3 phrases, tri alphabétique, aucune catégorie.
- Pas de symbole, pas d'analogie séparée, pas de niveau précis, pas de renvoi vers « voir aussi », pas de lien vers le chapitre où le terme est utilisé, pas de chiffre du projet.
- Définitions correctes dans l'ensemble (échantillon vérifié : seconde d'arc, magnitude 5 = ×100, dex 0,43 = ×2,7). Un défaut de nommage : l'entrée `astrometrie` définit « astéroïde ».
- « IC95 : contient la vraie valeur 95 fois sur 100 d'après le calcul » est une formulation courante mais fausse au sens strict (c'est la procédure qui couvre 95 % du temps). Un jury la relèverait.
- Le glossaire est « en bloc » : 64 cartes en grille, sans parcours d'apprentissage.

### Preuves des calculs : 8/20
- Chaque tuile cite sa source sous la forme `fichier.json › champ` (`.src`). C'est de la traçabilité, pas une preuve.
- Aucune formule affichée. Exemple : la loi v2 est présentée par sa forme (« observer plus longtemps réduit l'erreur ») sans l'équation ni les coefficients, alors que `labo.json` porte `loi.v2.b` et `.c`.
- Aucun calcul pas à pas avec nos vraies valeurs. Aucun lien vers le code, les tests (`tests/test_*.py`), les scellés (`registry/*.json`) ni la commande pour rejouer.
- Bon point : la page recalcule des dérivés depuis les JSON (ratio ZTF/nous, quantiles 5 %/95 %), donc les chiffres de la réponse ne sont pas figés à la main.
- Divergence à surveiller : `PX = 1.012` (échelle ZTF en ″/pixel) est codé en dur dans la page « car le JSON ne la porte pas ». Toute conversion pixels vers secondes d'arc de la page repose sur une constante non sourcée.

### Justification des algorithmes : 6/20
- La page ne nomme presque aucun algorithme : ni l'ajustement d'orbite, ni la détection (filtre adapté contre SEP n'est expliqué qu'en glossaire), ni le centrage, ni la méthode de Gauss (mentionnée seulement dans un message d'échec).
- Les alternatives écartées existent dans les données (`tournoi_lois.json` : 7 modèles, `tournoi_images.json`), mais la page ne dit pas pourquoi on a choisi la loi v2 figée plutôt que le gradient boosting (0,4386 contre 0,4218 dex sur 1 839 cellules, intervalle du gain [−0,016 ; 0,055] qui contient 0).
- Aucune référence bibliographique.

### Honnêteté et limites : 15/20
Le point fort de la page.
- Le chapitre 7 dit « Ce n'est pas concluant » : 2 objets suivis sur 10, un objet sur deux donne raison à nos pixels, rapport médian 1,12, fourchette 0,51 à 2,46 qui contient 1, Wilcoxon « non calculable ».
- Le chapitre 6 dit que 3 hypothèses sur 4 sont réfutées malgré le ratio 2,03 (0,1764 / 0,0869).
- Le chapitre 8 montre que le gradient boosting « triche » en validation croisée naïve (0,3552 dex) et perd en validation temporelle (0,4414 dex).
Reste à corriger :
- La réponse d'ouverture du chapitre 6 commence par « nos positions sont 2,0 fois plus justes » : le gros titre positif précède la nuance.
- Les 2 quadrants en échec (HTTP 408) sur 8 ne sont pas signalés dans la page.
- Le statut « exploratoire, non scellé » des tournois de lois et de validation temporelle n'apparaît qu'en bas de tuile, jamais en clair dans le texte.
- Le chiffre d'ouverture « un seul objet favorable » est honnête mais le seul objet « exploratoire » est présenté comme prédiction « × médian » sur l'accueil.

### Lisibilité visuelle : 15/20
- Système cohérent : cartes à filet, chiffres tabulaires, bleu = nous, orange = référence, clair/sombre. Pas de mouvement décoratif.
- Titres lisibles (`clamp`), colonne de 1 000 px max, interlignes confortables.
- Défauts : couleur seule pour distinguer nous/ZTF (bleu/orange) dans plusieurs graphiques, même si formes différentes (rond/carré) ; graphiques canvas denses ; tuiles avec 3 niveaux de texte gris.

### Mobile : 14/20
Vérifié à 390 px, chapitre 3 : pas de défilement horizontal, barre du haut collante, feuille « Chapitres », cibles tactiles 44 px (`@media (max-width:700px)`), tableaux convertis en fiches (`table.pile`), bulle de définition en bandeau bas.
Défauts :
- 11 éléments à moins de 13 px (graduations canvas 12 px, `.src` 12 px).
- Graphiques à 340 px de haut minimum : beaucoup de défilement vertical ; pas de plein écran ni de zoom.
- Le texte de la bulle masque la lecture ; pas de glisser pour fermer.
- Le soulignement en pointillé à cibles tactiles basses (inline) est difficile à toucher.
- Seul le chapitre 3 a été rendu ; les chapitres 6 et 8 (tableaux, légendes longues) ne sont pas vérifiés.

### Navigation et fil conducteur : 15/20
- Fil clair : l'accueil montre la chaîne en 5 étapes, chaque case est un lien. Précédent/Suivant, raccourcis ← → et 1–8, ancre `#g-id` vers le glossaire.
- Défauts : pas de sommaire interne par chapitre ; tout le détail est replié dans « Pour aller plus loin », donc invisible à la recherche du navigateur tant que ce n'est pas ouvert ; pas de moteur de recherche ; `document.title` toujours « Laboratoire » ; pas d'indicateur « chapitre lu ». Le chapitre 7 (« Des pixels à l'orbite ») avance avant le chapitre 8 (« Bien tester ») alors que les concepts de validation sont nécessaires pour juger la réplication.

### Accessibilité : 12/20
Pour : `role=progressbar`, `aria-live` sur le statut, `aria-label` sur chaque canvas, `aria-pressed`, `aria-expanded`, focus visible, `prefers-reduced-motion`, thème clair/sombre, contraste de base correct.
Contre :
- Les `aria-label` des canvas donnent un résumé partiel, pas les données : aucun tableau équivalent pour la plupart des graphiques.
- Raccourcis clavier à une seule touche (← → et 1 à 8) actifs sans possibilité de les désactiver (WCAG 2.1.4).
- Bulle `role=dialog` sans piège de focus complet ; le Échap rend le focus mais la navigation par Tab peut sortir de la bulle.
- `span role=button` plutôt que `<button>` natif pour les mots du glossaire.
- Aucun test avec lecteur d'écran (VoiceOver, NVDA) effectué dans cet audit : non prouvé.

### Note globale : 12/20
Moyenne des dix critères = (12+11+10+8+6+15+15+14+15+12) / 10 = 11,8.
- Lecteur débutant : environ 12/20.
- Jury pointilleux : environ 9/20 (preuves 8, algorithmes 6, honnêteté 15).
- Lecteur mobile : environ 14/20.

## 2. Ce qui manque, par gravité

### Critique (bloque le « jury ultra pointilleux » et le « débutant tout comprend »)
1. Aucun algorithme nommé ni justifié : détection, centrage, calibration, ajustement d'orbite, loi v2, tirage du nuage. Pas de tournoi présenté avec alternatives, chiffres et raison du choix.
2. Aucune formule ni calcul pas à pas avec nos valeurs (par exemple 0,4386 dex → ×2,75 ; 0,0869/1,012 → 0,086 pixel ; 117,14″ → 1,95′).
3. Aucun lien de preuve : pas de scellé (SHA-256, tag git), pas de test, pas de commande pour rejouer, pas de fichier de résultat nommé par élément.
4. Modèle physique non décrit : force du Soleil, planètes, éphéméride, effet Yarkovsky, temps de lumière. Un jury demandera « quel propagateur, quelles perturbations ? ».
5. Définitions intégrées absentes : le terme est défini seulement au toucher, et 65 termes techniques n'ont aucune définition.
6. Pas de page ou section « méthode » : jeu de données, période, nettoyage chiffré, graine, validation (plis, bootstraps), version du code.

### Haute
7. Pas de niveau « débutant puis précis » : une seule définition, aucun exemple numérique, aucune analogie vérifiée.
8. Exemple de cas fonctionné absent : un astéroïde suivi de l'image à la prédiction, avec les chiffres à chaque étape.
9. Statut « exploratoire / scellé » d'un résultat absent de la lecture normale. Un lecteur ne sait pas ce qui est une preuve et ce qui est un brouillon.
10. Les alternatives écartées ne sont jamais montrées (7 modèles de loi, candidats de détection).
11. Biais et fuite non exposés au débutant avec un exemple jouable (la page dit « fuite » mais ne la fait pas sentir).
12. Limites par graphique absentes : chaque graphique devrait porter « ce que ça ne prouve pas ».
13. Échelle ZTF (1,012″/pixel) codée en dur, non sourcée.
14. Deux quadrants en échec (HTTP 408) non signalés ; critères de rejet du nettoyage non détaillés ; taille de l'échantillon (10 objets, 2 suivis) peu mise en avant.

### Moyenne
15. Pas de moteur de recherche, pas de sommaire par chapitre, titre de document fixe.
16. Accessibilité : alternatives tabulaires, raccourcis désactivables, `<button>` natifs, piège de focus de la bulle.
17. Mobile : tailles de police minimales, graphiques en plein écran, vérification des chapitres 6, 7, 8.
18. Pas d'essais de lecteurs réels ; pas de relecture par un astronome ou un statisticien.
19. Pas de version anglaise.
20. Pas d'impression/PDF, ni de citation (« comment citer cette page »).
21. Glossaire non structuré : pas de thèmes, pas de « voir aussi », pas de symboles.

### Basse
22. Erreur console au chargement non diagnostiquée.
23. Doublon de nom d'id du glossaire (`astrometrie`).
24. Quelques formulations fausses au sens strict (IC95).
25. Polices : chargement externe Google Fonts (dépendance réseau, respect de la vie privée).

## 3. Plan « une année complète »
Légende : ⚡ faisable tout de suite dans la page, sans humain extérieur. 👤 demande du temps humain réel.

### Trimestre 1 : fondations et contenu (mois 1-3)
Objectif : combler les manques critiques par le texte.
- ⚡ Remplacer le glossaire par `glossaire.json` (≈ 129 termes, 9 thèmes, 4 niveaux : court, débutant, analogie, précis).
- ⚡ Définition intégrée à la première occurrence du terme dans le texte (champ `court`), puis bulle pour le détail.
- ⚡ Fiche de preuve par graphique et par tuile (formule, pas à pas avec valeurs réelles, algorithme, alternatives, limites, jury) à partir des 8 fiches de chapitre.
- ⚡ Page « Méthode » : données, période, nettoyage, graine, plis, scellés.
- ⚡ Lien de preuve par élément : fichier de résultat, test, scellé, commande de rejeu (en texte copiable).
- ⚡ Afficher « exploratoire » ou « scellé » sur chaque chiffre.
- 👤 Valider l'échelle ZTF et les critères de nettoyage auprès de l'équipe (30 min à 2 h).
- 👤 Choisir un cas fonctionné (un astéroïde de bout en bout) et vérifier chaque chiffre à la main (1 jour).
Livrables : 8 chapitres enrichis, glossaire v2, page Méthode, cas fonctionné.

### Trimestre 2 : interactions et preuves rejouables (mois 4-6)
- ⚡ Calculateurs pédagogiques : seconde d'arc/pièce, dex/facteur, médiane vs moyenne, IC95 par bootstrap rejouable, grille de distance/vitesse.
- ⚡ Démonstration de la fuite : un jeu à deux boutons « mélanger » / « couper dans le temps » sur les 1 839 cellules.
- ⚡ Tableaux alternatifs pour chaque graphique (`<table>` dans un `<details>`).
- ⚡ Recherche dans la page et sommaire par chapitre.
- ⚡ Test automatisé de la page : tout chiffre affiché retrouvé dans un JSON (CI).
- 👤 Exécuter les commandes de rejeu sur une machine vierge et noter les écarts (2 à 3 jours).
- 👤 Re-sceller les résultats exploratoires si l'équipe le décide (jours).
Livrables : 5 à 6 interactions, test de cohérence page/données, rejeu vérifié.

### Trimestre 3 : relecture humaine et tests utilisateurs (mois 7-9)
- 👤 Tests avec 8 à 12 vrais débutants (non scientifiques), par séances de 45 min, tâche : « expliquez-moi ce que montre ce graphique ». Mesurer termes non compris, temps, abandons.
- 👤 Revue par un astronome (mécanique céleste, astrométrie) : modèle physique, unités, DE440, temps de lumière.
- 👤 Revue par un statisticien : IC, bootstrap, Wilcoxon, puissance, test de multiplicité.
- 👤 Test de lecture sur téléphone (iOS et Android) avec 5 personnes.
- 👤 Audit d'accessibilité avec lecteur d'écran (VoiceOver, NVDA) et utilisateur de lecteur d'écran.
- ⚡ Corriger tout ce que ces tests ont fait remonter (lot par lot).
Livrables : rapport de tests, liste de corrections, glossaire révisé par les termes mal compris.

### Trimestre 4 : consolidation, diffusion, traduction (mois 10-12)
- 👤 Traduction anglaise relue par un natif (glossaire + 8 chapitres).
- ⚡ Version imprimable/PDF et page « Comment citer ».
- ⚡ Polices hébergées en local, erreur console corrigée, versions de la page datées.
- 👤 Soutenance blanche devant un jury : questions pointilleuses, réponses consignées dans les fiches « jury ».
- 👤 Relecture finale par l'enseignant ou un expert extérieur ; publication d'un rapport d'honnêteté (ce qui est prouvé, exploratoire, non prouvé).
- ⚡ Archivage : dépôt de la page, des fiches et des scellés avec un identifiant citable.
Livrables : version EN, PDF, rapport d'honnêteté, page archivée.

### Ce qui peut commencer aujourd'hui sans personne d'autre
Glossaire v2, intégration des définitions courtes, fiches de preuve (formules, pas à pas, algorithmes), page Méthode, statuts « exploratoire/scellé », tableaux alternatifs, recherche, test de cohérence page/données. Tout le reste (tests utilisateurs, experts, traduction native, soutenance) demande du temps humain réel.

## 4. Limites de cet audit
- Page rendue seulement à 390 px et seulement au chapitre 3 ; les autres chapitres sont jugés sur le code.
- Aucun lecteur d'écran n'a été utilisé.
- Les affirmations sur le dépôt (scellés, tests) viennent d'un listage de dossiers, pas d'une lecture du code des scripts.
- Nettoyage : deux captures d'écran Playwright et un serveur local (port 8772) sont restés en place, la suppression ayant été refusée par le système de permissions. À supprimer : `/Users/hugob/Dev/.playwright-mcp/audit-mobile-nuit.png` ; arrêter le serveur `http.server 8772`.
