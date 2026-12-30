# Forme des livrables

Écrire en français, en phrases complètes, pour quelqu’un qui n’a pas le code sous les yeux.

## `SYNTHESE.md`

Une page : l’état d’ensemble, les premiers chantiers, cinq au plus, et pourquoi eux, les trouvailles non demandées, ce qu’il faut arrêter ou ne pas faire, les décisions de l’utilisateur. En tête : date, périmètre, commit de `origin/main` lu pour chaque produit approfondi.

## `CHANTIERS.md`

D’abord un tableau de tous les chantiers dans l’ordre recommandé : numéro, titre, produits, axe, bénéfice, effort. Les gains rapides et les axes non demandés y sont marqués. Puis chaque chantier :

```markdown
## C<n>. <Titre à l’infinitif>

**Problème.** <Ce qui ne va pas, et qui le subit.>
**Preuve.** <`depot/chemin:ligne`, adresse, mesure ou capture. Observé ou supposé.>
**Bénéfice.** <Ce que l’utilisateur final, ou l’auteur, y gagne.>
**Solution.** <Le changement proposé, et l’alternative écartée avec sa raison.>
**Où.** <Dépôts touchés, ou le socle.>
**Effort** : S | M | L. **Risque** : <ce qui peut mal tourner>. **Dépend de** : <chantier, décision, ou rien>.
**Réussi quand** <critères que quelqu’un d’autre peut vérifier>.
**À confier à** <skill ou agent du plugin, session de développement, ou utilisateur>.
```

Un chantier d’effort S peut tenir en une ligne de tableau : produit, correction, preuve, critère de réussite.

| Effort | Repère |
| --- | --- |
| S | une PR, un dépôt, un sujet |
| M | plusieurs PR, ou une décision de conception |
| L | plusieurs dépôts, une migration de données ou une refonte de parcours |

## `PRODUITS.md`

Une fiche par produit du périmètre : public visé, promesse, verdict, ce qui le sépare du niveau visé, points forts à préserver, chantiers qui le concernent, profondeur de lecture (premier passage ou approfondi, essayé en ligne ou non).

| Verdict | Sens |
| --- | --- |
| Professionnel | se recommande tel quel à un inconnu |
| Proche | un ou deux chantiers l’y amènent |
| Loin | le parcours principal, la confiance ou la fiabilité manque |
| À fusionner | un autre produit du parc ferait mieux l’affaire, le nommer |
| À arrêter | coûte plus qu’il n’apporte, dire ce que perdraient ses utilisateurs |

Accompagner chaque verdict de ce qui bloque : l’axe et le chantier. Fusionner et arrêter sont des avis : la décision revient à l’utilisateur.

## `NON-VERIFIE.md`

En tête, une partie « À vérifier avant de choisir » : les inconnues qui changeraient l’ordre des chantiers, où regarder, et ce que la réponse change. Une telle inconnue figure aussi dans la synthèse.

Ensuite : Produits et écrans non essayés et pourquoi, fichiers importants non lus, constats de sous-agents non revérifiés, hypothèses à confirmer avant d’agir, constats écartés après contrôle et pourquoi.
