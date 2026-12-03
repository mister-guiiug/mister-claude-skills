# Checklist qualité, point du parc

## Exactitude

- Chaque sujet vient du relevé ou d’une commande `gh` citée, jamais d’une supposition.
- La date `genere` est recopiée telle quelle, l’âge est calculé par rapport à l’heure actuelle.
- Les nombres (dépôts, alertes, PR) sont ceux du relevé, pas des estimations.
- Un champ absent du relevé est signalé, pas comblé.

## Confidentialité

- Aucun jeton, aucune clé, aucun contenu de secret n’apparaît, même tronqué.
- Les dépôts privés ne sont pas listés à partir d’une autre source sans que l’utilisateur l’ait demandé.

## Fraîcheur

- Relevé de plus de douze heures : alerte en tête et revérification des sujets critiques.
- Ce qui a été revérifié est distingué de ce qui ne l’a pas été.

## Réparateur

- `mode` lu et rapporté, en particulier `a-blanc`.
- Aucune relance proposée si `suivi` montre qu’elle a déjà été tentée.
- Les sujets `horsPortee` sont rendus à l’utilisateur avec la raison du réparateur.

## Orientation

- Chaque sujet a une suite : skill, agent ou geste de l’utilisateur.
- Fusion, publication du socle, application des rulesets et arbitrage des majeurs sont attribués à l’utilisateur, jamais à un agent.
- Les montées sont regroupées par paquet, pas répétées dépôt par dépôt.

## Lisibilité

- Le critique tient en un écran.
- Le point est directement copiable, sans em dash.
