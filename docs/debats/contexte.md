# Contexte commun du débat (lecture seule)

Idée d'Hugo : prédire la trajectoire d'un corps céleste « neuf » (un astéroïde dont on n'a qu'une nuit d'observations,
voire presque aucune donnée), depuis les données les plus brutes, avec une méthode inventée par nous par itérations,
validée avec robustesse (à l'aveugle, sur données cachées), puis réappliquée à d'autres corps et d'autres domaines.
Toutes les notions doivent être définies, y compris celles encore « en phase de théorème ».

Faits mesurés (09/12/2026, scripts dans ce dossier, rejouables) :
- Apophis recalculé de zéro depuis 8 162 observations brutes du Minor Planet Center (aucun élément d'orbite publié n'a été lu) :
  prédiction d'observations cachées à 1,08″ (médiane) ; approche de 2029 à 38 132 km du centre de la Terre contre
  38 012 km pour le JPL, soit 22 fois l'incertitude que notre calcul annonçait (surconfiance). Causes probables : effet
  Yarkovsky absent, pas de radar, pas de débiaisage des catalogues d'étoiles, pondération uniforme.
- Corps neuf, banc à l'aveugle sur 20 géocroiseurs découverts en sept.-nov. 2025, tirés au sort : avec 24 h de données,
  région à 95 % de 0,5′ de rayon à J+1, qui contient la vérité ~91 % du temps ; à J+30, couverture ~76 % (surconfiance
  croissante). Avec un tracklet de 3 h, la région dépasse souvent la moitié du ciel au-delà de J+3.
- Six relectures ont trouvé un défaut majeur : deux a priori incohérents (rapport ρ⁵) et des chaînes MCMC non convergées ;
  l'itération 3 corrige, ses résultats sont en cours.
- La vérité terrain vient d'objets RE-OBSERVÉS (biais de sélection : les objets perdus sont absents).

Positions de fond déjà exprimées (première ronde, sept regards : géomètre, physicien, mathématicien, astronome,
data scientist, philosophe des sciences, ingénieur d'autres domaines) — en résumé :
- On ne prédit jamais « l'objet » mais une loi sur des mesures futures ; l'objet est une hypothèse de liaison (presque tous),
  contre un réalisme qui invoque les sondes qui touchent l'astéroïde (OSIRIS-REx) et la convergence des observateurs.
- Une nuit fixe 4 paramètres sur 6 ; la distance et la vitesse radiale viennent de l'a priori ; frontière individu/population
  proposée : gain d'information KL(posterior‖prior) ; contre : un a priori fort donne l'illusion d'un individu.
- Valider = calibration + finesse + score propre + registre pré-enregistré ; contre : Duhem-Quine, biais de sélection,
  contamination du jeu de test par les itérations, sens d'une probabilité d'un cas unique.
- Transfert : la structure d'inférence se transfère, pas la dynamique ; contre : réflexivité (Goodhart, Lucas, Hacking),
  absence de lois de conservation hors physique.
- Valeur : apprentissage et contre-validation indépendante ; contre : réinvention de Gauss/Milani, le MPC et le JPL
  ont des décennies d'avance, risque de dispersion.
