# Checklist qualité, routines planifiées

## Exactitude

- Code de sortie, ligne de tête, coût et durée viennent du journal, pas d’une estimation.
- Ce qui n’a pas tourné (planification, workflow) est dit non vérifié.

## Confidentialité

- Aucune clé d’API dans une commande affichée, une tâche planifiée ou un workflow : le secret passe par l’environnement ou les secrets du dépôt.
- Les rapports restent hors des dépôts publics.

## Lecture seule

- `--permission-mode dontAsk` et la liste d’outils en lecture seule sont intacts.
- Aucune routine ne publie d’issue ni de commentaire ; seul le modèle de revue des PR commente, sans approuver ni fusionner.
- Le modèle de revue exclut les PR de forks.

## Coût

- Chaque passage a un plafond `--budget`.
- Le coût réel est lu au journal après les premiers passages.

## Suivi

- Le journal `journal-routines.jsonl` est au bon endroit pour `parc-report`.
- Une réponse sans ligne de tête est traitée comme « à vérifier ».
