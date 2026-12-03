# Règles de tri des alertes

## Exposition

Qualifier chaque groupe d’alertes sur ces cinq points, chacun avec sa preuve :

| Point | Question | Où le lire |
| --- | --- | --- |
| Portée | Le manifeste déclare-t-il la dépendance en `runtime` ou en `development` ? | champ `dependency.scope` de l’alerte Dependabot |
| Lien | Directe ou transitive, et par quel parent ? | `package.json`, `npm ls <paquet>` lu dans la CI ou le lockfile |
| Bundle | Le code vulnérable part-il dans ce que le site sert ? | imports de `src/`, sortie du build ; un outil de build ou de test n’y part pas |
| Condition | Que faut-il à un attaquant selon l’avis ? | texte de l’avis GHSA ou CVE |
| Surface | Qu’est-ce qui est servi : site statique, Worker, fonction, base ? | workflow de déploiement du dépôt |

Repères pour le parc : la plupart des applications sont des PWA statiques servies par GitHub Pages. Une faille du serveur de développement ou d’un outil de build ne touche pas les utilisateurs, mais elle peut toucher le poste du développeur ou la CI : le dire, sans la classer P1.

## Échelle de priorité

| Priorité | Condition | Délai indicatif |
| --- | --- | --- |
| P1 | code exposé aux utilisateurs ou aux secrets de la CI, condition d’exploitation réaliste, correctif disponible | dans la semaine |
| P2 | exposé mais condition peu réaliste, ou correctif seulement dans un majeur | au prochain entretien |
| P3 | outil de build, de test ou de développement seulement | avec les montées courantes |
| À écarter | non utilisé, faux positif, ou risque toléré et justifié | motif à poser par l’utilisateur |

Une alerte de secret scanning est toujours P1 tant que le secret n’est pas révoqué, quelle que soit la visibilité du dépôt. La skill ne recopie jamais le secret.

## Motifs pour écarter

Motifs proposés par GitHub, à employer tels quels :

| Outil | Motif | Quand |
| --- | --- | --- |
| Dependabot | `not_used` | le code vulnérable n’est pas appelé, preuve d’import à l’appui |
| Dependabot | `inaccurate` | l’avis ne correspond pas à la version installée |
| Dependabot | `tolerable_risk` | risque compris et accepté, avec la raison |
| Dependabot | `fix_started` | une PR de correction existe, la citer |
| Dependabot | `no_bandwidth` | à éviter ; préférer P3 |
| CodeQL | `false positive` | la règle se trompe sur ce code, dire pourquoi |
| CodeQL | `used in tests` | le code n’existe que dans les tests |
| CodeQL | `won't fix` | correction refusée en connaissance de cause, avec la raison |

## Où corriger

- Dépendance déclarée par l’application : montée dans l’application.
- Dépendance apportée par `@mister-guiiug/dev-pwa-config` : montée dans le socle, publication, puis migration des applications.
- Pas de version corrigée : le dire, proposer une mesure d’attente (retrait de l’import, contournement documenté par l’avis), et surveiller l’avis.
- Règle CodeQL `actions/missing-workflow-permissions` : ajouter `permissions: contents: read` au workflow, ou les droits minimaux nécessaires.
