# Pannes connues du parc

Relevé le 2026-12-03 à partir de l’`AGENTS.md` de l’espace de travail et de la documentation du socle `dev-pwa-config`. Chaque ligne est un **repère** : elle dit quoi chercher dans le journal, elle ne prouve rien seule. Statut `à vérifier` tant que le journal du run ne montre pas le signe.

| Panne | Signe à chercher dans le journal | Origine | Action habituelle |
| --- | --- | --- | --- |
| Lockfile désynchronisé | le job de contrôle du lockfile du workflow réutilisable échoue avant `npm ci`, ou `npm ci` refuse le lockfile | application | régénérer `package-lock.json` sous la version de Node de `.nvmrc`, celle du runner (Node 26 et son npm au relevé du 2026-12-03) |
| `npx github:` refusé | `EALLOWGIT` | appelant | placer `--allow-git=root` avant le paquet |
| Pages publie le README | site en ligne qui affiche le README, ou `404` après un PUT sur un dépôt neuf | réglages GitHub | créer Pages par un POST, puis passer la source en workflow par un PUT |
| `uses:` vers un dépôt renommé | `Unable to resolve action` ou workflow introuvable | appelant | pointer vers le nouveau nom, GitHub ne redirige pas les `uses:` |
| Variable de build vide | CI verte mais application qui ne fonctionne pas, `apiKey: undefined` dans le bundle | configuration | déclarer la variable en `vars`, activer `required-env` sur `pwa-deploy.yml` |
| Budget de bundle dépassé | sortie de `pwa-bundle-budget`, `totalGzipKb` ou `mainChunkKb` | application | lire ce qui a grossi, ne pas relever le plafond sans le dire |
| Binding natif absent | module natif introuvable pour la plateforme du runner | dépendance | ne pas conclure d’une mesure locale, lire `pwa-bindings` |
| Signature d’assistant | échec du contrôle `no-ai-attribution`, contexte `commits` | commits | réécrire les messages de commit concernés, sans la ligne refusée |
| Contexte requis qui n’arrive jamais | PR bloquée en attente d’un contrôle qui ne démarre pas | ruleset | contexte requis absent des workflows ; corriger le ruleset depuis le socle |
| `Dependabot Updates` rouge | workflow dynamique `dynamic/dependabot/dependabot-updates` | GitHub | lire le journal Dependabot ; souvent hors de portée du réparateur |
| Workflow réutilisable corrigé mais pas reçu | correctif présent sur `main` du socle, absent du run | socle | une correction de `pwa-*.yml` ne part qu’avec une publication, l’étiquette `v6` avance alors |

## Où regarder dans le socle

- Les workflows réutilisables : `pwa-ci.yml`, `pwa-deploy.yml`, `pwa-lighthouse.yml`, `cleanup-runs.yml`, `pwa-supabase-migrate.yml`, `pwa-supabase-keepalive.yml`, `pwa-worker-deploy.yml`.
- L’étiquette `v6` est roulante : le run a exécuté la version publiée au moment du run, pas forcément celle de `main`.
- Les secrets sont passés nommément. Un `secrets: inherit` dans un appelant est une erreur à signaler, même s’il n’est pas la cause.

## Ajouter une panne à cette table

Seulement après l’avoir vue dans un vrai journal, avec la date et le dépôt du premier constat dans le message de commit. Bon candidat : un cas du journal des diagnostics confirmé sur deux dépôts au moins (`journal_diagnostics.py lister`).
