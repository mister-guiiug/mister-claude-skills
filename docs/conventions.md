# Conventions de rédaction des skills

## Structure d’une skill

```text
plugins/career-skills/skills/<nom-kebab-case>/
  SKILL.md                        obligatoire
  references/quality-checklist.md conseillé, spécifique au domaine
  references/example-output.md    conseillé, exemple fictif signalé comme tel
  templates/prompt-template.md    conseillé
```

Créer le squelette avec :

```bash
python scripts/new_skill.py ma-skill --description "Fait X. Utiliser quand l’utilisateur demande Y."
```

## Frontmatter

```yaml
---
name: ma-skill
description: Fait X. Utiliser quand l’utilisateur demande Y ou Z.
metadata:
  version: "1.0.0"
  updated: "2026-08-03"
---
```

Règles :

- `name` en kebab-case minuscule, identique au nom du dossier.
- Au premier niveau, seulement `name`, `description`, `license`, `compatibility`, `metadata` et `allowed-tools` : claude.ai et l’API Skills refusent toute autre clé, alors que Claude Code l’ignore sans rien dire. Le validateur en fait une erreur.
- `metadata.version` au format `x.y.z`. Incrémenter le correctif pour une reformulation, le mineur pour une nouvelle section ou un nouveau livrable, le majeur si le périmètre de la skill change.
- `metadata.updated` au format `AAAA-MM-JJ`, mis à jour à chaque modification du `SKILL.md`.
- `description` en une seule ligne, elle sert à deux choses : dire ce que fait la skill et dire quand la déclencher. C’est le seul élément que Claude lit pour choisir une skill, le corps du `SKILL.md` n’est chargé qu’après sélection.
- Ne pas utiliser ` : ` dans la `description` sans guillemets, la valeur devient un YAML invalide et la description est ignorée. Écrire une virgule, ou entourer la valeur de guillemets doubles.
- Inclure les mots que l’utilisateur emploiera réellement : `photo de profil`, `abstract`, `ATS`, `radar technologique`, `headline`.

## Sections attendues dans le corps

1. `## Principes non négociables`
2. `## Données d’entrée attendues`
3. `## Mission`
4. `## Déclencheurs`
5. `## Méthode`
6. `## Livrables spécifiques`
7. `## Format de sortie recommandé`
8. `## Checklist qualité avant réponse`
9. `## Ressources`

La section `Ressources` cite chaque fichier de `references/` et de `templates/`, avec le moment où le lire. Claude ne lit un fichier annexe que si `SKILL.md` le lui indique : un fichier non cité ne sert à rien, et le validateur en fait une erreur.

Les sections intermédiaires spécifiques au domaine sont libres, voir `technology-watch` avec son format radar ou `linkedin-profile-photo-prompt` avec sa structure de prompt.

## Exemple de sortie

Chaque skill fournit un `references/example-output.md`. C’est le levier le plus fort sur la qualité de sortie, il montre le niveau de détail attendu mieux qu’une consigne.

Règles :

- L’exemple commence par une mention explicite de son caractère fictif.
- Il ne contient aucune donnée réelle sur une personne ou une organisation.
- Il montre les contrôles appliqués et les `[à compléter]`, pas seulement le résultat final.
- Il reste court, un exemple qui dépasse deux écrans ne sera pas lu.

## Checklist qualité

Chaque skill fournit un `references/quality-checklist.md` spécifique à son domaine. Les sections `Exactitude` et `Confidentialité` constituent le socle commun, le reste doit être propre à la skill. Deux checklists identiques dans deux skills signalent que l’une des deux n’a pas été travaillée.

## Règles de rédaction

- Ne jamais inventer de donnée, écrire `Je ne sais pas` ou `[à compléter]`.
- Pas d’em dash, la règle est vérifiée automatiquement par le validateur.
- Ton professionnel, sobre et factuel.
- Toujours proposer une version directement copiable.
- Garder chaque skill autonome, ne pas créer de dépendance vers un fichier hors de son dossier, une skill doit rester copiable seule dans `~/.claude/skills`.

## Agents de plugin

Un plugin peut fournir des sous-agents, un fichier par agent dans `plugins/<plugin>/agents/<nom>.md`. Exemple : `business-team`.

```yaml
---
name: mon-agent
description: Fait X. Utiliser quand l’utilisateur demande Y. Ne fait pas Z.
tools: Read, Glob, Grep
---
```

Règles :

- `name` en kebab-case minuscule, identique au nom du fichier sans `.md`.
- `description` en une seule ligne, avec la condition de déclenchement. Dire aussi ce que l’agent ne fait pas, pour que Claude ne lui confie pas une tâche voisine.
- `tools` limite l’agent aux outils de son métier. Sans `tools`, il hérite de tous les outils.
- `hooks`, `mcpServers` et `permissionMode` sont ignorés pour un agent de plugin, le validateur en fait une erreur.
- Le corps contient les consignes de l’agent, avec une section sur ce qu’il ne fait pas.
- Un plugin qui a son propre `CHANGELOG.md` y suit sa version, sinon il suit celui de la racine.

## Niveau d’autonomie

Une skill qui agit sur autre chose que la conversation déclare ce qu’elle a le droit de faire, sous `metadata` :

```yaml
metadata:
  version: "1.0.0"
  updated: "2026-12-03"
  autonomie: "N1"
```

| Niveau | Ce que la skill et ses agents peuvent faire |
| --- | --- |
| `N1` | lire, analyser et rédiger, sans rien modifier hors de la conversation |
| `N2` | écrire sur une branche et ouvrir une Pull Request, sans fusion ni publication |
| `N3` | agir directement sur une plateforme ou un dépôt partagé |

Un plugin peut avoir un plafond, dans `AUTONOMIE_MAX` de `scripts/validate_structure.py`. Le validateur exige alors `metadata.autonomie` sur chacune de ses skills, et une ligne `Autonomie : Nx` dans le corps de chacun de ses agents. Il refuse un niveau au-dessus du plafond, et un agent N1 qui garde `Write`, `Edit` ou `NotebookEdit`. Retirer ces outils par `disallowedTools` plutôt que lister `tools` : l’agent garde ainsi les outils des serveurs MCP de l’utilisateur, dont le nom n’est pas connu d’avance.

`Bash` reste permis en N1, pour les commandes de lecture comme `gh run view` : ce sont les consignes de l’agent qui interdisent les commandes qui écrivent. Le dire dans la section « Ce que tu ne fais pas ».

N1 n’écrit dans aucun dépôt. Seules exceptions : les journaux du plugin (rapports de routines, journal des diagnostics), tenus par les scripts des skills dans un dossier `_…` de l’espace de travail, hors de tout dépôt, en ajout seul ; et le rapport de `product-audit`, dans un dossier `_sujet-…/` du même espace de travail.

En N2, la consigne ne suffit pas : un crochet `PreToolUse` du plugin bloque les gestes qui dépassent le niveau (fusion, approbation, push forcé ou sur `main`, publication, écriture par l’API). C’est un garde-fou contre l’erreur, pas un bac à sable. Il s’applique à toute session où le plugin est activé, et le dire dans le README.

Plafonds actuels : `parc-maintenance` en N2, avec la garde `plugins/parc-maintenance/hooks/garde.py`. Relever un plafond demande une décision du propriétaire, consignée dans le CHANGELOG du plugin.

## Scripts

Un script de skill vit dans `scripts/` et doit être cité par le `SKILL.md`, avec le moment où le lancer : le validateur fait une erreur sinon. Il s’accompagne de `test_<nom>.py`, lancé par la CI ; le validateur avertit s’il manque. Un script reste sans dépendance externe, se lance avec `python`, et dit par son code de sortie ce que le planificateur ou la CI doit en faire.

## Avant de committer

```bash
python scripts/validate_structure.py --strict
```

Pour une nouvelle skill, écrire ses deux cas de déclenchement dans `plugins/career-skills/evals/`, `<nom>-oui` et `<nom>-non`, sur le modèle des autres : le validateur signale leur absence.

Puis référencer la nouvelle skill dans `README.md`, `docs/usage-guide.md`, `CHANGELOG.md`, la table d’orientation de `career-skills-router` et si pertinent `examples/sample-prompts.md`. Le validateur signale les oublis dans le README et le guide d’usage.
