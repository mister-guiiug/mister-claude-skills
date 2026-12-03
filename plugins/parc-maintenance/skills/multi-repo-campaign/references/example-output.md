# Exemple de sortie, fictif

Exemple fictif : la campagne, les dépôts et les PR sont inventés.

---

## Arrêt de validation, vague 2

`suivant` répond : la vague 2 est terminée et attend ta validation.

| Dépôt | Statut | PR | Correction |
| --- | --- | --- | --- |
| `miss-demo` | fusionnee | …/miss-demo/pull/8 | mineure |
| `mister-exemple` | fusionnee | …/mister-exemple/pull/15 | aucune |
| `miss-autre` | ecartee | | |

`miss-autre` est écarté : dépôt archivé, raison notée.

La vague 3 compte 6 dépôts. **Je valide la vague 2 en ton nom ?** Rien ne bougera avant ta réponse.

---

## Bilan final

```text
# Bilan : Montée de exemple-lib 3.4

- Dépôts : 9 ; fusionnés 8, écartés 1, en cours 0.
- Corrections humaines sur les PR fusionnées : aucune 6, mineure 2, majeure 0, non renseignée 0.
- Délai médian de la PR ouverte à la fusion : 5.5 h sur 8 PR.
- Vagues validées : 3 sur 3, dont 0 forcées.
```
