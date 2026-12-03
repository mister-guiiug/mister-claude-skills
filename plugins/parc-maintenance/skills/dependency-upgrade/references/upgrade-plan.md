# Plan de montée

## Vagues

| Vague | Dépôts | Pourquoi |
| --- | --- | --- |
| 1, pilote | un dépôt représentatif, de préférence actif et bien testé | voir la montée échouer sur un seul dépôt plutôt que sur vingt |
| 2 | deux ou trois dépôts de familles différentes | vérifier que le pilote n’était pas un cas favorable |
| 3 et suivantes | le reste, par lots de cinq à huit | garder des CI lisibles |

Pour un correctif ou une mineure sans rupture annoncée, les vagues 1 et 2 peuvent se fondre. Au-delà de trois dépôts, piloter les vagues avec la skill `multi-repo-campaign`, qui impose une validation de l’utilisateur entre deux vagues.

## Cas particuliers

| Cas | Conduite |
| --- | --- |
| Node (`.nvmrc`) | modifier `.nvmrc` seulement ; le workflow réutilisable lit cette version. Vérifier que le socle accepte la version (`engines`). |
| Dépendance transitive | ne pas ajouter d’`overrides`. Monter le parent qui l’apporte, ou attendre sa version. Le dire dans le bilan. |
| Pair du socle | la montée se fait dans `dev-pwa-config` (agent `socle-steward`), puis `consumer-migration`. |
| Majeur | arbitrage explicite de l’utilisateur ; lire les notes de version de l’amont ; pilote obligatoire. |
| PR Renovate existante | ne pas en ouvrir une autre ; proposer sa relecture par `pr-review`. |
| Dépôt sans `package.json` (Rust, Python) | hors de cette skill ; le signaler. |
| Plusieurs dossiers (`dossier` non nul dans le relevé) | monter chaque `package.json` concerné dans la même PR, et le dire dans le corps. |

## Nommage

- Branche : `chore/deps-<paquet>-<cible>`, caractères non alphanumériques remplacés par `-` (`@scope/nom` donne `scope-nom`).
- Commit : `chore(deps): <paquet> <cible>` ; corps : pourquoi (correctif de sécurité, rupture prévenue, alignement du parc).
- PR : même titre que le commit.

## Arrêts

- CI rouge : arrêter la vague, diagnostiquer. Ne pas pousser un contournement (désactiver un test, relever un plafond) sans le dire en tête de la PR et sans accord.
- `node -v` différent de `.nvmrc` dans le clone : changer de version de Node (nvm, fnm, volta) avant d’installer, sinon le lockfile ne correspondra pas au runner.
- Conflit sur `main` entre deux vagues : récupérer `main`, refaire l’installation, ne jamais forcer.
