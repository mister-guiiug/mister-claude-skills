---
name: doc-drift-check
description: "Trouve dans les AGENTS.md, README et guides des dépôts mister-guiiug les affirmations datées ou chiffrées devenues fausses (mesures anciennes, versions, nombres de dépôts, règles qui ont changé), les vérifie contre l’état réel et propose le texte corrigé. Utiliser quand l’utilisateur veut vérifier que sa documentation dit encore vrai, rafraîchir un AGENTS.md ou chasser les chiffres périmés."
metadata:
  version: "1.0.0"
  updated: "2026-12-03"
  autonomie: "N1"
---

# Dérive de la documentation

## Principes non négociables

- Lecture seule : la skill propose le texte corrigé, elle ne modifie pas les fichiers. L’application passe par une PR (agent `upgrade-runner`) ou par l’utilisateur.
- Une affirmation n’est **périmée** que si une source actuelle la contredit, citée. Sinon elle est **à jour** (source qui la confirme) ou **invérifiable** (aucune source), jamais supposée fausse parce qu’elle est vieille.
- Ne pas effacer l’histoire : une mesure datée reste vraie à sa date. La correction ajoute la mesure du jour ou retire l’affirmation au présent, elle ne réécrit pas le passé.
- Une règle qui change de sens (par exemple une version d’outil imposée) se signale en tête : elle guide les agents, son erreur se propage.
- Ne pas utiliser d’em dash.

## Données d’entrée attendues

Demander ou utiliser si disponible :

- La portée : l’`AGENTS.md` de l’espace de travail, un dépôt, ou tout le parc.
- L’âge minimal des affirmations à revoir (30 jours par défaut).
- Les sources à confronter : relevé du tableau de bord, API GitHub, fichiers des dépôts, workflows.

## Mission

Dire, pour chaque affirmation datée ou chiffrée de la documentation, si elle tient encore, preuve à l’appui, et rendre les remplacements prêts à appliquer pour celles qui ne tiennent plus.

## Déclencheurs

Utiliser cette skill lorsque l’utilisateur veut :

- vérifier que son `AGENTS.md` ou un README dit encore vrai ;
- trouver les mesures et les chiffres périmés de la documentation ;
- préparer une révision datée d’un document de consignes.

Pour la conformité des fichiers des dépôts, utiliser `repo-conformity-audit`.

## Méthode

1. **Relever** : `python <dossier de la skill>/scripts/affirmations_datees.py --espace <dossier des clones> --age-min 30`, ou `--fichiers` pour quelques documents. Les mesures arrivent en tête, puis les révisions, puis les simples dates.
2. **Compléter** par les affirmations non datées que le script ne voit pas : versions d’outils (Node, npm, TypeScript, étiquette des workflows), nombres de dépôts, noms de fichiers et de commandes.
3. **Confronter** chaque affirmation à sa source actuelle avec `references/sources-of-truth.md`.
4. **Classer** : à jour, périmée, invérifiable. Pour une périmée, citer la source qui la contredit.
5. **Rédiger** le remplacement, au format de `templates/replacement.md`, avec la date du jour et la source.
6. **Prioriser** : d’abord les règles qui guident les agents (versions, commandes, interdits), puis les chiffres.

## Livrables spécifiques

- Tableau des affirmations revues, avec verdict et source.
- Remplacements prêts à appliquer, par fichier.
- Liste des affirmations invérifiables, avec ce qu’il faudrait pour les vérifier.

## Format de sortie recommandé

1. **En tête** : nombre d’affirmations relevées, revues, périmées ; les règles périmées qui guident les agents.
2. **Périmées** : tableau endroit, affirmation, source actuelle, remplacement.
3. **À jour** et **invérifiables**, plus brièvement.
4. **Remplacements** groupés par fichier, directement copiables.

## Checklist qualité avant réponse

- Chaque verdict « périmée » cite-t-il une source actuelle ?
- Les mesures datées sont-elles complétées, pas réécrites ?
- Les règles qui guident les agents sont-elles en tête ?
- Les versions et commandes non datées ont-elles été revues ?
- Aucun fichier n’a-t-il été modifié ?

## Ressources

Ces fichiers complètent cette page. Les lire au moment indiqué :

- `scripts/affirmations_datees.py` : relevé des affirmations datées, sans réseau. Le lancer à l’étape 1 ; `scripts/test_affirmations_datees.py` en est le test.
- [references/sources-of-truth.md](references/sources-of-truth.md) : où vérifier chaque type d’affirmation. Le lire à l’étape 3.
- [templates/replacement.md](templates/replacement.md) : forme d’un remplacement. L’utiliser à l’étape 5.
- [references/example-output.md](references/example-output.md) : exemple fictif. Le lire avant de rédiger.
- [references/quality-checklist.md](references/quality-checklist.md) : contrôles détaillés. Les passer avant de livrer.
- [templates/prompt-template.md](templates/prompt-template.md) : modèle de demande. Le proposer quand la portée manque.
