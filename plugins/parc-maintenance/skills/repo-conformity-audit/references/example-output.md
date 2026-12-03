# Exemple de sortie, fictif

Exemple fictif : les dépôts et les constats sont inventés pour montrer le format.

---

**Conformité du parc, 2026-12-03.** Clones de l’espace de travail, `git fetch` fait le jour même, 3 dépôts en retard sur `origin/main` remis à jour. Contrôles en ligne : rulesets et catalogue.

| Dépôt | Défauts | Dettes | Infos | Ruleset |
| --- | --- | --- | --- | --- |
| `miss-exemple` | 0 | 1 | 1 | `active` |
| `miss-demo` | 1 | 2 | 2 | `disabled` |
| `mister-outil` | 1 | 0 | 1 | `active` |

## Défauts

- **Ruleset** `miss-demo` : `enforcement` vaut `disabled` (réponse de l’API citée). Correction : `node scripts/apply-rulesets.mjs miss-demo` depuis le socle, geste réservé à toi.
- **`licence`** `mister-outil` : aucun fichier `LICENSE`. Correction : PR qui ajoute la licence du compte.

## Dettes

- **`permissions`** `miss-demo`, `.github/workflows/deploy.yml` : aucun bloc `permissions`.
- **`agents`** `miss-demo`, `miss-exemple` : ni `AGENTS.md` ni `CLAUDE.md`.

## Campagnes possibles

| Correction | Dépôts | Par |
| --- | --- | --- |
| Ajouter un `AGENTS.md` qui renvoie à celui de l’espace de travail | 2 | `multi-repo-campaign` et `upgrade-runner` |
