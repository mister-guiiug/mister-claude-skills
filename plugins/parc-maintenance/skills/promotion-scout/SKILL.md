---
name: promotion-scout
description: "Repère ce que plusieurs applications mister-guiiug ont écrit chacune de leur côté et que le socle dev-pwa-config n’a pas encore, écarte le code mort, puis rédige des propositions de promotion avec constat par application, effort, version et plan de migration. Utiliser quand l’utilisateur veut savoir quoi faire entrer dans le socle, chercher des doublons entre applications ou préparer une version du socle."
metadata:
  version: "1.0.0"
  updated: "2026-12-03"
  autonomie: "N1"
---

# Éclaireur des promotions vers le socle

## Principes non négociables

- Lecture seule : la skill rédige des propositions, elle n’ouvre pas de PR. La PR de promotion revient à l’agent `socle-steward`, après accord de l’utilisateur.
- « Le socle promeut, il n’invente pas » (règle 1 du `CONTRIBUTING.md` du socle) : une proposition n’est recevable que si le squelette l’utilise ou si au moins deux applications l’ont déjà écrite. Une idée utile mais écrite nulle part n’est pas une promotion.
- Un nom partagé peut être un cadavre : un exemplaire sans importateur se supprime, il ne se promeut pas.
- Chaque constat cite l’application, le fichier et ce que fait sa copie. Pas de constat sans lecture des copies.
- Toute promotion vient avec son plan de migration (règle 2), même court.
- Ne pas utiliser d’em dash.

## Données d’entrée attendues

Demander ou utiliser si disponible :

- L’emplacement des clones : `dev-pwa-config` et les applications en dossiers frères dans `GithubMisterGuiiuG`, à leur `origin/main` du jour.
- Le seuil : nombre minimal d’applications (2 par défaut, 3 pour un tri plus sévère).
- Un thème, si l’utilisateur en a un (PDF, stockage, formulaires).

## Mission

Dire à l’utilisateur ce qui mérite d’entrer dans le socle, ce qui doit plutôt disparaître, et ce que chaque promotion coûtera, à la manière d’une note de propositions datée.

## Déclencheurs

Utiliser cette skill lorsque l’utilisateur veut :

- savoir quoi promouvoir dans le socle ;
- trouver le code écrit en plusieurs exemplaires dans les applications ;
- préparer le contenu d’une prochaine version du socle ;
- trouver le code mort d’une application.

Pour migrer les applications vers une version déjà publiée, utiliser `consumer-migration`.

## Méthode

1. **Mettre les clones à jour** ou noter leur date : un relevé sur des clones anciens se signale en tête.
2. **Relever les candidats.** Dans le clone du socle : `node scripts/promotion-candidates.mjs --root .. --min <seuil>`. Chaque exemplaire porte son nombre d’importateurs dans son application.
3. **Écarter le code mort.** `node scripts/dead-exports.mjs --root .. <application>` pour les applications concernées. Zéro importateur : proposer la suppression.
4. **Vérifier que le socle ne l’a pas déjà** : outils `socle_chercher` et `socle_module` du serveur MCP `mister-parc`, ou le `README.md` du socle. S’il l’a, c’est une dette d’adoption, pas une promotion : renvoyer vers `consumer-migration`.
5. **Lire les copies** une par une et noter ce que chacune traite que les autres ne traitent pas.
6. **Rédiger** chaque proposition avec `references/proposal-format.md` : constat, tableau par application, proposition, effort, version (mineure ou majeure), plan de migration.
7. **Trier** : promotions recevables, suppressions de code mort, dettes d’adoption, idées non recevables (écrites une seule fois).

## Livrables spécifiques

- Une note datée de propositions, numérotées, chacune avec constat, tableau des copies, proposition, effort, version et plan de migration.
- La liste du code mort trouvé.
- Les dettes d’adoption repérées au passage.

## Format de sortie recommandé

1. **En-tête** : version du socle, date et état des clones, outil et seuil employés.
2. **Propositions**, de la plus rentable à la moins rentable.
3. **Code mort** : tableau application, fichier, exports, importateurs.
4. **Dettes d’adoption** : ce que le socle a déjà et que des applications recopient.
5. **Écarté** : candidats non recevables et pourquoi.

## Checklist qualité avant réponse

- Chaque proposition repose-t-elle sur au moins deux applications ou le squelette ?
- Les copies ont-elles été lues, pas seulement comptées ?
- Le code mort est-il séparé des promotions ?
- Chaque proposition a-t-elle un plan de migration ?
- La version (mineure ou majeure) est-elle justifiée ?

## Ressources

Ces fichiers complètent cette page. Les lire au moment indiqué :

- [references/proposal-format.md](references/proposal-format.md) : forme d’une proposition et critères d’effort et de version. Le lire à l’étape 6.
- [references/example-output.md](references/example-output.md) : exemple fictif de note. Le lire avant de rédiger.
- [references/quality-checklist.md](references/quality-checklist.md) : contrôles détaillés. Les passer avant de livrer.
- [templates/prompt-template.md](templates/prompt-template.md) : modèle de demande. Le proposer quand le seuil ou les clones manquent.
