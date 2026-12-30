# Changelog, parc-maintenance

Évolutions du plugin `parc-maintenance`. Sa version, dans `.claude-plugin/plugin.json`, suit la dernière version de ce fichier : le validateur fait une erreur si elles divergent.

## [Non publié]

## [0.4.0] - 2026-12-30

### Ajouté

- Skill `product-audit` (N1) : audite les produits du parc et propose des chantiers classés et prouvés, sur la technique, le fonctionnel, la maintenabilité, l’UX/UI et les axes que la demande ne cite pas. Essai réel des sites, relecture contradictoire, quatre fichiers de rapport hors de tout dépôt. Elle s’arrête à la proposition.
- Deux cas de déclenchement pour la nouvelle skill.

### Modifié

- Conventions : une skill N1 peut écrire son rapport dans un dossier `_sujet-…/` de l’espace de travail, hors de tout dépôt.

## [0.3.2] - 2026-12-30

### Modifié

- Décision du propriétaire : un agent peut fusionner une PR verte quand le propriétaire le demande explicitement. La garde ne bloque plus `gh pr merge`. Les autres blocages ne changent pas.

## [0.3.1] - 2026-12-22

### Corrigé

- `parc-self-healing-mode` 1.0.1 : une PR dont GitHub calcule encore l’état n’est plus dite bloquée par une règle, et une PR fusionnée pendant le relevé en sort. Quatre pannes rencontrées pendant le premier tour rejoignent les corrections connues.

## [0.3.0] - 2026-12-22

### Ajouté

- Skill `parc-self-healing-mode` (N2) : vide les PR de dépendances en attente sur tout le parc. Relevé classé, cause des rouges et état du même workflow sur `main`, corrections connues, vagues de fusion préparées, contrôle de `main` après chaque vague. `scripts/tour.py` et son test. Le plafond N2 ne change pas : la commande `fusionner` du script appartient au propriétaire, elle exige un terminal et un « oui » tapé.
- Garde : `tour.py fusionner` est refusée à un agent.
- Deux cas de déclenchement pour la nouvelle skill.

## [0.2.0] - 2026-12-03

Lots 2 et 3. Le plafond d’autonomie passe de N1 à N2, par décision du propriétaire du 2026-12-03 : les agents et skills N2 écrivent sur une branche et ouvrent une PR, ils ne fusionnent, ne poussent sur `main` et ne publient jamais. Les skills N1 restent en lecture seule.

### Ajouté

- Skill `dependency-upgrade` (N2) : montée de version d’une dépendance dans une app, après arbitrage, avec plan, branche, vérifications locales et PR. Lockfile régénéré par le npm de la version de Node de `.nvmrc`.
- Skill `consumer-migration` (N2) : migration des apps consommatrices vers une nouvelle version du socle `dev-pwa-config`, avec `migrate-consumers.mjs` à blanc d’abord, une PR par app.
- Skill `promotion-scout` (N1) : repère le code répété dans au moins deux apps et le propose au socle, selon la règle « le socle promeut, il n’invente pas ».
- Skill `repo-conformity-audit` (N1) : audit des conventions du parc (licence, `secrets: inherit`, `AGENTS.md`, Renovate, `.nvmrc`, lockfile, permissions, épinglage, fichiers de travail à la racine) avec `scripts/conformite.py` et son test.
- Skill `doc-drift-check` (N1) : repère les affirmations datées (mesures, révisions, dates) d’une documentation et les confronte à leur source de vérité, avec `scripts/affirmations_datees.py` et son test.
- Skill `multi-repo-campaign` (N2) : campagne sur plusieurs dépôts dans un dossier `_sujet-<nom>/campagne.json`, par vagues, avec un arrêt obligatoire pour la validation de l’utilisateur entre deux vagues ; `scripts/campagne.py` et son test.
- Skill `parc-routine` (N1) : routines planifiées sans interaction (`triage-quotidien`, `ci-rouges`, `alertes-securite`, `prs-en-attente`) avec `scripts/run_routine.py` : `claude -p` en lecture seule, plafond de dépense, rapport daté, ligne ALERTE ou RAS, journal `journal-routines.jsonl`, code de sortie pour le planificateur. Modèles GitHub Actions pour une routine et pour la revue automatique des PR (commentaire seulement, forks exclus).
- Skill `parc-report` (N1) : indicateurs d’une période à partir des campagnes et du journal des routines (PR sans correction majeure, délai médian, interventions humaines, coût et alertes des routines) et ce qui n’est pas mesuré ; `scripts/indicateurs.py` et son test.
- Skill `parc-doctor` (N1) : contrôle de santé du poste sans rien changer (Python et la garde, git, gh et son authentification, Claude Code, plugin, serveur MCP, fraîcheur du tableau de bord, variables qui font échouer les routines, dossiers de l’espace de travail), avec `scripts/docteur.py` et son test.
- `ci-failure-diagnostic` 1.1.0 : journal des diagnostics `scripts/journal_diagnostics.py` (`chercher`, `noter`, `confirmer`, `lister`), en ajout seul et hors dépôt. Les cas voisins déjà tranchés orientent la lecture, la vraie cause des diagnostics infirmés est gardée. `parc-report` 1.1.0 en tire le taux de diagnostics confirmés, global et par niveau annoncé.
- `multi-repo-campaign` 1.1.0 : arrêt d’urgence (`suspendre`, `reprendre`), immédiat sur un stop de l’utilisateur, qui liste les PR ouvertes et le travail commencé ; attente plafonnée des CI (`relever --attendre`, 60 minutes au plus). `parc-report` compte les arrêts d’urgence.
- `dependency-upgrade` et `consumer-migration` 1.1.0 : accord explicite avant d’ouvrir les PR, et conduite à tenir sur un stop.
- Agents `upgrade-runner` (montées et migrations par PR) et `socle-steward` (changements et PR de release dans `dev-pwa-config`), en N2.
- Garde `hooks/garde.py`, crochet `PreToolUse` sur Bash, actif dans toute session où le plugin est activé : bloque `gh pr merge`, `gh pr review --approve`, le push forcé, sur `main` ou `master`, de suppression ou d’étiquettes, les publications (`npm publish`, `changeset publish`, `gh release create`), `apply-rulesets`, l’écriture par `gh api`, les secrets, variables, réglages de dépôt et le lancement de workflows. Levée pour une session : `PARC_MAINTENANCE_GARDE=desactive`.
- Dix-huit cas de déclenchement pour les neuf nouvelles skills.

### Modifié

- Chaque agent déclare sa ligne « Autonomie : Nx ». `parc-lead` oriente aussi vers `upgrade-runner`, `socle-steward` et les nouvelles skills. `ci-doctor` peut chercher et noter au journal des diagnostics, jamais confirmer.
- `parc-triage` 1.1.0 : la table d’orientation confie les montées, migrations, conformité, documentation et release du socle aux nouvelles skills et agents ; fusion, publication et rulesets restent à l’utilisateur.
- `ci-failure-diagnostic` et `pr-review` 1.0.1 : la règle « lockfile npm 10 » est remplacée par « lockfile du npm de la version de Node de `.nvmrc` ». La CI tourne sous Node 26.13.1, donc npm 11, au relevé du 2026-12-03.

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
