# Corps de PR de migration

```markdown
## Socle

`@mister-guiiug/dev-pwa-config` <version actuelle> → <x.y.z>.

## Ce qui change

- `package.json` : socle et pairs alignés (<liste des pairs, ou « aucune pair »>)
- `package-lock.json` : régénéré sous Node <version de .nvmrc>
- Copies locales retirées : <fichier local → sous-chemin du socle, une par ligne, ou « aucune »>

## Pourquoi

<ce que la version apporte à cette application, ruptures traitées>

## À vérifier avant de fusionner

- CI verte sur cette PR.
- <écran ou comportement touché par le module promu, ou « rien de plus »>
```

Ne pas ajouter de ligne qui crédite un assistant.
