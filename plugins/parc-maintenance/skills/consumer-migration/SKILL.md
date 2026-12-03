---
name: consumer-migration
description: "Migre les applications mister-guiiug vers une version publiée du socle dev-pwa-config : plan tiré de migrate-consumers.mjs, une Pull Request par application avec les pairs alignés et les copies locales remplacées par le module du socle, suivi jusqu’à la dernière fusion. Utiliser quand l’utilisateur vient de publier le socle, veut aligner les consommateurs ou finir une promotion."
metadata:
  version: "1.1.0"
  updated: "2026-12-03"
  autonomie: "N2"
---

# Migration des consommateurs du socle

## Principes non négociables

- Autonomie N2 : une branche et une PR par application, jamais de fusion, jamais de push sur `main`, jamais de publication du socle.
- **Accord explicite et arrêt.** Ouvrir les PR demande un « oui » net à une question précise (dépôts, version, branche) ; un « ça a l’air bien » ou un silence ne valent pas accord. Sur un stop de l’utilisateur, à tout moment : ne plus rien commencer, dire ce qui est déjà poussé ou ouvert, et laisser la fermeture des PR à l’utilisateur.
- On ne migre que vers une version **publiée** du socle (étiquette `v<x.y.z>` présente, paquet disponible). Une version sur `main` mais non publiée n’atteint personne.
- « Promouvoir sans migrer, c’est ne pas avoir fini » (règle 2 du `CONTRIBUTING.md` du socle) : quand la version promeut un module, la PR d’application remplace aussi la copie locale par l’import du socle.
- `migrate-consumers.mjs` sans `--write` ne fait que simuler : toujours commencer par là. Ne pas utiliser `--install`, qui installe tous les clones d’un coup avec le Node courant ; régénérer le lockfile de chaque application avec le npm fourni avec la version de Node de `.nvmrc`.
- Ne pas modifier une configuration qui ré-exporte le socle pour compenser une rupture : la corriger dans le socle.
- Aucune signature d’assistant. Pas d’em dash.

## Données d’entrée attendues

Demander ou utiliser si disponible :

- La version cible du socle, et ce qu’elle change (CHANGELOG du socle, section de la version).
- Les modules promus par cette version et les applications qui en avaient une copie (plan de migration écrit dans la PR de promotion).
- L’emplacement des clones : `dev-pwa-config` et les applications en dossiers frères dans `GithubMisterGuiiuG`.

## Mission

Amener chaque application consommatrice à la version publiée du socle par une PR verte, copies locales retirées quand le module a été promu, et dire lesquelles restent en retard et pourquoi.

## Déclencheurs

Utiliser cette skill lorsque l’utilisateur veut :

- aligner les applications après une publication du socle ;
- terminer une promotion en retirant les copies locales ;
- savoir quelles applications sont en retard sur le socle.

Pour monter une autre dépendance, utiliser `dependency-upgrade`. Pour repérer ce qui mérite d’entrer dans le socle, `promotion-scout`.

## Méthode

1. **Vérifier la publication.** `gh release view v<x.y.z> -R mister-guiiug/dev-pwa-config`, ou l’outil `socle_doc` du serveur MCP `mister-parc`. Pas publiée : s’arrêter.
2. **Lire ce que la version change** : CHANGELOG du socle, ruptures, pairs déplacées, modules promus et leur plan de migration.
3. **Simuler.** Dans le clone du socle : `node scripts/migrate-consumers.mjs <x.y.z>`. Garder la liste des consommateurs et des lignes à monter, pairs comprises.
4. **Repérer les copies locales** des modules promus : recherche du nom du module ou de ses exports dans `src/` de chaque application.
5. **Planifier** avec `references/migration-steps.md` : `pwa-starter-kit` d’abord (la CI du socle le construit), puis un pilote, puis le reste. Au-delà de trois applications, piloter les vagues avec `multi-repo-campaign`. Montrer le plan avant d’écrire.
6. **Pour chaque application** : branche `chore/socle-<x.y.z>`, `package.json` aligné (socle et pairs), copie locale remplacée par l’import du socle et supprimée, `npm install` sous la version de Node de `.nvmrc`, commit, push, PR avec le modèle `templates/pr-body.md`.
7. **Lire la CI**, arrêter la vague sur un rouge et le diagnostiquer avec `ci-failure-diagnostic`. Une rupture qui vient du socle se corrige dans le socle (agent `socle-steward`), pas dans l’application.
8. **Suivre jusqu’au bout** : `parc_depots` ou `socle_usage` pour la version du socle de chaque application ; le bilan dit qui reste en retard.

## Livrables spécifiques

- Plan : consommateurs, lignes à monter, copies à retirer, vagues.
- Une PR par application.
- Bilan de couverture : applications à jour, PR en attente, applications en retard et raison.

## Format de sortie recommandé

1. **Version et ce qu’elle change**, en trois lignes.
2. **Plan** : tableau application, version actuelle du socle, pairs à aligner, copies à retirer, vague.
3. **Après exécution** : tableau application, PR, CI, statut.
4. **Couverture** : « n applications sur m à jour », et les autres.

## Checklist qualité avant réponse

- La version est-elle publiée ?
- La simulation a-t-elle précédé toute écriture ?
- Les copies locales des modules promus sont-elles retirées dans les PR ?
- Les lockfiles sont-ils écrits par le npm fourni avec la version de Node de `.nvmrc` ?
- Les ruptures venant du socle sont-elles renvoyées au socle ?

## Ressources

Ces fichiers complètent cette page. Les lire au moment indiqué :

- [references/migration-steps.md](references/migration-steps.md) : ordre des applications, retrait d’une copie locale, cas de rupture. Le lire à l’étape 5.
- [templates/pr-body.md](templates/pr-body.md) : corps de PR de migration. L’utiliser à l’étape 6.
- [references/example-output.md](references/example-output.md) : exemple fictif de plan et de couverture. Le lire avant de présenter le plan.
- [references/quality-checklist.md](references/quality-checklist.md) : contrôles détaillés. Les passer avant le bilan.
- [templates/prompt-template.md](templates/prompt-template.md) : modèle de demande. Le proposer quand la version cible manque.
