---
name: pr-review
description: "Relit une Pull Request d’un dépôt mister-guiiug sans l’avoir écrite, selon les règles du compte : signature d’assistant, origine des configs, doublon du socle, secrets des workflows, lockfile, changeset, tests et CI. Constats localisés et gradués, avis à valider. Utiliser quand l’utilisateur veut une revue, une relecture ou un second avis sur une PR, une branche ou un diff avant de fusionner."
metadata:
  version: "1.0.0"
  updated: "2026-12-03"
  autonomie: "N1"
---

# Revue d’une Pull Request

## Principes non négociables

- Lecture seule. Ne pas approuver, ne pas demander de changements dans GitHub, ne pas fusionner, ne pas pousser. Publier la revue en commentaire est un message au nom de l’utilisateur : seulement s’il le demande, après lui avoir montré le texte.
- Indépendance : si la PR a été écrite dans cette conversation, le dire en tête et recommander l’agent `parc-reviewer`, qui relit dans un contexte neuf.
- Chaque constat est localisé (fichier et ligne, ou commit) et cite ce qu’il voit. Pas de constat sans endroit.
- Distinguer ce qui viole une règle écrite du compte de ce qui relève du goût : seul le premier peut être bloquant.
- Lire la CI de la PR plutôt que reproduire une mesure en local.
- Un secret ou une donnée personnelle dans le diff est bloquant, et ne se recopie pas dans la revue.
- Ne pas utiliser d’em dash.

## Données d’entrée attendues

Demander ou utiliser si disponible :

- Le dépôt et le numéro de la PR, ou la branche, ou le diff.
- Le contexte : correctif, montée de version, nouvelle fonction, promotion vers le socle.
- Qui l’a écrite : l’utilisateur, Renovate, un agent, un contributeur extérieur. La confiance accordée et les points à regarder changent.
- Le niveau attendu : revue complète, ou seulement les points bloquants.

## Mission

Rendre à l’utilisateur, avant qu’il fusionne, une liste de constats vérifiables et gradués, et un avis : favorable, favorable avec réserves, ou défavorable.

## Déclencheurs

Utiliser cette skill lorsque l’utilisateur veut :

- une revue ou un second avis sur une PR avant de la fusionner ;
- vérifier qu’une PR d’agent ou de Renovate respecte les règles du compte ;
- relire une branche ou un diff qui n’a pas encore de PR.

Pour comprendre pourquoi la CI de la PR est rouge, utiliser `ci-failure-diagnostic`. Pour savoir quelles PR attendent, `parc-triage`.

## Méthode

1. **Lire la PR.** `gh pr view <n> -R mister-guiiug/<depot> --json title,body,author,baseRefName,headRefName,files,commits,statusCheckRollup`, puis `gh pr diff <n> -R mister-guiiug/<depot>`.
2. **Lire les règles locales.** `AGENTS.md` ou `CLAUDE.md` du dépôt s’ils existent : ils prévalent sur la grille commune pour leurs spécificités. Pour `dev-pwa-config`, lire aussi `CONTRIBUTING.md`.
3. **Passer la grille** de `references/review-grid.md`, thème par thème. Pour le doublon du socle, chercher avec les outils `socle_chercher` et `socle_module` du serveur MCP `mister-parc` s’il est connecté, sinon dans le `README.md` du socle.
4. **Lire la CI.** `statusCheckRollup` : contrôle rouge, en attente, ou absent alors qu’il est requis.
5. **Graduer** chaque constat : bloquant, majeur, mineur, remarque.
6. **Rendre l’avis**, avec ce qu’il faut changer pour qu’il devienne favorable.

## Livrables spécifiques

- Fiche de la PR : dépôt, numéro, auteur, base, nombre de fichiers et de commits, état de la CI.
- Constats numérotés, localisés, gradués, avec la règle qu’ils appliquent.
- Avis et conditions pour le lever.
- Texte de commentaire prêt à publier, seulement si l’utilisateur le demande.

## Format de sortie recommandé

1. **Avis en une phrase**, et décompte par gravité.
2. **La PR** : tableau des faits.
3. **Constats** : tableau numéro, gravité, endroit, constat, règle, suggestion.
4. **Ce qui va bien** : deux ou trois points, pour que l’auteur sache quoi garder.
5. **Non vérifié** : ce que la revue n’a pas pu lire (CI en cours, fichiers binaires, environnement).

## Checklist qualité avant réponse

- Chaque constat a-t-il un endroit précis et une règle ?
- Les bloquants violent-ils une règle écrite, et pas une préférence ?
- La signature d’assistant a-t-elle été cherchée dans les commits et dans le corps ?
- La CI a-t-elle été lue dans la PR, pas reproduite en local ?
- L’indépendance a-t-elle été vérifiée ?

## Ressources

Ces fichiers complètent cette page. Les lire au moment indiqué :

- [references/review-grid.md](references/review-grid.md) : grille de revue du compte, échelle de gravité et avis. La lire à l’étape 3.
- [references/example-output.md](references/example-output.md) : exemple fictif de revue. Le lire avant de rédiger, pour le format et le niveau de précision attendus.
- [references/quality-checklist.md](references/quality-checklist.md) : contrôles détaillés. Les passer avant de livrer, en plus de la section `Checklist qualité avant réponse`.
- [templates/prompt-template.md](templates/prompt-template.md) : modèle de demande. Le proposer à l’utilisateur quand la PR ou le contexte manquent.
