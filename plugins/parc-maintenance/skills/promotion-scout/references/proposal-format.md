# Forme d’une proposition de promotion

```markdown
## <n>. <Titre : ce qui entre dans le socle>

**Constat.** <Ce que font les applications aujourd’hui, avec le défaut que cela produit.>

| Application | Fichier | Ce que sa copie traite | Importateurs |
| --- | --- | --- | --- |

<Application concernée qui n’a PAS de copie et subit le défaut, s’il y en a une.>

**Proposition.** <Le module ou l’option du socle, son nom de sous-chemin, ce qu’il réunit des copies.>

**Migration.** <Les PR d’application qui retirent les copies, et celles qui en profitent sans PR.>

**Effort** : petit | moyen | grand. **Version** : mineure | majeure, <raison>.
```

## Effort

| Effort | Repère |
| --- | --- |
| petit | une fonction pure, des tests repris des copies, moins d’une demi-journée |
| moyen | un composant ou un hook, plusieurs cas à réconcilier entre copies, ou une migration de plus de cinq applications |
| grand | un changement d’API publique, un nouvel outil ou workflow, ou des copies qui divergent sur le comportement |

## Version

- **Mineure** : ajout d’un sous-chemin, ou comportement amélioré à API identique.
- **Majeure** : retrait d’un sous-chemin, changement de signature, pair qui change de majeur.

## Recevabilité

| Cas | Verdict |
| --- | --- |
| Le squelette l’utilise, ou deux applications au moins l’ont écrit | recevable |
| Une seule application l’a écrit | non recevable, à revoir quand une deuxième l’écrira |
| Tous les exemplaires ont zéro importateur | suppression, pas promotion |
| Le socle l’offre déjà | dette d’adoption, `consumer-migration` |
| Les copies se contredisent sur le comportement | recevable, mais le choix du comportement est une décision de l’utilisateur à écrire dans la proposition |
