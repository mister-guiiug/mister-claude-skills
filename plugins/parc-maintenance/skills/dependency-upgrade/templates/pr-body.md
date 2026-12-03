# Corps de PR de montée

```markdown
## Montée

`<paquet>` <version actuelle> → <cible> (<correctif | mineure | majeure>).

## Pourquoi

<correctif de sécurité GHSA-…, rupture prévenue, alignement du parc, demande du tableau de bord du AAAA-MM-JJ>

## Ce qui change

- `package.json` : plage `<ancienne>` → `<nouvelle>`
- `package-lock.json` : régénéré sous Node <version de .nvmrc>
- <adaptations du code pour un majeur, une par ligne, ou « aucune »>

## À vérifier avant de fusionner

- CI verte sur cette PR.
- <point propre au paquet : rendu, build, test manuel, ou « rien de plus »>

Campagne : <lien vers le dossier de campagne, ou « aucune »>
```

Ne pas ajouter de ligne qui crédite un assistant.
