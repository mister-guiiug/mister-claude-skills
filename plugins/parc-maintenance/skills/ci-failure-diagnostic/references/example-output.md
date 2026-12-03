# Exemple de sortie, fictif

Exemple fictif : les dépôts `miss-exemple` et `miss-demo`, le run et le journal sont inventés pour montrer le format et le niveau de preuve.

---

**Verdict.** `npm ci` refuse le lockfile de `miss-exemple`, régénéré avec npm 11 dans la PR fusionnée la veille : cause **établie**. Régénérer `package-lock.json` avec npm 10 dans une PR, une relance ne changerait rien.

## Le run

| Champ | Valeur |
| --- | --- |
| Dépôt | `mister-guiiug/miss-exemple` |
| Workflow | `CI`, appelle `dev-pwa-config/.github/workflows/pwa-ci.yml@v6` |
| Branche, commit | `main`, `a1b2c3d` (PR fictive « montée de vitest ») |
| Date, essai | 2026-12-02 08:14 UTC, essai 1 |
| Réparateur | `rouges` en `auto`, aucune relance dans `suivi` pour ce run, mode `a-blanc` |

## La preuve

```text
42  Run npm ci
43  npm error code EUSAGE
44  npm error `npm ci` can only install packages when your package.json and package-lock.json are in sync.
45  npm error Invalid: lock file's @rollup/rollup-linux-x64-gnu@4.0.0 does not satisfy libc field
```

La ligne 45 nomme le champ `libc`, que npm 10 retire et que npm 11 écrit.

## Analyse

- **Origine** : application. L’étape fautive est `npm ci` dans `pwa-ci.yml`, mais le réutilisable n’a pas changé depuis la dernière CI verte ; c’est le lockfile qui a changé.
- **Classe** : dépendance.
- **Pour** : le dernier run vert précède la PR ; la PR modifie `package-lock.json` ; la ligne 45.
- **Contre** : aucun élément.
- **Motif commun** : aucun autre dépôt ne montre ce message dans `motifsPartages`.

## Action proposée

- **Où** : `miss-exemple`, nouvelle branche.
- **Quoi** : régénérer le lockfile avec npm 10 (`npx -y npm@10 install --package-lock-only`), ouvrir une PR, laisser la CI trancher.
- **Qui** : toi, ou un agent de production quand le lot 2 du plugin existera.
- **Ne pas faire** : relancer le run, il échouerait de la même façon.

## Ce qui reste à vérifier

- Que la PR suivante ne réintroduit pas un lockfile npm 11 : l’auteur travaillait peut-être avec npm 11 en local.
