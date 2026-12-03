---
name: repo-conformity-audit
description: "Audite la conformité des dépôts mister-guiiug aux règles du compte : licence, consignes AGENTS.md, Renovate, Node fixé, lockfile, workflows (secrets: inherit, permissions, étiquette du socle), ruleset réellement actif, catalogue, pwa-doctor. Verdicts défaut, dette, info par dépôt. Utiliser quand l’utilisateur veut un tableau de conformité, vérifier qu’un dépôt respecte les règles ou préparer un ménage du parc."
metadata:
  version: "1.0.0"
  updated: "2026-12-03"
  autonomie: "N1"
---

# Audit de conformité du parc

## Principes non négociables

- Lecture seule : constater et proposer, ne rien corriger. Les corrections passent par une PR (agent `upgrade-runner`) ou par l’utilisateur (rulesets).
- « Protégé se vérifie, il ne se suppose pas » : l’état d’un ruleset se lit dans l’API, pas dans une documentation.
- Le script lit des clones locaux : dire leur date. Un clone en retard sur `origin/main` produit des constats faux.
- Distinguer ce qui viole une règle écrite (défaut), ce qui s’en écarte sans casser (dette), et ce qui est seulement noté (info), comme `pwa-doctor`.
- Ne pas recopier un secret trouvé dans un fichier : le signaler, sans la valeur.
- Ne pas utiliser d’em dash.

## Données d’entrée attendues

Demander ou utiliser si disponible :

- La portée : tout le parc, une famille, ou une liste de dépôts.
- L’emplacement des clones (par défaut l’espace de travail `GithubMisterGuiiuG`) et s’ils sont à jour.
- Si les contrôles en ligne sont voulus : rulesets, catalogue, Pages (accès `gh` nécessaire).

## Mission

Rendre un tableau de conformité par dépôt, fondé sur des fichiers et des réponses d’API lus, avec pour chaque écart sa règle, sa gravité et la correction proposée.

## Déclencheurs

Utiliser cette skill lorsque l’utilisateur veut :

- un tableau de conformité du parc ;
- vérifier qu’un dépôt neuf ou ancien respecte les règles du compte ;
- préparer une campagne de ménage (licences, consignes, permissions des workflows).

Pour l’état courant des CI et des alertes, utiliser `parc-triage`. Pour les affirmations périmées dans la documentation, `doc-drift-check`.

## Méthode

1. **Contrôles locaux.** `python <dossier de la skill>/scripts/conformite.py --espace <dossier des clones> [dépôts]` ; `--json` pour réutiliser la sortie. Code 1 : au moins un défaut.
2. **Rulesets.** Pour chaque dépôt public : `gh api repos/mister-guiiug/<depot>/rulesets --jq '.[] | [.name, .enforcement] | @tsv'`. Absent ou `disabled` : défaut. Un dépôt privé sur un compte gratuit répond 403 : le noter, ce n’est pas un défaut.
3. **Catalogue.** Une PWA de la famille doit figurer dans `FAMILY_APPS` de `dev-pwa-config/apps-catalog.js` : `node -e "const m=await import('./apps-catalog.js');console.log(m.FAMILY_APPS.map(a=>a.id).join(' '))"` dans le clone du socle.
4. **Relevé du tableau de bord** pour ce qui ne se lit qu’en ligne : rubriques `envManifest`, `rulesets`, `scanningOff`, `sites` de `a-faire.json`, ou l’outil `parc_depots` du serveur MCP `mister-parc`.
5. **`pwa-doctor`**, si l’utilisateur le demande et que les dépendances sont installées : `npx pwa-doctor --strict` dans le clone ; reprendre ses verdicts tels quels.
6. **Consolider** avec `references/rules.md` : une ligne par dépôt, puis le détail des défauts et des dettes, chacun avec sa correction.

## Livrables spécifiques

- Tableau de conformité par dépôt : défauts, dettes, infos.
- Détail des écarts avec règle, preuve (fichier ou réponse d’API) et correction proposée.
- Liste des corrections regroupables en une campagne (même correction sur plusieurs dépôts).

## Format de sortie recommandé

1. **En-tête** : date, clones lus et leur fraîcheur, contrôles en ligne faits ou non.
2. **Tableau** : dépôt, défauts, dettes, infos, ruleset.
3. **Défauts**, puis **dettes**, regroupés par règle.
4. **Campagnes possibles** : correction, dépôts, skill ou geste.

## Checklist qualité avant réponse

- La fraîcheur des clones est-elle dite ?
- Chaque ruleset a-t-il été lu dans l’API ?
- Chaque écart cite-t-il sa règle et sa preuve ?
- Les 403 des dépôts privés sont-ils distingués des défauts ?
- Aucun secret n’est-il recopié ?

## Ressources

Ces fichiers complètent cette page. Les lire au moment indiqué :

- `scripts/conformite.py` : contrôles locaux sans réseau. Le lancer à l’étape 1 ; `scripts/test_conformite.py` en est le test.
- [references/rules.md](references/rules.md) : les règles contrôlées, leur source et leur gravité. Le lire à l’étape 6.
- [references/example-output.md](references/example-output.md) : exemple fictif de tableau. Le lire avant de rédiger.
- [references/quality-checklist.md](references/quality-checklist.md) : contrôles détaillés. Les passer avant de livrer.
- [templates/prompt-template.md](templates/prompt-template.md) : modèle de demande. Le proposer quand la portée manque.
