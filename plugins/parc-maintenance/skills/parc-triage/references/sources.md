# Sources du point du parc

Relevé fait le 2026-12-03 sur les dépôts `parc-dashboard` et `mister-parc-mcp`. Si un champ décrit ici manque dans la réponse lue, le dire plutôt que le supposer : la forme a pu changer.

## 1. Serveur MCP `mister-parc`, de préférence

Serveur en lecture seule qui sert le relevé du tableau de bord sans le recalculer. Chaque réponse porte `genere`, la date du relevé.

| Outil | Pour |
| --- | --- |
| `parc_etat` | chiffres clés, version du socle, rubriques « À faire », ce qui a bougé |
| `parc_a_faire` | la liste « À faire » détaillée, filtrable par niveau ou par rubrique |
| `parc_echecs` | workflows rouges sur la branche par défaut, avec job et étape |
| `parc_prs` | PR ouvertes du compte et état de leur CI |
| `parc_alertes` | alertes Dependabot et CodeQL par dépôt |
| `parc_sites` | code HTTP, temps de réponse, production comparée à `main` |
| `parc_renovate` | ce que Renovate attend et ce qu’il ne sait pas résoudre |
| `parc_journal` | dernières transitions vues par le relevé |

Connexion, si l’outil n’est pas disponible : `claude mcp add --transport http mister-parc https://mister-parc-mcp.fastmcp.app/mcp`. Le serveur est derrière une authentification réservée aux membres de l’organisation Horizon `mister-guiiug`. Sans elle, passer aux fichiers publics.

## 2. Fichiers publics du tableau de bord

Publiés à chaque relevé à côté de la page `https://mister-guiiug.github.io/parc-dashboard/` :

| Fichier | Taille indicative | Contenu |
| --- | --- | --- |
| `a-faire.json` | environ 30 Ko | `genere`, `items[]` avec `cle`, `niveau`, `titre`, `n`, `details[]` |
| `reparations.json` | quelques Ko | `genere`, `mode`, `actions`, `reportees`, `escalades`, `horsPortee`, `couverture`, `suivi` |
| `donnees.json` | environ 600 Ko | le modèle complet de la page : `depots`, `echecs`, `motifsPartages`, `socle`, `historique`, `journal`… |

Lire `a-faire.json` et `reparations.json` en entier. Ne pas charger `donnees.json` dans la conversation : le télécharger avec `curl -sS -o` dans un dossier de travail, puis n’en extraire que le champ utile.

Le détail d’une rubrique dépend de sa nature : `depot` et `n` pour un rouge ; `paquet`, `cible`, `gravite` et `depots[]` (`depot`, `version`, `transitif`) pour une montée.

## 3. `gh` en direct, en dernier recours

Pour revérifier un sujet ou couvrir ce que le relevé ignore :

- `gh run list -R mister-guiiug/<depot> --branch main -L 3`
- `gh pr list -R mister-guiiug/<depot> --state open`
- `gh api repos/mister-guiiug/<depot>/rulesets --jq '.[].enforcement'`

Commandes de lecture seulement. Signaler dans le point ce qui vient de `gh` et non du relevé.

## Niveaux

| Niveau | Sens | Dans le point |
| --- | --- | --- |
| `critique` | quelque chose est cassé ou inaccessible | À traiter maintenant |
| `attention` | risque ou écart qui se dégrade | À traiter maintenant, après le critique |
| `decision` | attend un arbitrage du propriétaire | Décisions qui t’attendent |
| `entretien` | montées et ménage sans urgence | Entretien |

## Orientation des rubriques

| Rubrique (`cle`) | Niveau | Suite proposée |
| --- | --- | --- |
| `rouges`, `graves` | critique | `ci-failure-diagnostic`, agent `ci-doctor` |
| `sites`, `fonctionne`, `mortes`, `introuvables` | critique | agent `ci-doctor`, puis le dépôt concerné |
| `prod`, `fugaces`, `sonde` | attention | agent `ci-doctor` |
| `alertes`, `scanning`, `scanningOff` | attention | `security-alert-triage` |
| `rulesets` | attention | `repo-conformity-audit` pour le constat ; l’application (`node scripts/apply-rulesets.mjs <depot>` depuis `dev-pwa-config`) reste à l’utilisateur |
| `envManifest`, `dossiersIncertains`, `doublons` | attention | `repo-conformity-audit` ou `doc-drift-check` pour le constat, puis l’utilisateur |
| `prs` | decision | `pr-review` ou agent `parc-reviewer`, puis fusion par l’utilisateur |
| `majeures`, `remplacer` | decision | arbitrage de l’utilisateur, puis `dependency-upgrade` ou agent `upgrade-runner` |
| `publier` | decision | agent `socle-steward` prépare la PR de release ; la publication reste à l’utilisateur |
| `correctifs`, `renovate` | entretien | Renovate, ou `dependency-upgrade` regroupé par paquet ; `multi-repo-campaign` au-delà de trois dépôts |
| `socle` | entretien | `consumer-migration` ou agent `upgrade-runner` |

Une rubrique absente de cette table : la présenter telle que le relevé la titre, avec la suite `[à compléter]`.

## Réparateur

`reparations.json` dit ce que le réparateur du tableau de bord fait seul :

- `mode` : `a-blanc` signifie qu’il simule et n’a rien exécuté. Le dire, et ne pas présenter ses actions comme faites.
- `couverture[]` : pour chaque rubrique, `auto` (le réparateur agit), `script` (un script existe, quelqu’un doit le lancer) ou `humain`.
- `horsPortee[]` : ce qu’il refuse de toucher, avec la raison (par exemple un workflow qui déploie ou publie). Ces sujets reviennent à l’utilisateur.
- `suivi` : réparations déjà tentées et leur date. Une relance déjà faite ne se repropose pas.
