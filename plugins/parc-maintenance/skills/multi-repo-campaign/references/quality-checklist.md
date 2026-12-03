# Checklist qualité, campagne multi-dépôts

## Exactitude

- Les statuts viennent du script et du relevé des PR, pas de mémoire.
- Le bilan est la sortie de `bilan`, pas une reconstitution.

## Confidentialité

- Le dossier de campagne reste hors des dépôts et n’est pas committé.
- Aucun jeton dans le dossier ni dans les notes.

## Arrêts

- La skill s’est arrêtée à la fin de chaque vague.
- La validation porte le nom de l’utilisateur, donnée après sa réponse.
- Une validation forcée a une raison écrite, demandée par l’utilisateur.

## Suivi

- Chaque dépôt écarté a une raison.
- Les corrections humaines sont renseignées après chaque fusion.
- Aucune fusion n’a été faite par la skill ou par un agent.

## Arrêt et attente

- Un stop de l’utilisateur a déclenché `suspendre` aussitôt, sans question.
- La liste des PR ouvertes et du travail commencé a été montrée après l’arrêt.
- La reprise vient d’une demande explicite de l’utilisateur.
- Aucune attente de CI n’a dépassé la durée donnée à `relever --attendre`.
