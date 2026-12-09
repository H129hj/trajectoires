# Contribuer

## Mise en route

```sh
make install && make data && make test
```

## Workflow git

1. **Une tâche du backlog = une branche** depuis `main` : `feat/t09-lancer-o1`, `fix/…`, `docs/…`, `test/…`.
2. **Commits petits et au format conventionnel** : `type(portée): résumé`, puis une ligne vide et le pourquoi. Types : `feat`, `fix`, `refactor`, `test`, `docs`, `data`, `build`, `ci`, `chore`.
3. **Rebase sur `main`** avant d'ouvrir la PR : `git fetch && git rebase origin/main`.
4. **Pull request relue par un autre rôle** que l'auteur (binômes dans `docs/gestion-projet.md`). On fusionne en squash ou en rebase, sans commit de fusion inutile.
5. **`main` reste toujours vert** : `make test` passe avant chaque fusion, et la CI le vérifie.

## Règles qui ne se négocient pas

- **`registry/`** : on y ajoute des fichiers, on n'en modifie jamais aucun (`tests/test_registre.py` le vérifie). Chaque ajout est marqué par un tag annoté.
- **Aveugle** : aucune observation des 20 objets d'O1 n'entre dans `data/raw/` avant le lancement d'O1.
- **Résultats** : un résultat se verse avec le code qui l'a produit, une fois le calcul terminé.
- **Historique** : pas de réécriture de l'historique sur une branche partagée, pas de commit antidaté, pas de secret.
