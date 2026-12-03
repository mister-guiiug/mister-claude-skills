# Où vérifier une affirmation

| Affirmation | Source actuelle | Commande ou outil |
| --- | --- | --- |
| Version de Node du runner | `.nvmrc` des dépôts, journal d’un run récent | `gh run view <id> -R mister-guiiug/<depot> --log` puis chercher `node-version` |
| Version de npm du runner | celle fournie avec cette version de Node | journal du run, ou notes de version de Node |
| Étiquette des workflows réutilisables | `uses:` des appelants, étiquettes du socle | `gh api repos/mister-guiiug/dev-pwa-config/git/matching-refs/tags/v --jq '.[].ref'` |
| Version publiée du socle | dernière release | `gh release view -R mister-guiiug/dev-pwa-config` |
| Dépôts protégés par un ruleset | API des rulesets | `gh api repos/mister-guiiug/<depot>/rulesets --jq '.[].enforcement'` |
| Nombre de dépôts, d’applications | relevé du tableau de bord, catalogue | outil `parc_etat` du serveur MCP `mister-parc`, `FAMILY_APPS` de `apps-catalog.js` |
| Adoption d’un module ou d’une règle | relevé du socle | outils `socle_usage`, `socle_module` ; `showroom/adoption.js` du socle |
| Commits portant une signature d’assistant | historique | `git log --format=%B -n 200` dans le clone, compter les lignes refusées |
| Comportement d’un outil (`npx`, npm, Pages) | documentation de l’éditeur, à sa version actuelle | citer l’URL et la version |
| Stack cible | section « Stack cible » du `README.md` du socle | lire le fichier à sa version publiée |

## Règles de verdict

- **À jour** : la source dit la même chose aujourd’hui.
- **Périmée** : la source dit autre chose ; citer la commande et sa sortie utile.
- **Invérifiable** : pas de source accessible (dépôt privé, outil disparu) ; dire ce qui manque.
- Une mesure datée « 117 sur 144 le 13/09 » reste vraie à sa date : elle n’est périmée que si le texte l’utilise au présent (« ce dépôt a… »).
