# Claude Skills - LinkedIn, CV et Personal Branding

Ce dépôt fournit une structure complète de skills Claude pour améliorer un CV, un profil LinkedIn, la préparation de contenus professionnels et la mise en avant d’un profil senior IT / architecture.

## Structure

```text
.claude-plugin/marketplace.json        place de marché Claude Code
plugins/
  career-skills/
    .claude-plugin/plugin.json         le plugin, sa version
    skills/
      <nom-de-la-skill>/
        SKILL.md
        references/quality-checklist.md
        references/example-output.md
        templates/prompt-template.md
    evals/                             tests de déclenchement
  business-team/
    .claude-plugin/plugin.json
    CHANGELOG.md                       historique propre au plugin
    agents/                            les 5 sous-agents
    skills/etude-opportunite/          décider de démarrer ou non
    skills/lancement-produit/          lancer une fois décidé
    evals/
  parc-maintenance/
    .claude-plugin/plugin.json
    CHANGELOG.md
    agents/                            les 5 agents, N1 ou N2
    skills/                            les 15 skills, N1 ou N2
    hooks/                             la garde qui bloque publication et push forcé
    evals/
docs/
examples/
scripts/
.github/workflows/
```

`career-skills` : 19 skills, chacune autonome et copiable seule. `business-team` : 5 sous-agents et 2 skills, voir [Plugin business-team](#plugin-business-team). `parc-maintenance` : 5 agents et 15 skills pour entretenir les dépôts GitHub mister-guiiug, voir [Plugin parc-maintenance](#plugin-parc-maintenance).

## Installation

### Option 1 - Plugin Claude Code, conseillé

Dans Claude Code :

```text
/plugin marketplace add mister-guiiug/mister-claude-skills
/plugin install career-skills@mister-guiiug
```

Claude choisit la skill d’après sa description. Pour en appeler une explicitement, la préfixer du nom du plugin, par exemple `/career-skills:cv-optimizer`. Une nouvelle version du plugin arrive avec chaque version de ce dépôt, voir [CHANGELOG.md](CHANGELOG.md).

### Option 2 - Dépôt projet Claude Code

Copier le dossier `plugins/career-skills/skills` dans le dossier `.claude/skills` du dépôt où Claude Code est utilisé.

### Option 3 - Installation utilisateur, sans plugin

Script d’installation, macOS et Linux :

```bash
bash scripts/install.sh
```

Script d’installation, Windows :

```bash
powershell -ExecutionPolicy Bypass -File scripts/install.ps1
```

Les deux scripts remplacent toute skill du même nom déjà présente dans le dossier cible. Ne pas les combiner avec le plugin : les skills seraient en double.

Installation manuelle :

```bash
mkdir -p ~/.claude/skills
cp -R plugins/career-skills/skills/* ~/.claude/skills/
```

Sur Windows, `~/.claude` correspond généralement à `%USERPROFILE%\.claude`.

### Hors de Claude Code

Chaque dossier de skill est aussi importable sur claude.ai ou par l’API Skills : son frontmatter n’utilise que les clés qu’ils acceptent (`name`, `description`, `metadata`), ce que le validateur contrôle.

## Utilisation

Exemple de demande :

```text
Utilise la skill linkedin-profile-optimizer.
Voici mon profil LinkedIn actuel : [...]
Objectif : me positionner comme Enterprise Architect / Lead Integration Architect.
Contraintes : ne rien inventer, marquer les informations manquantes.
```

En cas de doute sur la skill à utiliser, passer par le routeur :

```text
Utilise la skill career-skills-router.
Je veux être plus visible dans mon domaine, je ne sais pas par où commencer.
```

## Tester le déclenchement

Claude choisit une skill d’après sa seule description. `plugins/career-skills/evals/` contient, pour chaque skill, une demande qui doit la déclencher (`<skill>-oui`) et une demande voisine, qui relève d’une autre skill, et ne doit pas la déclencher (`<skill>-non`). Les deux cas de `career-skills-router` mesurent en plus s’il capte une demande précise qui devrait aller directement à une skill.

```bash
claude plugin eval ./plugins/career-skills --ablation none --threshold 0.8
```

Il faut Claude Code 2.1.269 ou plus. Chaque cas est joué trois fois, chaque fois dans une vraie session : la suite complète en ouvre 114. La lancer après une modification de description, pas à chaque commit. Le rapport s’écrit dans `plugins/career-skills/evals/results/`.

## Skills incluses

### Orientation

| Skill                  | Usage                                                            |
| ---------------------- | ---------------------------------------------------------------- |
| `career-skills-router` | Oriente vers la bonne skill et propose l’enchaînement de travail |

### Candidature et recrutement

| Skill                            | Usage                                                         |
| -------------------------------- | ------------------------------------------------------------- |
| `achievement-extractor`          | Transforme des notes de projet en réalisations mesurables     |
| `cv-optimizer`                   | Adapte un CV à un rôle cible, ATS compris                     |
| `recruiter-perspective-reviewer` | Relecture du point de vue recruteur et hiring manager         |
| `interview-preparation`          | Réponses, récits STAR à l’oral, objections, questions à poser |
| `salary-negotiation`             | Package, argumentaire, fourchette, scénarios de réponse       |

### Présence professionnelle

| Skill                           | Usage                                              |
| ------------------------------- | -------------------------------------------------- |
| `linkedin-pdf-profile-audit`    | Audit complet du profil à partir de son export PDF |
| `linkedin-profile-optimizer`    | Headline, About, expériences, compétences          |
| `linkedin-profile-photo-prompt` | Prompts de photo de profil et de bannière          |
| `executive-personal-branding`   | Positionnement et proposition de valeur            |
| `networking-outreach`           | Messages d’approche, relances, remerciements       |

### Contenu et prise de parole

| Skill                              | Usage                                     |
| ---------------------------------- | ----------------------------------------- |
| `thought-leadership-generator`     | Angles de contenu et calendrier éditorial |
| `executive-content-writer`         | Rédaction finale, posts, notes, messages  |
| `architecture-storytelling-expert` | Récit de projet d’architecture            |
| `call-for-papers-responder`        | Candidature à un appel à conférenciers    |
| `conference-speaker-coach`         | Préparation du talk, trame, biographie    |

### Expertise et trajectoire

| Skill                         | Usage                                              |
| ----------------------------- | -------------------------------------------------- |
| `it-architect-career-advisor` | Trajectoire d’architecte, options et contreparties |
| `technology-watch`            | Note de veille, radar technologique                |
| `ai-governance`               | Cadre de gouvernance IA, rôles, risques, contrôles |

## Plugin business-team

Une équipe de cinq sous-agents pour décider de démarrer une activité, puis la lancer. Chacun ne fait que son métier : ses consignes lui interdisent le reste, et ses outils le limitent. Seul l’Enquêteur accède au web, l’Avocat du diable et le Stratège ne peuvent rien modifier.

```text
/plugin install business-team@mister-guiiug
```

| Agent              | Métier                                                                  | Outils                                |
| ------------------ | ----------------------------------------------------------------------- | ------------------------------------- |
| `enqueteur`        | Recherche web, chaque fait sourcé, vérification d’un brainstorm         | WebSearch, WebFetch, lecture          |
| `comptable`        | Prix, marges, scénarios, trésorerie, sensibilité, toujours en tableau   | Lecture, écriture, Bash pour calculer |
| `avocat-du-diable` | Liste sans ménagement ce qui peut échouer, sans solution                | Lecture seule                         |
| `stratege`         | Parades, tests peu coûteux, critères d’arrêt, verdict                   | Lecture seule                         |
| `redacteur`        | Fiches produit, posts, textes de test, tutoiement, phrases courtes      | Lecture, écriture                     |

| Skill               | Usage                                                                                                      |
| ------------------- | ---------------------------------------------------------------------------------------------------------- |
| `etude-opportunite` | Démarrer, renforcer ou abandonner : vérifie les recherches déjà faites, chiffre, critique, renforce, tranche |
| `lancement-produit` | Une fois décidé : recherche, prix, fiche produit et posts, risques                                         |

Claude choisit l’agent d’après sa description. Pour en appeler un explicitement : `Demande à business-team:comptable de calculer ma marge`. Pour toute l’équipe : `/business-team:etude-opportunite` ou `/business-team:lancement-produit`.

Pour faire étudier un brainstorm déjà fait avec une autre IA, l’enregistrer dans un fichier et le citer :

```text
/business-team:etude-opportunite
Mode : démarrer. Mon brainstorm est dans @brainstorm.md.
Budget 5 000 €, 2 jours par semaine, viser 2 000 € de marge par mois sous 12 mois.
```

Sans plugin, copier `plugins/business-team/agents/*.md` dans `~/.claude/agents/` ou dans le `.claude/agents/` d’un projet, et les dossiers de `skills/` dans `.claude/skills/`. Les agents s’appellent alors sans préfixe, `enqueteur` au lieu de `business-team:enqueteur` : adapter les noms dans la skill. Les scripts d’installation ne copient que `career-skills`.

## Plugin parc-maintenance

Des agents et des skills pour entretenir le parc de dépôts GitHub `mister-guiiug` : savoir ce qui ne va pas, comprendre une panne, trier les alertes, relire une PR, monter une dépendance, migrer les apps vers une nouvelle version du socle, mener une campagne sur plusieurs dépôts, planifier des routines et mesurer le tout. L’autonomie est plafonnée à **N2** : au plus, un agent écrit sur une branche et ouvre une PR. Il ne pousse sur `main` et ne publie jamais, et il ne fusionne une PR verte que si le propriétaire le demande explicitement dans la conversation. Les décisions restent au propriétaire du parc.

```text
/plugin install parc-maintenance@mister-guiiug
```

Il lit ce que le parc publie déjà, sans le recalculer : le serveur MCP `mister-parc` s’il est connecté (`claude mcp add --transport http mister-parc https://mister-parc-mcp.fastmcp.app/mcp`, réservé aux membres de l’organisation Horizon), sinon les fichiers publics du [tableau de bord](https://mister-guiiug.github.io/parc-dashboard/), et `gh` en lecture pour revérifier.

| Agent            | Métier                                                                    | Autonomie |
| ---------------- | ------------------------------------------------------------------------- | --------- |
| `parc-lead`      | Point d’entrée : fait le point, priorise, dit qui traite quoi             | N1        |
| `ci-doctor`      | CI rouges, sites qui ne fonctionnent pas, production en retard sur `main` | N1        |
| `parc-reviewer`  | Relit une PR qu’il n’a pas écrite, avis gradué                            | N1        |
| `upgrade-runner` | Montées de dépendances et migrations vers le socle, une PR par dépôt      | N2        |
| `socle-steward`  | Changements dans `dev-pwa-config` et PR de release, sans publier          | N2        |

| Skill                   | Usage                                                                                          | Autonomie |
| ----------------------- | ---------------------------------------------------------------------------------------------- | --------- |
| `parc-triage`           | Point du jour ou de la semaine, daté, avec ce que le réparateur du tableau de bord couvre déjà | N1        |
| `ci-failure-diagnostic` | Cause d’un workflow rouge prouvée par le journal, et journal des diagnostics confirmés         | N1        |
| `security-alert-triage` | Alertes Dependabot et CodeQL triées par exposition réelle, regroupées par paquet               | N1        |
| `pr-review`             | Revue selon les règles du compte, constats gradués, avis                                       | N1        |
| `dependency-upgrade`    | Montée de version arbitrée, sur une branche, vérifiée, en PR                                   | N2        |
| `consumer-migration`    | Apps consommatrices passées à la nouvelle version du socle, une PR par app                     | N2        |
| `promotion-scout`       | Code répété dans plusieurs apps, proposé au socle                                              | N1        |
| `repo-conformity-audit` | Écarts aux conventions du parc, par un script reproductible                                    | N1        |
| `doc-drift-check`       | Affirmations datées d’une documentation, confrontées à leur source                             | N1        |
| `multi-repo-campaign`   | Un changement sur plusieurs dépôts, par vagues validées, avec arrêt d’urgence                  | N2        |
| `parc-self-healing-mode` | Vide les PR de dépendances en attente : rouges réparées, vagues de fusion que tu lances toi-même | N2        |
| `parc-routine`          | Routines planifiées sans interaction, rapport daté, ALERTE ou RAS, journal et coût             | N1        |
| `parc-report`           | Indicateurs d’une période : PR sans correction majeure, diagnostics confirmés, coût            | N1        |
| `parc-doctor`           | Santé du poste sans rien changer : gh, Claude Code, plugin, MCP, garde, routines               | N1        |
| `product-audit`         | Chantiers classés et prouvés pour amener les produits à un niveau professionnel                | N1        |

Chaque skill déclare son niveau dans `metadata.autonomie`, chaque agent dans une ligne « Autonomie : Nx », et le validateur refuse qu’ils dépassent le plafond du plugin, ou qu’un agent N1 garde un outil d’écriture.

**La garde.** Le plugin installe un crochet `PreToolUse` sur Bash, `hooks/garde.py`, actif dans **toute session où le plugin est activé**, y compris la tienne. Il bloque `gh pr review --approve`, le push forcé, sur `main` ou `master`, de suppression ou d’étiquettes, `npm publish` et `changeset publish`, `gh release create`, `apply-rulesets`, `tour.py fusionner`, l’écriture par `gh api`, les secrets, variables et réglages de dépôt, et `gh workflow run`. Depuis la 0.3.2, il laisse passer `gh pr merge` : la demande explicite du propriétaire est une consigne donnée aux agents, le crochet ne la vérifie pas. Pour faire ces gestes toi-même par Claude Code, lance la session avec `PARC_MAINTENANCE_GARDE=desactive`. C’est un garde-fou contre l’erreur, pas un bac à sable. Il demande Python dans le `PATH` ; sans Python, il laisse tout passer. `parc-doctor` vérifie les deux.

## Tooling

| Commande                                                       | Usage                                                                                  |
| -------------------------------------------------------------- | -------------------------------------------------------------------------------------- |
| `python scripts/validate_structure.py`                         | Valide frontmatter, nommage, version, sections, fichiers annexes et règle sans em dash |
| `python scripts/validate_structure.py --strict`                | Même validation, les avertissements deviennent bloquants                               |
| `python scripts/new_skill.py <nom-kebab-case>`                 | Crée le squelette complet d’une nouvelle skill                                         |
| `claude plugin validate . --strict`                            | Valide la place de marché, rejoué en CI                                                |
| `claude plugin validate plugins/career-skills --strict`        | Valide le plugin et ses skills, rejoué en CI                                           |
| `claude plugin validate plugins/business-team --strict`        | Valide le plugin, ses agents et ses skills, rejoué en CI                               |
| `claude plugin validate plugins/parc-maintenance --strict`     | Valide le plugin, ses agents et ses skills, rejoué en CI                               |
| `python plugins/<plugin>/skills/<skill>/scripts/test_<nom>.py` | Teste un script de skill ; tous sont rejoués en CI, avec ceux de `hooks/`              |
| `bash scripts/install.sh`                                      | Installe les skills dans `~/.claude/skills`                                            |
| `powershell -ExecutionPolicy Bypass -File scripts/install.ps1` | Installe les skills sous Windows                                                       |

La validation est rejouée automatiquement par GitHub Actions, voir `.github/workflows/validate.yml`.

## Principes de conception

- Chaque skill est autonome et copiable seule, aucune dépendance vers un fichier hors de son dossier.
- Chaque skill contient un `SKILL.md` avec frontmatter YAML, versionné.
- La `description` décrit ce que fait la skill et les cas de déclenchement, c’est le seul élément lu par Claude pour choisir la skill.
- Chaque skill fournit une checklist qualité spécifique à son domaine et un exemple de sortie fictif.
- Les ressources additionnelles sont rangées dans `references/` et `templates/`.
- Les instructions valorisent la précision, la confidentialité et l’absence d’invention.

Les conventions détaillées sont dans [docs/conventions.md](docs/conventions.md), l’historique dans [CHANGELOG.md](CHANGELOG.md).

## Sources utilisées pour la structure

- Anthropic, `anthropics/skills`, dépôt public de démonstration des Agent Skills : https://github.com/anthropics/skills
- Anthropic, `The Complete Guide to Building Skills for Claude`, guide indiquant qu’une skill contient un dossier avec `SKILL.md`, et éventuellement `scripts/`, `references/` et `assets/` : https://resources.anthropic.com/hubfs/The-Complete-Guide-to-Building-Skill-for-Claude.pdf?hsLang=en
- Anthropic Claude Code Docs, `.claude` directory, documentation sur l’emplacement `.claude/skills` : https://code.claude.com/docs/en/claude-directory
- Anthropic Claude Code Docs, skills, fichiers annexes et frontmatter : https://code.claude.com/docs/en/skills
- Anthropic Claude Code Docs, création d’une place de marché de plugins : https://code.claude.com/docs/en/plugins/create-marketplace

## Avertissement

Ces skills sont des modèles opérationnels. Elles doivent être testées et adaptées à ton environnement, au niveau de confidentialité attendu et aux politiques internes avant usage sur des données sensibles.
