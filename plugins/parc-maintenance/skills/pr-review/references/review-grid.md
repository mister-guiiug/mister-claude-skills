# Grille de revue du compte mister-guiiug

Tirée le 2026-12-03 de l’`AGENTS.md` de l’espace de travail et du `CONTRIBUTING.md` et du `CONFIG.md` du socle `dev-pwa-config`. Un `AGENTS.md` local au dépôt prévaut pour ses spécificités.

## Thèmes

| N° | Thème | Ce qu’on cherche | Gravité si absent ou violé |
| --- | --- | --- | --- |
| 1 | Signature d’assistant | `Co-Authored-By` qui crédite un assistant ou une adresse de robot, « Generated with », « Généré par », lien promotionnel, dans un commit, le corps de la PR, un commentaire ou un fichier. Un `Co-Authored-By` qui crédite une personne est permis. | bloquant |
| 2 | Origine des configs | modification de `eslint.config.js`, `prettier.config.js`, `tsconfig.app.json`, `vitest.config.ts` ou `playwright.config.ts` qui ré-exporte ou étend `@mister-guiiug/dev-pwa-config/*` pour y ajouter une règle locale | bloquant ; la règle se change dans le socle |
| 3 | Doublon du socle | composant, hook ou utilitaire que le socle offre déjà | majeur |
| 4 | Secrets des workflows | `secrets: inherit` dans un appelant | bloquant |
| 5 | Secrets et variables | une valeur qui donne un pouvoir passée en `vars` ou copiée dans le bundle par Vite (`VITE_*`) ; une valeur publique passée en `secrets` | bloquant si un secret part dans le bundle, sinon mineur |
| 6 | Workflows réutilisables | `uses:` vers un réutilisable du socle épinglé ailleurs qu’à l’étiquette majeure (`@v6`) sans raison écrite ; bloc `permissions` absent ou trop large | majeur |
| 7 | Lockfile | `package-lock.json` désynchronisé de `package.json`, ou régénéré sous une autre version de Node que celle de `.nvmrc` (le contrôle de synchronisation du workflow réutilisable rougit) | majeur |
| 8 | Tests | correctif sans le test qui échouait avant lui | majeur dans `dev-pwa-config` (règle 4 de `CONTRIBUTING.md`), mineur ailleurs |
| 9 | CI | contrôle rouge, requis mais absent, ou en attente | bloquant si rouge sans explication |
| 10 | Fichiers de travail | `_agent/`, notes, dumps ou scripts jetables à la racine du dépôt | majeur |
| 11 | Données sensibles | secret, jeton, mot de passe, donnée personnelle dans le diff | bloquant ; ne pas recopier la valeur |
| 12 | Documentation | comportement changé sans mise à jour du `README.md` ou de l’`AGENTS.md` qui le décrit ; chiffre daté devenu faux | mineur |
| 13 | Commits | sujet hors Conventional Commits (`feat:`, `fix:`, `chore:`…) ou corps qui dit quoi au lieu de pourquoi, quand le dépôt l’exige | remarque |

## Dans `dev-pwa-config` en plus

| N° | Thème | Ce qu’on cherche | Gravité |
| --- | --- | --- | --- |
| S1 | Changeset | contenu publié modifié (champ `files` de `package.json`) ou workflow réutilisable `pwa-*.yml` modifié sans changeset | majeur ; sans montée de version, la correction n’atteint aucun consommateur |
| S2 | Promotion | module ajouté sans être utilisé par le squelette ou par au moins deux applications ; commentaire d’en-tête qui ne dit pas d’où il vient | majeur |
| S3 | Migration | promotion sans plan de migration des consommateurs écrit dans la PR | majeur |
| S4 | Fichiers engendrés | fichier engendré modifié à la main au lieu de `npm run sync` | majeur |
| S5 | Workflows | changement dans `.github/workflows/` ou `.github/actions/` : relecture attentive, ces fichiers s’exécutent dans tous les dépôts consommateurs avec leurs secrets | à signaler en remarque même si rien n’est trouvé |

## Gravité

| Gravité | Sens |
| --- | --- |
| bloquant | viole une règle écrite dont l’effet est grave ou irréversible ; la PR ne doit pas être fusionnée en l’état |
| majeur | viole une règle écrite ; à corriger avant de fusionner, sauf décision motivée de l’utilisateur |
| mineur | écart réel à faible effet ; peut suivre dans une autre PR |
| remarque | suggestion ou point d’attention, sans règle violée |

## Avis

| Avis | Condition |
| --- | --- |
| favorable | aucun bloquant, aucun majeur |
| favorable avec réserves | aucun bloquant, des majeurs que l’utilisateur peut accepter en connaissance de cause |
| défavorable | au moins un bloquant |

## Selon l’auteur

- Renovate ou Dependabot : regarder d’abord la CI, le lockfile, le changelog du paquet pour un majeur.
- Un agent : regarder d’abord les thèmes 1, 2, 3 et 10, les plus fréquents chez un agent.
- Un contributeur extérieur : thèmes 4, 5, 6 et 11 en priorité, et tout changement de workflow.
