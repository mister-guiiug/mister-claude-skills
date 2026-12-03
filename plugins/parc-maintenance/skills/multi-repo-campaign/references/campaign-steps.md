# Conduite d’une campagne

## Vagues

| Vague | Contenu | Arrêt |
| --- | --- | --- |
| 1 | un pilote, ou `pwa-starter-kit` pour une migration du socle | validation après le pilote |
| 2 | deux ou trois dépôts de familles différentes | validation |
| 3 et suivantes | lots de cinq à huit dépôts | validation à chaque lot |

Un dépôt hors périmètre (Rust, Python, archivé) n’entre pas dans la campagne, ou en sort avec `ecartee` et sa raison.

## Statuts

| Statut | Sens | Posé par |
| --- | --- | --- |
| `a-faire` | dans la campagne, rien de fait | `ajouter` |
| `en-cours` | branche créée, changement en cours | `marquer` |
| `pr-ouverte` | PR ouverte, CI en attente | `marquer --pr`, ou `relever` |
| `ci-rouge` | au moins un contrôle en échec | `relever` |
| `ci-verte` | tous les contrôles verts, prête à fusionner | `relever` |
| `fusionnee` | fusionnée par l’utilisateur | `relever`, ou `marquer --correction` |
| `ecartee` | abandonnée, ou PR fermée sans fusion | `marquer --note`, ou `relever` |

`fusionnee` et `ecartee` sont terminaux : un dépôt terminé ne change plus.

## Arrêt d’urgence

| Moment | Geste | Effet |
| --- | --- | --- |
| l’utilisateur dit stop, annule, attends | `suspendre <dossier> --note "..."` | `suivant` répond ARRÊT, `en-cours` refusé, validation refusée |
| juste après | montrer la liste rendue | PR ouvertes avec leur lien, travail commencé sans PR |
| ensuite | rien | fermer une PR ou jeter une branche reste à l’utilisateur |
| l’utilisateur demande la reprise | `reprendre <dossier> --par "..."` | la suspension rejoint l’historique `suspensions` |

L’arrêt ne se confirme pas : la demande de l’utilisateur suffit. La reprise, si.

## Attendre une CI

`relever --attendre 20 --intervalle 60` relève, puis recommence chaque minute tant qu’une PR est en `pr-ouverte` sans CI conclue, et s’arrête au plus tard à 20 minutes. Plafond : 60 minutes ; intervalle minimal : 30 secondes. L’attente s’arrête aussi si la campagne est suspendue. Au-delà, relancer plus tard plutôt qu’attendre.

## Niveaux de correction

Demandés à l’utilisateur après chaque fusion, ils alimentent l’indicateur « tâches réalisées sans correction majeure » de `parc-report` :

- `aucune` : fusionnée telle quelle ;
- `mineure` : retouche de forme, de message ou de détail ;
- `majeure` : logique reprise, changement refait, ou PR remplacée.

## Reprendre une campagne

1. `etat <dossier>` pour la photo.
2. `relever <dossier>` pour rattraper les fusions et fermetures faites entre-temps.
3. `suivant <dossier>` : soit la liste à traiter, soit l’arrêt de validation.

## Dossier

`_sujet-<nom>/campagne.json`, sous la racine de l’espace de travail `GithubMisterGuiiuG`. Les notes et sorties jetables de la campagne vont dans le même dossier. Rien ne se committe.
