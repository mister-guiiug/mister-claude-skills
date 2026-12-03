# Exemple de sortie, bilan mensuel

> Exemple fictif. Les campagnes, dépôts, chiffres et coûts sont inventés pour montrer la forme attendue.

**En une phrase** : en novembre, la campagne de montée de version a tenu ses délais avec peu de corrections, mais deux PR fusionnées n’ont pas de correction renseignée et la routine `prs-en-attente` n’a jamais rien signalé.

## Campagnes

| Indicateur | Valeur |
| --- | --- |
| PR fusionnées sans correction majeure | 92 % (aucune 9, mineure 2, majeure 1, non renseignée 2) |
| Délai médian de la PR ouverte à la fusion | 18.5 h (14 PR) |
| Interventions humaines | 6 (vagues validées 3, dont forcées 0, plus les PR corrigées) |
| Dépôts traités | 15 : fusionnés 14, écartés 1 |
| Arrêts d’urgence | 0 |

## Diagnostics

| Indicateur | Valeur |
| --- | --- |
| Diagnostics confirmés | 83 % (confirmés 5, infirmés 1, non tranchés 3) |
| Par niveau annoncé | etablie 100 %, probable 50 %, a-verifier Je ne sais pas |

## Routines

| Routine | Passages | RAS | ALERTE | À vérifier | Échecs | Coût | Dernier |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `triage-quotidien` | 21 | 15 | 5 | 1 | 0 | 6.30 $ | 2026-11-30 |
| `prs-en-attente` | 4 | 4 | 0 | 0 | 0 | 2.10 $ | 2026-11-24 |

Coût total connu : 8.40 $.

## Non mesuré

- **Couverture des procédures par les skills** : Je ne sais pas. La liste des gestes attendus n’existe pas.
- **Temps de traitement avant et après l’outillage** : Je ne sais pas. Aucune mesure d’avant.

## Lecture et recommandations

Le taux de 92 % porte sur 12 PR renseignées sur 14 : correct, mais l’échantillon reste petit pour décider d’un niveau d’autonomie.

1. Renseigner la correction des 2 PR fusionnées qui n’en ont pas (`campagne.py marquer ... --correction`), et clore les 3 diagnostics non tranchés (`journal_diagnostics.py lister --non-tranches`).
2. Passer `prs-en-attente` de hebdomadaire à mensuelle, ou baisser son seuil : 4 RAS sur 4 pour 2.10 $.
3. Garder le niveau N2 : une seule campagne close sur la période.
