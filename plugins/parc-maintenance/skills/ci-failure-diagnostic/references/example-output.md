# Exemple de sortie, fictif

Exemple fictif : le dépôt `miss-exemple`, le run, les chiffres et le journal sont inventés pour montrer le format et le niveau de preuve.

---

**Verdict.** Le budget de bundle de `miss-exemple` est dépassé depuis la PR fusionnée la veille, qui importe toute une librairie de graphiques dans le morceau principal : cause **établie**. Charger le graphique à la demande dans une PR, une relance ne changerait rien.

## Le run

| Champ | Valeur |
| --- | --- |
| Dépôt | `mister-guiiug/miss-exemple` |
| Workflow | `CI`, appelle `dev-pwa-config/.github/workflows/pwa-ci.yml@v6` |
| Branche, commit | `main`, `a1b2c3d` (PR fictive « écran de statistiques ») |
| Date, essai | 2026-12-02 08:14 UTC, essai 1 |
| Réparateur | `rouges` en `auto`, aucune relance dans `suivi` pour ce run, mode `a-blanc` |

## La preuve

```text
211  > pwa-bundle-budget
212  mainChunkKb : 312 (plafond 250)
213  totalGzipKb : 498 (plafond 600)
214  Budget dépassé : mainChunkKb
```

La ligne 212 montre le morceau principal au-dessus de son plafond ; le total reste sous le sien.

## Analyse

- **Origine** : application. Le réutilisable n’a pas changé depuis la dernière CI verte ; c’est le code qui a grossi.
- **Classe** : code de l’application.
- **Pour** : le dernier run vert précède la PR ; la PR ajoute un import statique de la librairie de graphiques dans `src/pages/Stats.tsx` ; ligne 212.
- **Contre** : aucun élément.
- **Motif commun** : aucun autre dépôt ne montre ce message dans `motifsPartages`.

## Action proposée

- **Où** : `miss-exemple`, nouvelle branche.
- **Quoi** : charger `Stats` avec `React.lazy`, ouvrir une PR, laisser la CI mesurer.
- **Qui** : toi, ou l’agent `upgrade-runner` sur ta demande.
- **Ne pas faire** : relancer le run, ni relever le plafond `mainChunkKb` sans le dire.

## Ce qui reste à vérifier

- Le poids réel après découpage : seule la CI le mesure, pas un build local.
