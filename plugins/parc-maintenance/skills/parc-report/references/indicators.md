# Indicateurs, définitions et pièges

Les seuils ci-dessous sont des repères de départ, à revoir après trois mois de mesures. Ils ne viennent d’aucune mesure passée.

## Campagnes (`campagne.json`)

| Indicateur | Définition | Repère d’attention | Piège |
| --- | --- | --- | --- |
| PR fusionnées sans correction majeure | (aucune + mineure) / corrections renseignées | sous 80 % | les corrections non renseignées sont exclues du taux : les compter, et les faire renseigner |
| Délai médian de la PR à la fusion | médiane, sur les PR fusionnées, du premier statut `pr-ouverte`, `ci-rouge` ou `ci-verte` au statut `fusionnee` | au-delà de 72 h | mesure l’attente de la revue humaine autant que la qualité de la PR |
| Dépôts écartés | dépôts au statut `ecartee` | plus d’un sur cinq | relire les notes : un écart n’est pas forcément un échec |
| Interventions humaines | vagues validées + PR corrigées (mineure ou majeure) | une validation forcée | une validation par vague est voulue : c’est le garde-fou, pas un coût à réduire |
| Arrêts d’urgence | suspensions passées et en cours | deux sur une même campagne | un arrêt n’est pas un échec : relire la note, c’est souvent un changement d’avis |

## Diagnostics (`diagnostics.jsonl`)

| Indicateur | Définition | Repère d’attention | Piège |
| --- | --- | --- | --- |
| Diagnostics confirmés | confirmés / (confirmés + infirmés), dernier verdict de chaque diagnostic de la période | sous 80 % | les non tranchés sont exclus du taux : les compter, et les faire clore |
| Par niveau annoncé | même taux pour `etablie`, `probable`, `a-verifier` | une cause `etablie` infirmée | une cause établie qui se révèle fausse dit que la ligne de preuve a été mal lue |

## Routines (`journal-routines.jsonl`)

| Indicateur | Définition | Repère d’attention | Piège |
| --- | --- | --- | --- |
| Passages | lignes du journal sur la période | une routine planifiée sans passage | un trou peut venir du poste éteint, pas de la routine |
| RAS, ALERTE | codes 0 et 1 | une routine toujours RAS sur un mois | toujours RAS peut vouloir dire un seuil trop haut, ou une routine inutile |
| À vérifier | code 4, réponse sans ligne de tête | plus d’un passage sur dix | la consigne de tête est à renforcer dans `routines.json` |
| Échecs | code 3 | deux échecs de suite | lire le `.erreur.txt` : authentification, budget, réseau |
| Coût | somme de `cout_usd` connus | au-delà du plafond mensuel décidé | `cout_usd` est absent quand la sortie n’était pas en JSON : le dire |

## Non mesuré, et ce qu’il faudrait enregistrer

- **Couverture des procédures par les skills** : tenir la liste des gestes de maintenance attendus et la comparer aux skills du plugin.
- **Temps de traitement avant et après l’outillage** : aucune mesure du temps passé avant l’outillage. Le délai des PR sous campagne n’en est qu’une partie.

## Décision d’autonomie

Relever un niveau d’autonomie demande au moins : trois campagnes closes, vingt PR fusionnées avec correction renseignée, un taux sans correction majeure au-dessus du repère, et aucune validation forcée sur la période. La décision reste au propriétaire et se consigne dans le CHANGELOG du plugin.
