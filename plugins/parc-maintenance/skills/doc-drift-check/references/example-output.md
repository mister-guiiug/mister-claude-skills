# Exemple de sortie, fictif

Exemple fictif : le document `exemple/AGENTS.md`, ses lignes et les mesures sont inventés pour montrer le format.

---

**Dérive de `exemple/AGENTS.md`, 2026-12-03.** 9 affirmations relevées de plus de 30 jours, 9 revues : 2 périmées, 5 à jour, 2 invérifiables. **Une règle qui guide les agents est périmée** : la version de npm imposée pour le lockfile.

## Périmées

| Endroit | Affirmation | Source actuelle | Remplacement |
| --- | --- | --- | --- |
| `exemple/AGENTS.md:96` | « le lockfile écrit par npm 10 (la version du runner) » | journal du run CI du 2026-12-03 : `node-version: 26.13.1`, donc le npm de Node 26 | voir ci-dessous |
| `exemple/AGENTS.md:150` | « protégé sur 27 dépôts sur 27 », au présent | `gh api …/rulesets` : 25 dépôts `active`, 1 `disabled`, 1 absent | « Relevé du 2026-12-03 : 25 sur 27 » |

### `exemple/AGENTS.md:96`

Verdict : périmée. Source : journal du run `CI` de `miss-exemple`, lu le 2026-12-03 : `node-version: 26.13.1`.

Avant :

```text
le lockfile écrit par npm 10 (la version du runner)
```

Après :

```text
le lockfile écrit par le npm fourni avec la version de Node de `.nvmrc`, celle du runner (Node 26 au 2026-12-03)
```

## Invérifiables

- `exemple/AGENTS.md:41` : « 12 apps sur 16 gardent leurs doublons » : il faudrait relancer le relevé d’adoption du socle sur des clones à jour.
