# Checklist qualité, mode auto-réparation

## Avant de donner une commande de fusion

- Le relevé date d’après la dernière fusion, le dernier push et le dernier passage de Renovate.
- La vague vient de `vague`, pas d’une liste écrite à la main.
- Aucune rupture n’y figure sans que l’utilisateur l’ait nommée.
- Le nombre de PR, de dépôts et le redéploiement sont annoncés.

## Corrections

- La cause est prouvée par une ligne du journal.
- Le même workflow a été regardé sur `main`.
- La correction ne retire, ne saute et n’affaiblit aucun contrôle.
- Le verrou est écrit par le npm de la CI, et son diff ne contient que la montée voulue.
- Les commits ajoutés suivent Conventional Commits et disent pourquoi.

## Après chaque vague

- `apres` est sorti en 0 ou en 1, pas en 3 : tous les workflows ont fini, déploiements compris.
- Un rouge antérieur au tour est distingué d’un rouge créé par la vague.
- Les PR sautées ou refusées sont nommées avec leur raison.

## Confidentialité

- Aucun jeton ni secret dans le dossier du tour, les commits ou les PR.
- Le dossier du tour reste hors des dépôts et n’est pas committé.
