# Instructions projet pour les agents

Ce dépôt est une place de marché de trois plugins Claude Code :

- `career-skills` : skills dédiées à l’optimisation LinkedIn, CV, personal branding et contenu professionnel.
- `business-team` : cinq sous-agents et deux skills pour décider de démarrer une activité, puis la lancer.
- `parc-maintenance` : trois agents et quatre skills en lecture seule pour entretenir le parc de dépôts GitHub mister-guiiug.

## Règles générales

- Ne jamais inventer d’information.
- Si une donnée manque, écrire `Je ne sais pas` ou `[à compléter]`.
- Préserver la confidentialité des informations internes.
- Toujours proposer une version directement copiable.
- Préférer un ton professionnel, sobre et factuel.
- Ne pas utiliser d’em dash.

Exception voulue : l’agent `redacteur` de `business-team` écrit au tutoiement et en phrases courtes, les agents `avocat-du-diable` et `stratege` s’expriment sans ménagement. Ne pas les ramener au ton professionnel et sobre.

`parc-maintenance` a un plafond d’autonomie N1 : ses skills déclarent `metadata.autonomie: "N1"` et ses agents retirent `Write`, `Edit` et `NotebookEdit`. Le validateur le vérifie. Ne pas relever ce plafond sans une décision explicite du propriétaire, consignée dans le CHANGELOG du plugin.

## Usage recommandé

Quand une demande concerne LinkedIn, CV, carrière, personal branding, conférence ou contenu professionnel, sélectionner la skill la plus spécifique dans `plugins/career-skills/skills`.

Quand une demande concerne l’opportunité ou le lancement d’une activité, confier chaque tâche à l’agent de `plugins/business-team/agents` dont c’est le métier, ou passer par `etude-opportunite` pour décider et `lancement-produit` pour lancer.

Quand une demande concerne l’état, les pannes, les alertes ou les PR des dépôts mister-guiiug, passer par `parc-lead` ou par la skill de `plugins/parc-maintenance/skills` la plus spécifique.

Pour les avoir en travaillant dans ce dépôt, installer les plugins depuis la copie locale : `/plugin marketplace add ./`, puis `/plugin install career-skills@mister-guiiug`, `/plugin install business-team@mister-guiiug` et `/plugin install parc-maintenance@mister-guiiug`.
