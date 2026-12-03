# Checklist qualité, tri des alertes

## Exactitude

- Chaque avis est cité par son identifiant GHSA ou CVE, tel que l’alerte le donne.
- La version corrigée vient de l’avis, pas d’une supposition.
- La portée `runtime` ou `development` est lue dans l’alerte ou le manifeste.
- Un avis non lu n’est pas résumé : `Je ne sais pas`.

## Confidentialité

- Aucun secret détecté n’est recopié, même tronqué ou masqué partiellement.
- Les dépôts privés ne sont pas exposés dans un livrable destiné à être publié.

## Exposition et priorité

- Chaque priorité cite au moins la portée et la présence dans le bundle.
- Une gravité haute ou critique classée P3 est expliquée en une phrase.
- Les alertes de secret scanning sont P1 tant que le secret n’est pas révoqué.

## Regroupement et correction

- Une même montée qui ferme plusieurs alertes forme un seul groupe.
- L’origine socle est repérée et la correction proposée en amont.
- L’absence de version corrigée est dite, avec une mesure d’attente.

## Actions

- Aucune alerte écartée, aucune dépendance montée, aucune PR ouverte par la skill.
- Chaque motif pour écarter est un motif GitHub exact, avec sa preuve.
- Un refus d’accès `403` est signalé comme tel.
