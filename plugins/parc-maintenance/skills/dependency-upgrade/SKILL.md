---
name: dependency-upgrade
description: "Monte une librairie, un outil ou la version de Node sur un ou plusieurs dépôts mister-guiiug : plan par dépôt, une branche et une Pull Request par dépôt, lockfile écrit par le npm du runner, CI lue avant de continuer, jamais de fusion. Utiliser quand l’utilisateur veut faire une montée de version, appliquer un correctif ou une mineure sur le parc, ou traiter un majeur déjà arbitré."
metadata:
  version: "1.1.0"
  updated: "2026-12-03"
  autonomie: "N2"
---

# Montée de version sur le parc

## Principes non négociables

- Autonomie N2 : écrire sur une branche et ouvrir une Pull Request, rien de plus. Ne jamais fusionner, pousser sur `main`, forcer un push, publier, ni approuver sa propre PR. La fusion revient au propriétaire.
- Un majeur ne se monte qu’après un arbitrage explicite de l’utilisateur dans la conversation. Sans lui, s’arrêter au plan.
- **Accord explicite et arrêt.** Ouvrir les PR demande un « oui » net à une question précise (dépôts, version, branche) ; un « ça a l’air bien » ou un silence ne valent pas accord. Sur un stop de l’utilisateur, à tout moment : ne plus rien commencer, dire ce qui est déjà poussé ou ouvert, et laisser la fermeture des PR à l’utilisateur.
- Une PR par dépôt, un sujet par PR. Ne pas glisser d’autre changement « au passage ».
- Le lockfile est écrit par le npm fourni avec la version de Node de `.nvmrc`, celle du runner : vérifier `node -v` et `npm -v` dans le clone avant d’installer. Le workflow réutilisable refuse un lockfile désynchronisé avant même `npm ci`.
- Ne pas mesurer en local ce que la CI mesure : pousser, puis lire la CI. Une CI rouge arrête la vague, on diagnostique avant de continuer.
- Ne pas doubler Renovate : si une PR Renovate existe déjà pour cette montée, la faire relire plutôt que d’en ouvrir une autre.
- Une dépendance apportée par le socle `dev-pwa-config` (pair du socle) se monte dans le socle, puis se migre avec `consumer-migration`. Pas d’`overrides` local dans chaque application.
- Aucune signature d’assistant dans les commits ni dans les PR. Pas d’em dash.

## Données d’entrée attendues

Demander ou utiliser si disponible :

- Le paquet (nom exact), la version cible, la gravité (correctif, mineure, majeure).
- Les dépôts et leur version actuelle : le bouton « Copier la demande » du tableau de bord, ou la rubrique `correctifs` ou `majeures` de `a-faire.json`.
- Pour un majeur : la décision de l’utilisateur, et le guide de migration de l’amont s’il existe.
- L’emplacement des clones : par défaut, les dossiers frères dans l’espace de travail `GithubMisterGuiiuG`.

## Mission

Livrer, pour chaque dépôt concerné, une PR de montée propre et verte, ou un arrêt motivé, et laisser à l’utilisateur une liste de PR prêtes à fusionner.

## Déclencheurs

Utiliser cette skill lorsque l’utilisateur veut :

- monter une librairie, un outil de build ou Node sur un ou plusieurs dépôts ;
- appliquer les correctifs et mineures en attente du tableau de bord ;
- réaliser un majeur qu’il a déjà arbitré.

Pour migrer les applications vers une nouvelle version du socle, utiliser `consumer-migration`. Pour plus de trois dépôts, piloter les vagues avec `multi-repo-campaign`. Pour savoir quoi monter, `parc-triage`.

## Méthode

1. **Qualifier la montée.** Gravité, dépendance directe ou transitive (`transitif` dans le relevé), pair du socle ou non (outil `socle_offre` du serveur MCP `mister-parc`, ou `peerDependencies` du `package.json` du socle). Transitive : monter le parent, ou attendre ; pair du socle : renvoyer vers le socle.
2. **Vérifier Renovate.** `gh pr list -R mister-guiiug/<depot> --author app/renovate --state open`. Une PR existe : la signaler, ne pas en ouvrir une autre.
3. **Lire l’amont** pour un majeur : notes de version, ruptures, guide de migration. Lister ce qui touche le parc.
4. **Planifier** avec `references/upgrade-plan.md` : un dépôt pilote, puis le reste par vagues. Montrer le plan à l’utilisateur avant la première écriture.
5. **Pour chaque dépôt** :
   - `git -C <clone> switch main && git -C <clone> pull --ff-only` ;
   - `git -C <clone> switch -c chore/deps-<paquet>-<cible>` ;
   - modifier la plage dans `package.json` (ou le fichier `.nvmrc` pour Node) ;
   - `npm install` dans le clone, sous la version de Node de `.nvmrc` (vérifiée par `node -v`) ;
   - commit au format Conventional Commits, corps qui dit pourquoi ;
   - `git push -u origin <branche>` et `gh pr create` avec le corps du modèle `templates/pr-body.md`.
6. **Lire la CI** de chaque PR (`gh pr checks <n> -R mister-guiiug/<depot>`). Verte : suivante. Rouge : arrêter la vague, diagnostiquer avec `ci-failure-diagnostic`, corriger sur la même branche si la cause est la montée, sinon le dire.
7. **Rendre le bilan** : PR ouvertes et leur CI, dépôts écartés et pourquoi, ce qui attend l’utilisateur.

## Livrables spécifiques

- Le plan de montée, validé avant toute écriture.
- Une PR par dépôt, avec branche, commit et corps conformes.
- Le bilan : PR vertes prêtes à fusionner, PR rouges et leur diagnostic, dépôts écartés.

## Format de sortie recommandé

1. **Plan** : tableau dépôt, version actuelle, cible, vague, note (Renovate, transitif, pair du socle).
2. **Après exécution** : tableau dépôt, PR, CI, statut.
3. **À toi** : PR à fusionner, décisions restantes.

## Checklist qualité avant réponse

- Le majeur a-t-il été arbitré explicitement par l’utilisateur ?
- Le lockfile de chaque PR est-il écrit par le npm fourni avec la version de Node de `.nvmrc` ?
- Chaque PR a-t-elle été suivie jusqu’au résultat de sa CI ?
- Aucune fusion, aucun push sur `main`, aucune signature d’assistant ?
- Les pairs du socle et les transitifs ont-ils été renvoyés au bon endroit ?

## Ressources

Ces fichiers complètent cette page. Les lire au moment indiqué :

- [references/upgrade-plan.md](references/upgrade-plan.md) : règles de vagues, cas particuliers (Node, transitifs, pairs du socle, majeurs). Le lire à l’étape 4.
- [templates/pr-body.md](templates/pr-body.md) : corps de PR de montée. L’utiliser à l’étape 5.
- [references/example-output.md](references/example-output.md) : exemple fictif de plan et de bilan. Le lire avant de présenter le plan.
- [references/quality-checklist.md](references/quality-checklist.md) : contrôles détaillés. Les passer avant le bilan.
- [templates/prompt-template.md](templates/prompt-template.md) : modèle de demande. Le proposer quand le paquet, la cible ou les dépôts manquent.
