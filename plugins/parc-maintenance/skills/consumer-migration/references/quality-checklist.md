# Checklist qualité, migration des consommateurs

## Exactitude

- La version cible est publiée, la preuve est citée (release ou étiquette).
- La liste des consommateurs vient de la simulation, pas de mémoire.
- La couverture cite la date du relevé lu.

## Confidentialité

- Aucun jeton ni secret dans les commandes, commits ou PR.

## Garde-fous N2

- Simulation avant `--write` ; jamais `--install`.
- Aucune fusion, aucun push sur `main`, aucune publication du socle.
- Aucune signature d’assistant.

## Promotion

- Chaque copie locale d’un module promu est retirée ou, si elle fait plus, gardée et signalée.
- Les imports pointent vers le sous-chemin du socle.

## Technique et suivi

- `pwa-starter-kit` passe en premier.
- Lockfiles écrits par le npm fourni avec la version de Node de `.nvmrc`.
- Une CI rouge arrête la vague ; une rupture du socle est renvoyée au socle.
