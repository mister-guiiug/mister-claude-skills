# Exemple de sortie, fictif

Exemple fictif : les dépôts, les paquets `exemple-parser` et `exemple-devserver`, et les avis `GHSA-xxxx-0001` et `GHSA-xxxx-0002` sont inventés pour montrer le format.

---

**Tri du 2026-12-03**, source : outil `parc_alertes` du serveur MCP `mister-parc`, relevé de 06:17 UTC. 9 alertes Dependabot et 1 alerte CodeQL lues sur 4 dépôts, 3 groupes, 1 P1.

## À corriger

| Priorité | Paquet | Avis | Gravité de l’avis | Dépôts | Exposition | Correction |
| --- | --- | --- | --- | --- | --- | --- |
| P1 | `exemple-parser` 2.3.0 | GHSA-xxxx-0001 | haute | `miss-exemple`, `miss-demo` | `runtime`, importé par `src/import/lire.ts`, part dans le bundle ; l’avis exige un fichier fourni par l’utilisateur, ce que l’import de fichier permet | 2.3.4, dans la plage `^2.3.0` |
| P3 | `exemple-devserver` 5.1.0 | GHSA-xxxx-0002 | critique | 7 dépôts | `development`, serveur de dev seulement, rien dans le bundle | 5.1.2, apporté par le socle : monter dans `dev-pwa-config`, puis migrer |

La gravité critique de `exemple-devserver` ne fait pas une P1 : le serveur de développement n’est pas servi aux utilisateurs. Il reste un risque pour le poste qui le lance sur un réseau partagé.

## À écarter

| Alerte | Motif proposé | Justification |
| --- | --- | --- |
| `mister-exemple` #12, `exemple-parser` | `not_used` | dépendance transitive de l’outil de test, aucun import dans `src/` (recherche faite sur `exemple-parser`) |

Tu écartes toi-même l’alerte dans GitHub, la skill ne le fait pas.

## CodeQL

| Règle | Fichier et ligne | Verdict | Raison |
| --- | --- | --- | --- |
| `actions/missing-workflow-permissions` | `miss-demo/.github/workflows/ci.yml:1` | vrai positif | aucun bloc `permissions`, le jeton hérite des droits par défaut ; ajouter `permissions: contents: read` |

## Non lu ou incertain

- `miss-prive-exemple` : dépôt privé, absent du relevé. `Je ne sais pas`.
