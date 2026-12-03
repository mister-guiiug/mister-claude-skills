# Règles contrôlées

Source : `AGENTS.md` de l’espace de travail et documentation du socle `dev-pwa-config`, lus le 2026-12-03.

## Contrôlées par `scripts/conformite.py`, sur les clones

| Code | Gravité | Règle | Correction |
| --- | --- | --- | --- |
| `licence` | défaut | la licence couvre tout le compte | ajouter `LICENSE` |
| `secrets-inherit` | défaut | secrets passés nommément, jamais `secrets: inherit` | nommer les secrets que le réutilisable déclare |
| `package-json` | défaut | `package.json` lisible | réparer le fichier |
| `agents` | dette | consignes locales pour les agents | ajouter un `AGENTS.md` court, qui renvoie à celui de l’espace de travail |
| `renovate` | dette | montées suivies par Renovate | ajouter `renovate.json` sur le modèle du squelette |
| `nvmrc` | dette | version de Node fixée par `.nvmrc` | ajouter `.nvmrc` |
| `lockfile` | dette | `npm ci` exige un lockfile | régénérer `package-lock.json` sous la version de Node de `.nvmrc` |
| `permissions` | dette | bloc `permissions` au niveau de l’appelant | `permissions: contents: read`, ou les droits minimaux |
| `uses-epingle` | dette | workflows du socle appelés à l’étiquette majeure | `@v<majeure>` sauf raison écrite |
| `travail-racine` | dette | le jetable va dans `_agent/` | déplacer ou supprimer |
| `agent-ignore` | info | `_agent/` dans `.gitignore` | l’ajouter au fil d’une PR, pas en masse |
| `socle` | info | version du socle déclarée | comparer à la dernière publiée |

Le script ignore les commentaires des workflows : un commentaire qui dit « pas de `secrets: inherit` » ne compte pas.

## Contrôlées par la skill, en ligne

| Contrôle | Gravité | Source |
| --- | --- | --- |
| Ruleset absent ou `disabled` sur un dépôt public | défaut | `gh api repos/mister-guiiug/<depot>/rulesets` |
| PWA de la famille absente de `FAMILY_APPS` | dette | `dev-pwa-config/apps-catalog.js` |
| PWA sans `env.manifest` | dette | rubrique `envManifest` du relevé |
| Analyse de code désactivée | dette | rubrique `scanningOff` du relevé |
| Verdicts de `pwa-doctor` | repris tels quels | `npx pwa-doctor --strict` |

## Hors du périmètre PWA

`mister-commitia` et `miss-ticket` sont en Rust, `mister-tv-webos` vise webOS, `mister-parc-mcp` est en Python. Pour eux, seuls valent la licence, les consignes, les workflows et le ruleset. Ne pas leur reprocher l’absence de `.nvmrc` ou de catalogue.
