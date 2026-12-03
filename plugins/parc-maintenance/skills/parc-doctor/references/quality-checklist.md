# Checklist qualité, santé de l’outillage

## Lecture seule

- Rien n’a été installé, authentifié, configuré ni créé.
- Les remèdes sont des commandes à copier, pas des commandes lancées.

## Confidentialité

- Aucune valeur de variable, aucun jeton, aucune sortie brute de `gh auth status`.

## Exactitude

- Le tableau est celui du script, lancé dans cette conversation, avec le bon `--espace`.
- Un contrôle lancé dans un autre contexte que celui de la panne (session interactive contre tâche planifiée) est signalé : le `PATH` et l’environnement diffèrent.
- La connexion effective au serveur MCP et l’appel de la garde par une session sont dits non vérifiés, sauf test explicite.

## Utilité

- Les bloquants viennent en premier, chacun avec un remède précis.
- Le symptôme décrit par l’utilisateur est relié à un contrôle, ou dit inexpliqué.
