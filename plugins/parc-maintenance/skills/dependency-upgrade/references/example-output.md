# Exemple de sortie, fictif

Exemple fictif : les dépôts `miss-exemple`, `miss-demo`, `mister-exemple`, le paquet `exemple-lib` et les numéros de PR sont inventés.

---

## Plan proposé

`exemple-lib` 3.2.1 → 3.4.0, mineure, demandée par la rubrique `correctifs` du relevé du 2026-12-03.

| Dépôt | Actuelle | Cible | Vague | Note |
| --- | --- | --- | --- | --- |
| `miss-exemple` | 3.2.1 | 3.4.0 | 1, pilote | le plus testé des trois |
| `miss-demo` | 3.2.1 | 3.4.0 | 2 | |
| `mister-exemple` | 3.1.0 | 3.4.0 | 2 | PR Renovate #31 déjà ouverte : pas de nouvelle PR, relecture proposée |

Pas de pair du socle, pas de transitif. J’attends ton accord pour ouvrir la PR pilote.

## Bilan après exécution

| Dépôt | PR | CI | Statut |
| --- | --- | --- | --- |
| `miss-exemple` | #12 | verte | prête à fusionner |
| `miss-demo` | #8 | rouge, `Test` | arrêtée : un test d’instantané dépend du format de date de la 3.4 ; diagnostic joint, correction sur la même branche à valider |
| `mister-exemple` | Renovate #31 | verte | à relire avec `pr-review` |

Lockfiles régénérés sous Node 26.14.0, la version de `.nvmrc`, contrôle de synchronisation de la CI vert.

## À toi

- Fusionner `miss-exemple#12`.
- Décider pour `miss-demo#8` : mettre à jour l’instantané, ou épingler 3.3.
