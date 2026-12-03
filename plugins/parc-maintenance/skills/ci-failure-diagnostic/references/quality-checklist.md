# Checklist qualité, diagnostic d’une CI rouge

## Exactitude

- Le run diagnostiqué est identifié sans ambiguïté : dépôt, identifiant, commit, essai.
- La ligne de preuve est recopiée telle quelle, avec son numéro.
- Une cause sans ligne de preuve est marquée probable ou à vérifier, jamais établie.
- La première erreur du journal a été lue, pas seulement la dernière.

## Confidentialité

- Aucun secret, jeton, valeur de variable ni URL signée dans les extraits : `[secret retiré]`.
- Les extraits sont limités aux lignes utiles, le journal entier n’est pas recopié.

## Origine

- Le fichier du workflow appelant a été lu.
- Si un workflow réutilisable du socle est en cause, son nom et l’étiquette appelée sont donnés.
- Une correction qui relève du socle est proposée en amont, jamais en copie dans l’application.

## Réparateur et relance

- `reparations.json` a été lu ; `mode`, `suivi` et `horsPortee` sont pris en compte.
- Une relance n’est proposée que pour une cause transitoire, et jamais si elle a déjà été tentée.
- Aucune commande d’écriture n’a été lancée par la skill.

## Action

- L’action dit où, quoi, avec quelle commande et par qui.
- Elle dit ce qu’elle ne règle pas.
- Les autres dépôts au même motif sont listés, ou l’absence de motif commun est dite.

## Journal des diagnostics

- `chercher` a été lancé avant de conclure ; les cas voisins sont cités comme repères, pas comme preuves.
- Le diagnostic est noté, avec une signature sans secret et le bon niveau (établie, probable, à vérifier).
- Aucun verdict n’est enregistré sans le retour de l’utilisateur sur la correction.
