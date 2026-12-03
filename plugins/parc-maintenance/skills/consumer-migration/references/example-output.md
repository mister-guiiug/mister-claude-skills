# Exemple de sortie, fictif

Exemple fictif : la version 9.4.0, le module `exemple-format` et les applications `miss-exemple`, `miss-demo`, `mister-exemple` sont inventés.

---

**Socle 9.4.0**, publiée (release `v9.4.0` trouvée). Elle promeut `exemple-format`, que `miss-exemple` et `miss-demo` avaient chacune écrit, et monte la pair `exemple-icons` en 2.x.

## Plan

| Application | Socle actuel | Pairs à aligner | Copie à retirer | Vague |
| --- | --- | --- | --- | --- |
| `pwa-starter-kit` | 9.3.2 | `exemple-icons` 2.0.0 | aucune | 1 |
| `miss-exemple` | 9.3.2 | `exemple-icons` 2.0.0 | `src/utils/format.ts` | 2, pilote |
| `miss-demo` | 9.2.0 | aucune | `src/lib/formatDate.ts` | 3 |
| `mister-exemple` | 9.3.2 | aucune | aucune | 3 |

Simulation `migrate-consumers.mjs 9.4.0` : 4 consommateurs trouvés, les lignes ci-dessus. J’attends ton accord pour la vague 1.

## Couverture après exécution

3 applications sur 4 avec une PR verte. `miss-demo#14` est rouge : sa copie gérait les fuseaux horaires, pas le module du socle. Copie gardée, manque signalé pour le socle.
