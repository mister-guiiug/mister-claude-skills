# Pannes connues et corrections

Chercher ici la cause lue dans le journal. Absente : diagnostiquer avec `ci-failure-diagnostic`, corriger, puis proposer d’ajouter la ligne.

## Par symptôme

| Symptôme | Cause | Correction |
| --- | --- | --- |
| `npm audit` rouge, rouge aussi sur `main` | Alerte publiée depuis, sans rapport avec la PR | PR à part depuis `main` qui monte le paquet dans le verrou, puis mise à jour des autres PR |
| `vert sur main` pour un audit, mais l’alerte est plus récente que ce passage | `main` est touchée aussi, elle n’a pas encore tourné | Comme la ligne précédente |
| `[budget] ❌` | La montée pèse plus lourd que la borne | `mesurer <depot> <n>`, puis relever la borne : voir « Budget » |
| Verrou refusé par `npm ci` (`EUSAGE`, désynchronisé) | Verrou écrit par un autre npm, ou `main` a bougé | Voir « Verrou » |
| Un test compare deux endroits d’une même version (épingles de Node du socle) | Renovate a réparti la montée sur deux PR | Compléter une des deux PR avec toutes les épingles, plus un changeset ; Renovate ferme l’autre |
| Tests rouges après une montée de jsdom, Vitest ou Playwright | L’environnement de test a changé de comportement | Lire les notes de version, adapter le test au nouveau comportement, sans perdre ce qu’il vérifie |
| axe signale un contraste sur des couleurs que le thème ne contient pas | Mesure prise pendant une animation d’entrée | Attendre la fin des animations dans le test, sans toucher aux règles ni aux seuils |
| Le typecheck refuse une classe pourtant identique (TS2418, TS2322) | Deux versions du même paquet dans le verrou, l’une exigée par un parent | Revenir à la version qu’exige le parent, vérifier qu’il n’en reste qu’une |
| Deploy rouge sur « Vérification du site en ligne », HTTP 503 | GitHub Pages passager, le site est publié | Recharger les fichiers cités ; s’ils répondent, l’utilisateur relance : `gh run rerun <run> --failed -R mister-guiiug/<depot>` |
| Deploy rouge sur « Creating Pages deployment failed », erreur 500 | GitHub Pages passager, le site n’est pas publié | Même relance |
| uv refuse la version de Python | `requires-python` relevé au dernier correctif | Règle Renovate `matchDepTypes: ["requires-python"]`, `rangeStrategy: "widen"` |
| « Toute la CI est verte » rouge | Contrôle de synthèse | Ne rien corriger : lire les autres contrôles |

## Verrou

1. Prendre le npm de la CI, celui fourni avec la version de Node de `.nvmrc`. S’il n’est pas installé : `npm i npm@<version>` dans un dossier temporaire, puis `node <dossier>/node_modules/npm/bin/npm-cli.js`. `npx npm@11` lancé par npm 12 échoue en `EALLOWSCRIPTS`.
2. Partir du verrou de la PR, jamais de celui de `main` : repartir de `main` re-résout tout et monte des paquets que personne n’a demandés.
3. `install --package-lock-only --ignore-scripts`.
4. Relire le diff. Sous Windows, npm peut omettre des dépendances optionnelles d’autres plateformes : une entrée disparue doit n’être demandée par plus aucun paquet du verrou.
5. Une version publiée depuis moins de deux jours attend : `--before=<date>`.

## Budget

- Borne nouvelle = mesure de la CI de la PR + écart entre déploiement et CI sur `main` + 1 % environ. Le déploiement embarque des clés que la CI n’a pas, il pèse plus.
- La borne et `_pourquoi` sont dans `bundleBudget`, dans `package.json`. Ajouter à `_pourquoi` une phrase datée : ce qui a monté, la mesure, l’ancienne borne.
- Au-delà de 2 %, ou sans montée qui l’explique, ne pas relever : chercher d’abord ce qui est entré dans le paquet.
- « Pas de mesure dans le journal » : lire la ligne `TOTAL gzip` du journal enregistré par `rouges`, et le dire.
- Deux PR vertes chacune peuvent dépasser ensemble une fois fusionnées. C’est `apres` qui le voit ; la correction part alors de `main`.

## Remettre une PR à jour

| État | Geste |
| --- | --- |
| Branche de Renovate jamais touchée, en conflit, en retard, ou rouge à cause de `main` réparée depuis | L’utilisateur relance Renovate, qui rebase tout : `gh workflow run renovate.yml -R mister-guiiug/dev-pwa-config` |
| Une seule PR, sans conflit | `gh pr update-branch <n> -R mister-guiiug/<depot>`. Renovate ne la suivra plus : la mener au bout dans ce tour |
| Branche où le tour a poussé, en conflit | Fusionner `main` dedans dans un worktree, puis refaire le verrou (voir « Verrou ») |
| Dependabot | Le laisser rebaser, ou ne rien faire si une PR Renovate monte déjà les mêmes paquets : il ferme la sienne |
| Aucun contrôle | Regarder si le workflow couvre ces fichiers. Ne pas fusionner sans contrôle |
| Bloquée | Lire la règle : contrôle exigé jamais arrivé, relecture demandée. Le signaler, ne pas toucher à la règle |

## Pousser sur une branche de Renovate

- Renovate ne rebase plus une branche où quelqu’un a poussé. Elle est désormais à la charge du tour : fusionner `main` dedans si elle prend du retard.
- `gh pr update-branch` juste après une fusion recrée la branche supprimée : vérifier que la PR est encore ouverte.
- Si Renovate passe pendant une vague, les branches qu’il rebase sont sautées (« a bougé depuis le relevé ») : sans danger, elles vont à la vague suivante.

## Ruptures

Regarder le diff avant de demander l’arbitrage. Un titre « to v11 » peut cacher un correctif quand le verrou était déjà en 11 : le dire, et recommander. Pour un vrai majeur : notes de version, usages dans le dépôt, puis une recommandation d’une phrase.
