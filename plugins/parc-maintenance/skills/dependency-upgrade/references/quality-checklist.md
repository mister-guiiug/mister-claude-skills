# Checklist qualité, montée de version

## Exactitude

- Le nom exact du paquet et les versions viennent du relevé ou du `package.json`, pas de mémoire.
- Le plan a été montré et accepté avant la première écriture.
- Le bilan reflète l’état de la CI lu dans la PR.

## Confidentialité

- Aucun jeton dans les commandes affichées, les commits ou les PR.
- Aucune donnée d’un dépôt privé recopiée dans une PR publique.

## Garde-fous N2

- Aucune fusion, aucun push sur `main`, aucun push forcé, aucune publication.
- Un majeur n’a été monté qu’après arbitrage explicite.
- Aucune signature d’assistant dans les commits et les corps de PR.

## Technique

- Lockfile régénéré par le npm fourni avec la version de Node de `.nvmrc`, `node -v` vérifié.
- Une PR par dépôt, sans changement étranger à la montée.
- Pairs du socle renvoyés au socle, transitifs traités par leur parent.
- PR Renovate existantes repérées, pas doublées.

## Suivi

- Une CI rouge a arrêté la vague et reçu un diagnostic.
- Les dépôts écartés sont listés avec leur raison.
