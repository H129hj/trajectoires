# Contexte du débat 5 : « derrière chaque trajectoire se cache une équation »

Proposition d'Hugo (09/12/2026, mot pour mot) : « forme quadratique et théorie de Galois et trajectoire pensée par l'astronomie, prédiction, et par chaque trajectoire se cache une équation ».

Ce que fait déjà notre méthode (fichiers orbite.py et corps_neuf.py dans le dossier parent, lecture seule) :
- La détermination d'orbite initiale de Gauss se ramène à l'équation de Lagrange, un polynôme de degré 8 en la distance au Soleil r₂ : r⁸ + a r⁶ + b r³ + c = 0 (seuls les termes 8, 6, 3 et 0). Nous le résolvons numériquement (np.roots) ; sur Apophis (décembre 2004) une seule racine physique, ρ = 0,134 UA.
- La région admissible d'un corps neuf (orbite liée au Soleil, pas satellite de la Terre) est découpée dans le plan (distance ρ, vitesse radiale ρ̇) ; l'énergie est quadratique en ρ̇.
- Les incertitudes sont des formes quadratiques (χ², information de Fisher, ellipsoïdes) ; une nuit n'en fixe que 4 directions sur 6.
- Nos trajectoires sont calculées par intégration numérique (Soleil, planètes, Lune, relativité), sans formule fermée.
Faits mesurés : voir contexte.md (Apophis à 1,08″ ; 2029 à 120 km du JPL ; corps neufs : région à 95 % calibrée à 91-94 % avec 24 h de données à l'itération 3, chaînes pas toutes convergées).
