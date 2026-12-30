# Changelog

Toutes les évolutions notables de ce dépôt. Le format suit une logique proche de Keep a Changelog. Chaque skill porte sa propre version dans le frontmatter de son `SKILL.md`, sous `metadata.version`.

## [Non publié]

Ce fichier suit la version de `career-skills`. Les plugins `business-team` et `parc-maintenance` ont leur propre historique, [plugins/business-team/CHANGELOG.md](plugins/business-team/CHANGELOG.md) et [plugins/parc-maintenance/CHANGELOG.md](plugins/parc-maintenance/CHANGELOG.md).

### Ajouté

- Deuxième plugin de la place de marché, `business-team` : en 0.1.0, quatre sous-agents (`enqueteur`, `redacteur`, `comptable`, `avocat-du-diable`) et la skill `lancement-produit` ; en 0.2.0, l’agent `stratege` et la skill `etude-opportunite`, pour décider de démarrer ou non une activité. `/plugin install business-team@mister-guiiug`.
- CI : `claude plugin validate --strict` sur `plugins/business-team`.
- Troisième plugin, `parc-maintenance` 0.1.0 : agents `parc-lead`, `ci-doctor` et `parc-reviewer`, skills `parc-triage`, `ci-failure-diagnostic`, `security-alert-triage` et `pr-review`, pour entretenir le parc de dépôts GitHub mister-guiiug en lecture seule. `/plugin install parc-maintenance@mister-guiiug`. CI : `claude plugin validate --strict` sur `plugins/parc-maintenance`.
- Validateur : niveaux d’autonomie. Une skill peut déclarer `metadata.autonomie` (`N1`, `N2` ou `N3`) ; un plugin qui a un plafond (`AUTONOMIE_MAX`, aujourd’hui `parc-maintenance` en N2) l’exige sur chaque skill et sur chaque agent (ligne « Autonomie : Nx »), et refuse qu’ils le dépassent. Un agent N1 qui garde `Write`, `Edit` ou `NotebookEdit` est une erreur. Un script de skill doit être cité par son `SKILL.md` ; un script sans `test_<nom>.py` fait un avertissement.
- `parc-maintenance` 0.2.0 : agents `upgrade-runner` et `socle-steward`, skills `dependency-upgrade`, `consumer-migration`, `promotion-scout`, `repo-conformity-audit`, `doc-drift-check`, `multi-repo-campaign`, `parc-routine`, `parc-report` et `parc-doctor`, un journal des diagnostics confirmés, un arrêt d’urgence des campagnes, et une garde qui bloque fusion, push forcé et publication. Plafond relevé à N2 : des PR, jamais de fusion.
- `parc-maintenance` 0.3.0 : skill `parc-self-healing-mode`, qui répare les PR de dépendances en attente sur tout le parc et prépare les vagues de fusion que le propriétaire lance lui-même.
- `parc-maintenance` 0.4.0 : skill `product-audit`, qui propose des chantiers classés pour amener les produits du parc à un niveau professionnel.
- CI : les tests des scripts de skills et de crochets tournent dans le job `validate`.

### Modifié

- Le validateur parcourt tous les plugins de `plugins/` au lieu du seul `career-skills`. Il contrôle aussi les agents (frontmatter, nom identique au fichier, condition de déclenchement, clés ignorées pour un agent de plugin, em dash) et signale un plugin absent de `marketplace.json`. Un plugin qui a son propre `CHANGELOG.md` y suit sa version, les autres suivent celui de la racine. Le routeur vérifié est la skill `<plugin>-router`, s’il existe.
- `AGENTS.md` présente les trois plugins, le plafond d’autonomie de `parc-maintenance`, et note l’exception de ton des agents `redacteur`, `avocat-du-diable` et `stratege`.

## [0.5.0] - 2026-10-28

### Ajouté

- Le dépôt est une place de marché de plugins Claude Code. Le plugin `career-skills` porte les 19 skills, désormais rangées dans `plugins/career-skills/skills/` : `/plugin marketplace add mister-guiiug/mister-claude-skills`, puis `/plugin install career-skills@mister-guiiug`. Sa version suit celle de ce CHANGELOG, et le validateur fait une erreur si elles divergent : un utilisateur reste sur la version du manifeste tant qu’elle ne change pas. Les scripts d’installation restent, pour une installation sans plugin.
- CI : `claude plugin validate --strict` sur la place de marché et sur le plugin.
- Tests de déclenchement, `plugins/career-skills/evals/` : pour chaque skill, une demande qui doit la déclencher et une demande voisine qui relève d’une autre skill, jouées par `claude plugin eval`. Le validateur signale une skill sans ses deux cas.
- `career-skills-router` : ses deux cas mesurent s’il aide sur une demande floue et s’il capte une demande précise qui devrait aller à une autre skill. Le garder, le resserrer ou le retirer se décidera sur ces résultats.

### Modifié

- CI : permissions du workflow en lecture seule (`contents: read`), ce qui ferme l’alerte CodeQL `actions/missing-workflow-permissions`. Le validateur y tourne en `--strict`, comme `docs/conventions.md` le demande avant chaque commit.
- `CLAUDE.md` importe `AGENTS.md` au lieu d’en recopier le texte : les règles n’existent plus qu’à un seul endroit.
- Le validateur vérifie aussi la table d’orientation de `career-skills-router`, que les conventions imposent de tenir à jour au même titre que le README et le guide d’usage.

- Frontmatter des 19 skills : `version` et `updated` passent sous `metadata`. claude.ai et l’API Skills n’acceptent au premier niveau que `name`, `description`, `license`, `compatibility`, `metadata` et `allowed-tools`, et refusent la skill pour toute autre clé ; Claude Code les ignorait sans rien dire. Le validateur en fait une erreur, `new_skill.py` et `docs/conventions.md` suivent.

- Les 19 skills ont une section `Ressources` qui cite chaque fichier de `references/` et de `templates/`, avec le moment où le lire. Seule `linkedin-profile-photo-prompt` en citait un : Claude ne lit un fichier annexe que si `SKILL.md` le lui indique, si bien que 57 fichiers ne servaient pas. Le validateur fait une erreur de tout fichier annexe non cité.
- Chaque skill passe à la version mineure suivante (section `Ressources`), datée du 2026-10-28.
- `Données d’entrée attendues` réécrite dans 12 skills qui la partageaient au caractère près : 10 skills sur un même bloc, `ai-governance` et `technology-watch` sur un autre. Le coach de conférencier demandait ainsi « 3 à 5 offres d’emploi cibles », sans jamais demander le sujet, le public ni la durée de l’intervention. Chaque liste part désormais de la mission, de la méthode et des livrables de sa skill. Le validateur avertit quand deux skills ont le même bloc d’entrées.
- `new_skill.py` date la skill du jour par défaut, au lieu d’un `[à compléter]` que le validateur refusait.

### Maintenance depuis 0.4.2

Sans changement des skills : préréglage Renovate de la famille (#4), actions GitHub en v7 (#6), Python 3.14 (#7), `AGENTS.md` (#8), bouton Sponsor (#9), README à jour (#10).

## [0.4.2] - 2026-08-03

### Modifié

- `linkedin-pdf-profile-audit` passe en version 1.1.1, après un second test sur le même export.
  - Règle de repli quand le persona n’est pas déclaré. `Accompagnement` par défaut, annoncé explicitement, avec l’indication de ce que le livrable deviendrait en évaluation de candidature. `Auto-audit` n’est jamais retenu par défaut, rien ne permet de supposer que le profil est celui de l’utilisateur.
  - Section `Contrôles de cohérence entre blocs`, six contrôles croisés. Une langue citée en compétence doit figurer dans le bloc `Langues` avec un niveau, un outil déclaré doit apparaître dans une expérience, une certification citée dans une expérience doit figurer dans le bloc dédié, une formation chevauchant un emploi doit être expliquée.
  - Ligne correspondante dans la grille d’audit et dans les deux checklists.

  Ces contrôles répondent à un défaut trouvé en test et invisible bloc par bloc, une langue déclarée en compétence alors que la section `Langues` est vide, donc non indexée par les filtres recruteur.

## [0.4.1] - 2026-08-03

### Modifié

- `linkedin-pdf-profile-audit` passe en version 1.1.0, après un premier test sur un export réel.
  - Section `Personas et adaptation du livrable`. La skill n’est plus centrée sur le profil de l’utilisateur. Quatre cas, auto-audit, accompagnement, évaluation de candidature et comparaison, chacun avec son livrable. Aucune reformulation n’est produite en évaluation de candidature.
  - Section `Structure de l’export, format fixe`, avec les deux zones, les libellés français et anglais de chaque bloc et l’ordre des champs d’une expérience.
  - Deux règles de lecture tirées du format fixe. Un bloc n’apparaît que s’il a du contenu, donc son absence sur une extraction complète est un constat de section vide, pas un angle mort. L’ordre stable des blocs permet de confirmer une absence.
  - Section `Contrôle de complétude de l’extraction`, cinq vérifications à faire avant tout constat d’absence.
  - Points techniques d’extraction ajoutés dans `pdf-export-map.md`, séparation des deux colonnes par coordonnées, polices sous-ensembles à identifiants de glyphes, flux compressés multiples.
  - Correction, l’URL du profil figure dans le bloc `Coordonnées` et n’est donc pas un angle mort, contrairement à ce qu’indiquait la version 1.0.0.

## [0.4.0] - 2026-08-03

### Ajouté

- Skill `linkedin-pdf-profile-audit`, audit complet d’un profil LinkedIn à partir de son export PDF.
  - Section `Ce que l’export PDF ne montre pas`, déclarée avant toute conclusion. L’export omet la photo, la bannière, la section Sélection, les recommandations, l’activité, les compétences au delà des premières et l’URL personnalisée.
  - Grille d’audit couvrant 10 sections, du titre aux coordonnées, avec les défauts fréquents associés.
  - Grille de priorisation P1 à P4 sur deux axes, effet sur la décision et effort de correction, avec un plafond de cinq P1.
  - Reconstitution de chronologie, trous et chevauchements signalés comme constats et jamais interprétés.
  - Reformulations en avant et après pour toutes les priorités P1 et P2.
  - `references/pdf-export-map.md`, contenu et omissions de l’export, limites d’extraction et signaux à repérer en priorité.

### Modifié

- Délimitation explicite entre `linkedin-pdf-profile-audit` et `linkedin-profile-optimizer`, ajoutée dans les deux skills, dans `career-skills-router`, dans le README et dans le guide d’usage. L’audit diagnostique et priorise, l’optimizer réécrit une section une fois la priorité connue.

## [0.3.1] - 2026-08-03

### Modifié

- `linkedin-profile-photo-prompt` passe en version 1.2.1.
  - Nouveau principe non négociable en tête de liste, vérifier que le sujet de la photo est bien l’utilisateur. Sinon, demander l’identité de la personne et son accord, et se limiter à une analyse sans produire de prompt portant sur son visage.
  - Nouveau motif en tête du tri d’admissibilité, avec une décision `Suspendre` distincte de `Écarter`.
  - Indices de détection d’une photo exportée depuis un profil tiers, format 400 x 400 exact, nom de fichier horodaté, poids très faible, rendu studio isolé.
  - Ligne correspondante ajoutée aux deux checklists qualité.

  L’angle mort était le suivant. La règle sur les tiers ne couvrait que les personnes en arrière-plan d’une photo de l’utilisateur, pas le cas où le visage traité n’est pas le sien.

## [0.3.0] - 2026-08-03

### Modifié

- `linkedin-profile-photo-prompt` passe en version 1.2.0, après six tests sur photos réelles.
  - Étape `Tri d’admissibilité` en tête de méthode, tiers identifiables, tenue, contexte, nudité, avec motif d’écartement toujours explicite.
  - Étape `Diagnostic de la photo source`, séparant les défauts corrigeables des défauts non corrigeables.
  - Mode `Sélection parmi plusieurs photos`, avec grille comparative, règles de classement et annonce de la photo retenue.
  - `Échelle de fabrication` en cinq niveaux, du remplacement de fond à la génération de pose, avec le risque de rendu associé à chacun.
  - Section `Frontière entre correction et modification`, distinguant correction d’objectif, changement de tenue et modification d’apparence.
  - Mode de production `Reprise au téléphone`, protocole en 7 points, placé avant la retouche dans l’ordre de préférence.
  - `Contrôle de résolution` calculé sur le côté du recadrage carré, avec seuils et détection de recompression.
  - Principe non négociable sur les personnes tierces et le droit à l’image.
  - Bloc négatif consolidé et enrichi, angle de prise de vue, narines, plafond, peau mouillée, impression sur vêtement, défauts de col et de mains.
  - Templates de prompt par niveau de fabrication, avec le nombre de générations à prévoir pour chacun.
  - Exemple de sortie réécrit sur un cas à trois photos candidates.

### Ajouté

- `.gitignore`, exclusion des fichiers image à la racine, pour éviter de committer des photos personnelles utilisées lors des tests.

## [0.2.0] - 2026-08-03

### Ajouté

- Skill `career-skills-router`, oriente une demande vers la bonne skill et propose l’enchaînement de travail.
- Skill `interview-preparation`, préparation d’entretien, récits STAR à l’oral, objections, questions à poser.
- Skill `salary-negotiation`, négociation de package, argumentaire factuel, scénarios de réponse.
- Skill `networking-outreach`, messages de mise en relation, approche, relance, remerciement.
- Skill `call-for-papers-responder`, candidature à un appel à conférenciers de bout en bout.
- Un fichier `references/example-output.md` pour chacune des 18 skills, exemple fictif signalé comme tel.
- Champs `version` et `updated` dans le frontmatter de toutes les skills.
- Ce fichier CHANGELOG.

### Modifié

- Les 12 checklists qualité génériques sont spécialisées par domaine, plus aucune duplication entre skills.
- `scripts/validate_structure.py` contrôle désormais le format de `version` et `updated`, et la présence de `references/example-output.md`.
- `scripts/new_skill.py` génère le frontmatter versionné et un squelette d’exemple de sortie.
- README réorganisé par famille d’usage, guide d’usage complété avec les nouvelles skills.

## [0.1.0] - 2026-08-03

### Ajouté

- 12 skills initiales, LinkedIn, CV, personal branding, veille technologique et gouvernance IA.
- Skill `linkedin-profile-photo-prompt`, génération de prompts de photo de profil et de bannière LinkedIn.
- `scripts/validate_structure.py`, découverte automatique des skills et contrôle du frontmatter, du nommage, des sections et de la règle sans em dash.
- `scripts/new_skill.py`, scaffolder de skill.
- `scripts/install.sh` et `scripts/install.ps1`.
- Workflow GitHub Actions de validation.
- `docs/conventions.md` et `.gitattributes`.

### Corrigé

- Description de `ai-governance` contenant un deux-points suivi d’un espace, ce qui rendait le frontmatter YAML invalide et faisait ignorer la description.

### Modifié

- Descriptions des 12 skills initiales enrichies avec leurs conditions de déclenchement.
