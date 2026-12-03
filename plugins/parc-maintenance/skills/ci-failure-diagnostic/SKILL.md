---
name: ci-failure-diagnostic
description: "Diagnostique un workflow GitHub Actions rouge d’un dépôt mister-guiiug à partir de son journal : échecs regroupés, cause probable avec la ligne qui la prouve, origine dans l’application ou dans un workflow réutilisable du socle, action corrective à valider. Utiliser quand l’utilisateur demande pourquoi une CI, un build, un déploiement ou un workflow échoue, ou partage le lien d’un run en échec."
metadata:
  version: "1.1.0"
  updated: "2026-12-03"
  autonomie: "N1"
---

# Diagnostic d’une CI rouge

## Principes non négociables

- Lecture seule sur les dépôts. Ne pas relancer le run, ne pas pousser de correctif, ne pas modifier de workflow : proposer, l’utilisateur décide. Les commandes `gh` employées sont des lectures (`run list`, `run view`, `api` en GET). Seul fichier écrit : le journal des diagnostics, hors de tout dépôt, par `scripts/journal_diagnostics.py`.
- Pas de journal, pas de diagnostic. Une cause n’est **établie** que si une ligne du journal la montre, citée telle quelle. Sinon elle est **probable** ou **à vérifier**, et le diagnostic le dit.
- Masquer tout secret, jeton ou valeur de variable qui apparaîtrait dans une ligne citée : `[secret retiré]`.
- Lire `reparations.json` du tableau de bord avant de proposer une relance : le réparateur a peut-être déjà relancé, ou classé le workflow hors de sa portée.
- Un workflow qui appelle `mister-guiiug/dev-pwa-config/.github/workflows/<nom>@v6` échoue souvent dans le socle, pas dans l’application. Dans ce cas, la correction se fait en amont, puis se publie : ne jamais proposer de dupliquer la logique dans l’application.
- Ne pas mesurer en local ce que la CI mesure (bundle, résolution des dépendances) : les bindings natifs diffèrent selon la plateforme. Lire la sortie de la CI.
- Ne pas utiliser d’em dash.

## Données d’entrée attendues

Demander ou utiliser si disponible :

- Le dépôt, et le lien du run ou son identifiant. À défaut, « le dernier échec sur `main` ».
- Ce qui a changé récemment, si l’utilisateur le sait : PR fusionnée, montée de version, secret renouvelé.
- Si plusieurs dépôts sont rouges en même temps, leur liste : un motif commun change le diagnostic.
- Le journal des diagnostics, par défaut `E:/Src/GithubMisterGuiiuG/_diagnostics/diagnostics.jsonl`. S’il n’existe pas, il sera créé au premier diagnostic noté.
- Pour clore un diagnostic passé : son identifiant et ce que la correction a montré.

## Mission

Rendre une cause, prouvée par le journal ou honnêtement marquée comme hypothèse, et une action corrective précise que l’utilisateur peut valider, en disant où elle doit être faite (application, socle, réglages GitHub) et ce qu’elle ne règle pas.

## Déclencheurs

Utiliser cette skill lorsque l’utilisateur veut :

- comprendre pourquoi un workflow, un build ou un déploiement échoue ;
- savoir si plusieurs CI rouges ont la même cause ;
- décider entre relancer, corriger dans l’application ou corriger dans le socle ;
- dire si un diagnostic passé s’est vérifié, une fois la correction faite.

Pour savoir quoi traiter sur l’ensemble du parc, utiliser `parc-triage`. Pour une alerte de sécurité, `security-alert-triage`.

## Méthode

1. **Trouver le run.** `gh run list -R mister-guiiug/<depot> --status failure -L 5`, ou l’outil `parc_echecs` du serveur MCP `mister-parc`. Noter workflow, branche, commit, date, numéro d’essai.
2. **Lire le journal en échec.** `gh run view <id> -R mister-guiiug/<depot> --log-failed`. Garder les lignes autour de la première erreur, pas seulement la dernière : la dernière est souvent une conséquence.
3. **Lire le réparateur.** `reparations.json` : run déjà relancé (`suivi`), workflow `horsPortee` et sa raison, `mode` `a-blanc`.
4. **Situer le code qui échoue.** Lire le fichier du workflow appelant. S’il délègue à un workflow réutilisable du socle, identifier l’étape fautive dans le réutilisable, à l’étiquette appelée.
5. **Chercher un motif commun.** Même étape et même message sur d’autres dépôts : `motifsPartages` dans `donnees.json`, ou `parc_echecs`. Plusieurs dépôts, une cause : un seul diagnostic.
6. **Rapprocher des cas déjà vus.** D’abord le journal : `python <dossier de la skill>/scripts/journal_diagnostics.py chercher --journal <journal> "<ligne d’erreur>"`. Un cas voisin **confirmé** oriente fortement la lecture, un cas **infirmé** dit quelle piste a déjà trompé. Puis `references/known-failures.md`. Aucun rapprochement ne remplace la ligne de preuve.
7. **Classer la cause** : transitoire (réseau, runner, quota d’API), code de l’application, dépendance, configuration (variable ou secret absent), socle, plateforme GitHub.
8. **Proposer l’action**, avec l’endroit, la commande exacte et ce qui restera à vérifier. Pour une relance, donner la commande à lancer (`gh run rerun <id> --failed`) sans la lancer, et seulement si le réparateur ne l’a pas déjà fait.
9. **Noter le diagnostic** : `journal_diagnostics.py noter --journal <journal> --depot <depot> --run <lien> --signature "<ligne de preuve, secrets masqués>" --cause "..." --classe <classe> --niveau etablie|probable|a-verifier --action "..."`. Donner l’identifiant rendu à l’utilisateur.
10. **Clore plus tard** : quand l’utilisateur dit ce qu’a montré la correction, `confirmer --journal <journal> <id> --verdict confirme`, ou `--verdict infirme --cause-reelle "..."`. Ne jamais confirmer sans son retour. `lister --non-tranches` montre ce qui reste à clore.

## Livrables spécifiques

- Fiche du run : dépôt, workflow, branche, commit, date, essai.
- Identifiant du diagnostic noté au journal, et cas voisins trouvés.
- Cause classée **établie**, **probable** ou **à vérifier**, avec la ligne de preuve.
- Origine : application, socle (réutilisable et étiquette), configuration, plateforme.
- Action à valider et ce qu’elle ne règle pas.
- Dépôts touchés par le même motif.

## Format de sortie recommandé

1. **Verdict en deux phrases** : la cause et l’action.
2. **Le run** : tableau des faits.
3. **La preuve** : extrait du journal, lignes numérotées, secrets masqués.
4. **Analyse** : origine, classe, éléments pour et contre, motif commun.
5. **Action proposée** : où, quoi, commande, qui (l’utilisateur, ou l’agent `upgrade-runner` sur sa demande).
6. **Ce qui reste à vérifier**.

## Checklist qualité avant réponse

- La cause s’appuie-t-elle sur une ligne citée, ou est-elle marquée probable ou à vérifier ?
- Le réparateur a-t-il été consulté avant toute proposition de relance ?
- L’origine socle ou application est-elle tranchée, avec l’étiquette du réutilisable ?
- Les autres dépôts au même motif sont-ils cités ?
- Aucun secret n’apparaît-il dans les extraits, ni dans la signature notée au journal ?
- Le journal a-t-il été consulté avant, et le diagnostic noté après ?

## Ressources

Ces fichiers complètent cette page. Les lire au moment indiqué :

- `scripts/journal_diagnostics.py` : journal des diagnostics et de leurs verdicts. Le lancer aux étapes 6, 9 et 10 ; `scripts/test_journal_diagnostics.py` en est le test.
- [references/known-failures.md](references/known-failures.md) : pannes déjà vues sur le parc et leurs signes. Le lire à l’étape 6, après le journal.
- [references/example-output.md](references/example-output.md) : exemple fictif de diagnostic. Le lire avant de rédiger, pour le format et le niveau de preuve attendus.
- [references/quality-checklist.md](references/quality-checklist.md) : contrôles détaillés. Les passer avant de livrer, en plus de la section `Checklist qualité avant réponse`.
- [templates/prompt-template.md](templates/prompt-template.md) : modèle de demande. Le proposer à l’utilisateur quand le dépôt ou le run manquent.
