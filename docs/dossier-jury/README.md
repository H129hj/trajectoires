# Dossier du jury

Pour chaque graphique, tableau et chiffre du Laboratoire : ce qui est calculé, la formule, un calcul pas à pas avec nos valeurs, l’algorithme et pourquoi lui, les alternatives mesurées, le code et le test qui le prouvent, le sceau, les limites et les questions qu’un jury poserait.

| Chapitre | Fiches |
|---|---|
| [1. Accueil : la question et la réponse en bref](chapitre-1.md) | 10 |
| [2. Les données et leur nettoyage](chapitre-2.md) | 9 |
| [3. Une seule nuit : la direction, pas la distance](chapitre-3.md) | 17 |
| [4. Plusieurs nuits : l’orbite se précise](chapitre-4.md) | 11 |
| [5. La loi de précision : de combien on se trompe](chapitre-5.md) | 17 |
| [6. Nos mesures sur les images](chapitre-6.md) | 31 |
| [7. Des pixels à l’orbite](chapitre-7.md) | 24 |
| [8. Bien tester : validation croisée contre validation dans le temps](chapitre-8.md) | 15 |

- [Glossaire par thèmes](glossaire.md) : 129 termes
- [Écarts et corrections](ecarts.md) : 7 corrigés, 75 ouverts
- [Audit noté du Laboratoire](audit-du-laboratoire.md)

Régénérer : `make jury`. Vérifier un sceau : `shasum -a 256 registry/<fichier>.json`, à comparer à `tests/test_registre.py`.