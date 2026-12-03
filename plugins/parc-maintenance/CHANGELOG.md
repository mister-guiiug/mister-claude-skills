# Changelog, parc-maintenance

Évolutions du plugin `parc-maintenance`. Sa version, dans `.claude-plugin/plugin.json`, suit la dernière version de ce fichier : le validateur fait une erreur si elles divergent.

## [Non publié]

## [0.1.0] - 2026-12-03

Premier lot, en lecture seule (autonomie N1) : comprendre l’état du parc et préparer les décisions, sans rien modifier.

### Ajouté

- Skill `parc-triage` : point du parc à partir du relevé du tableau de bord (serveur MCP `mister-parc`, ou les fichiers publics `a-faire.json`, `donnees.json` et `reparations.json`). Classe par niveau, signale ce que le réparateur couvre déjà, confie chaque sujet à la bonne skill ou à l’utilisateur, et date le relevé.
- Skill `ci-failure-diagnostic` : diagnostic d’un workflow rouge à partir de son journal. Échecs regroupés, cause probable avec la ligne qui la prouve, origine dans l’application ou dans un workflow réutilisable du socle, action à valider.
- Skill `security-alert-triage` : tri des alertes Dependabot et CodeQL. Exposition en production, version corrigée, regroupement par paquet sur tout le parc, priorité, motif proposé pour écarter une alerte.
- Skill `pr-review` : revue indépendante d’une Pull Request selon les règles du compte (signature d’assistant, origine des configs, doublon du socle, `secrets: inherit`, lockfile, changeset, tests), avec des constats gradués et un avis.
- Agents `parc-lead` (point d’entrée, priorise et oriente), `ci-doctor` (CI rouges, sites, production) et `parc-reviewer` (relecteur qui n’a pas écrit ce qu’il relit). Aucun ne peut écrire de fichier.
- `metadata.autonomie` sur chaque skill, que le validateur contrôle contre le plafond du plugin (N1).
- Huit cas de déclenchement dans `evals/`, dont chaque cas négatif relève d’une skill voisine du plugin.
