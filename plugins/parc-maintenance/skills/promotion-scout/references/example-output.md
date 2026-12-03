# Exemple de sortie, fictif

Exemple fictif : la version du socle, les applications et les fichiers sont inventés pour montrer le format.

---

# Propositions pour le socle, 2026-12-03

Socle 9.4.0. Clones des applications à leur `origin/main` du jour. `promotion-candidates.mjs --min 2`, puis lecture des copies.

## 1. Arrondi monétaire : `toCents` entre dans le socle

**Constat.** Trois applications convertissent des montants saisis en centimes, chacune à sa façon ; l’une arrondit 0,005 vers le bas.

| Application | Fichier | Ce que sa copie traite | Importateurs |
| --- | --- | --- | --- |
| `miss-exemple` | `src/utils/money.ts` | virgule et point, arrondi bancaire | 6 |
| `miss-demo` | `src/lib/cents.ts` | virgule seulement, arrondi vers le bas | 3 |
| `mister-exemple` | `src/money/parse.ts` | espaces fines, négatifs | 4 |

**Proposition.** Sous-chemin `money`, fonction `toCents(texte)` qui réunit les trois traitements, arrondi bancaire. Tests repris des trois copies.

**Migration.** Trois PR qui retirent les copies ; `miss-demo` change de comportement sur les demi-centimes, à dire dans sa PR.

**Effort** : petit. **Version** : mineure, ajout d’un sous-chemin.

## Code mort

| Application | Fichier | Exports | Importateurs |
| --- | --- | --- | --- |
| `miss-demo` | `src/hooks/useSwipe.ts` | 2 | 0 |

## Écarté

- `useConfetti` : une seule application, non recevable.
