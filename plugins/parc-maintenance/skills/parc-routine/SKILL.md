---
name: parc-routine
description: "Met en place et lance les routines planifiées du parc mister-guiiug : point du jour, CI rouges, alertes de sécurité, PR en attente, chacune passée à Claude Code sans interaction, en lecture seule, avec un rapport daté qui commence par ALERTE ou RAS et une ligne de journal. Utiliser quand l’utilisateur veut automatiser, planifier ou lancer une routine de maintenance, ou brancher une revue automatique des PR."
metadata:
  version: "1.0.0"
  updated: "2026-12-03"
  autonomie: "N1"
---

# Routines planifiées du parc

## Principes non négociables

- Lecture seule. L’agent lancé par une routine ne peut ni écrire de fichier, ni lancer de commande qui écrit : mode `dontAsk`, outils limités à la lecture, au serveur MCP `mister-parc`, aux fichiers publics du tableau de bord et à `gh run`/`gh pr` en lecture. C’est le script, pas l’agent, qui écrit le rapport et le journal.
- Une routine ne publie rien : ni issue, ni commentaire. Le tableau de bord ouvre déjà une issue par application en panne, et `parc-healer` réagit sur GitHub ; une routine produit un rapport pour l’utilisateur. Seul le modèle de revue des PR publie un commentaire, parce que l’installer est la demande de l’utilisateur.
- Chaque passage a un plafond de dépense (`--budget`) et un délai. Le coût lu est écrit au journal.
- Une routine sans ligne `ALERTE :` ou `RAS :` en tête est « à vérifier » (code 4), jamais lue comme RAS.
- Les rapports vont hors des dépôts, par exemple `GithubMisterGuiiuG/_routines/`.
- Ne pas utiliser d’em dash.

## Données d’entrée attendues

Demander ou utiliser si disponible :

- La routine voulue (voir `references/routines.json`) et sa fréquence.
- Où elle tournera : poste de l’utilisateur (planificateur Windows, cron) ou GitHub Actions.
- Le plafond de dépense par passage, et le modèle si l’utilisateur en veut un moins coûteux.
- Le dossier des rapports.

## Mission

Faire tourner, sans intervention, les contrôles de maintenance que l’utilisateur refaisait à la main, et lui laisser chaque matin un rapport court qui dit s’il doit agir.

## Déclencheurs

Utiliser cette skill lorsque l’utilisateur veut :

- planifier le point du jour, le diagnostic des CI rouges, le tri des alertes ou la revue des PR en attente ;
- lancer une routine à la main pour la tester ;
- brancher une revue automatique des PR dans un dépôt ;
- ajouter une nouvelle routine.

Pour lire les résultats des routines dans la durée, utiliser `parc-report`.

## Méthode

1. **Choisir** la routine : `python <dossier de la skill>/scripts/run_routine.py --lister`.
2. **Vérifier la commande** sans rien lancer : `--routine <nom> --sortie <dossier> --afficher-commande`.
3. **Lancer un essai** avec un budget bas : `--routine <nom> --sortie <dossier> --budget 0.5`. Lire le rapport et le journal `journal-routines.jsonl`. Codes : 0 RAS, 1 ALERTE, 2 configuration, 3 échec de Claude Code, 4 réponse sans ligne de tête.
4. **Planifier** avec `references/scheduling.md` : planificateur Windows, cron, ou le modèle `templates/github-actions-routine.yml`.
5. **Revue automatique des PR**, si l’utilisateur la veut dans un dépôt : copier `templates/github-actions-pr-review.yml` dans `.github/workflows/` du dépôt par une PR, avec le secret `ANTHROPIC_API_KEY`. Ne pas l’ajouter au socle tant qu’au moins deux applications ne l’utilisent pas : le socle promeut, il n’invente pas.
6. **Ajouter une routine** : une entrée dans `references/routines.json` (`nom`, `skill`, `description`, `demande`, `alerte`, `ras`, `max_tours`), puis relancer les tests du script.

## Livrables spécifiques

- La commande de la routine, vérifiée.
- Le rapport d’essai et sa ligne de journal.
- La planification choisie, prête à copier (tâche Windows, ligne cron ou workflow).
- Le workflow de revue des PR, si demandé.

## Format de sortie recommandé

1. **Routine** : nom, skill, fréquence, plafond.
2. **Essai** : code de sortie, ligne de tête, coût, durée, chemin du rapport.
3. **Planification** : bloc directement copiable.
4. **Ce qui n’a pas été vérifié** : par exemple le workflow GitHub Actions avant son premier passage.

## Checklist qualité avant réponse

- La commande affichée garde-t-elle `dontAsk` et la liste d’outils en lecture seule ?
- Un plafond de dépense est-il fixé ?
- L’essai a-t-il été lu, code de sortie compris ?
- Les rapports sont-ils hors des dépôts ?
- Le workflow de revue exclut-il les PR de forks et interdit-il l’approbation et la fusion ?

## Ressources

Ces fichiers complètent cette page. Les lire au moment indiqué :

- `scripts/run_routine.py` : l’exécuteur des routines. Le lancer aux étapes 1 à 3 ; `scripts/test_run_routine.py` en est le test.
- [references/routines.json](references/routines.json) : la définition des routines. Le lire à l’étape 1, le modifier à l’étape 6.
- [references/scheduling.md](references/scheduling.md) : planifier sur Windows, avec cron ou dans GitHub Actions. Le lire à l’étape 4.
- [templates/github-actions-routine.yml](templates/github-actions-routine.yml) : workflow planifié d’une routine. L’utiliser à l’étape 4.
- [templates/github-actions-pr-review.yml](templates/github-actions-pr-review.yml) : revue automatique des PR. L’utiliser à l’étape 5.
- [references/example-output.md](references/example-output.md) : exemple fictif d’essai et de planification. Le lire avant de présenter l’essai.
- [references/quality-checklist.md](references/quality-checklist.md) : contrôles détaillés. Les passer avant de livrer.
- [templates/prompt-template.md](templates/prompt-template.md) : modèle de demande. Le proposer quand la routine ou l’hôte manquent.
