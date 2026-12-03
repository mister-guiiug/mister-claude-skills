# Exemple de sortie, fictif

Exemple fictif : le dépôt `miss-exemple`, la PR 7 et son contenu sont inventés pour montrer le format.

---

**Avis : défavorable**, 1 bloquant, 2 majeurs, 1 mineur. Le bloquant se lève en retirant une ligne de commit ; les majeurs demandent un aller-retour dans le socle.

La PR n’a pas été écrite dans cette conversation : revue indépendante.

## La PR

| Champ | Valeur |
| --- | --- |
| Dépôt et numéro | `mister-guiiug/miss-exemple#7` |
| Auteur | un agent, d’après la description |
| Base | `main` depuis `feat/export-csv` |
| Taille | 6 fichiers, 3 commits |
| CI | `CI` verte, `commits` rouge |

## Constats

| N° | Gravité | Endroit | Constat | Règle | Suggestion |
| --- | --- | --- | --- | --- | --- |
| C1 | bloquant | commit `9f8e7d6` | le message se termine par un `Co-Authored-By` vers une adresse de robot ; c’est ce que signale le contrôle `commits` rouge | thème 1 | réécrire le message sans cette ligne, puis forcer la branche de la PR |
| C2 | majeur | `eslint.config.js:12` | ajoute une règle `no-restricted-imports` dans un fichier qui étend `@mister-guiiug/dev-pwa-config/eslint-react` | thème 2 | proposer la règle dans le socle, ou la justifier comme propre à cette application dans l’`AGENTS.md` local |
| C3 | majeur | `src/utils/csv.ts` | écrit un échappement CSV ; `socle_chercher csv` trouve un module du socle qui le fait déjà | thème 3 | importer le module du socle |
| C4 | mineur | `README.md` | la fonction d’export n’est pas décrite | thème 12 | ajouter deux lignes |

## Ce qui va bien

- Les tests de l’export couvrent le cas d’une cellule contenant un point-virgule.
- Le bloc `permissions` du workflow est resté en lecture seule.

## Non vérifié

- Le rendu de l’export dans un tableur : je n’ai pas d’environnement pour l’ouvrir.
- Le module du socle trouvé en C3 couvre peut-être moins de cas : `[à compléter]` après lecture de ses tests.
