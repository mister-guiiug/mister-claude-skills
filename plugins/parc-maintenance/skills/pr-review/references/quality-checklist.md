# Checklist qualité, revue d’une Pull Request

## Exactitude

- Chaque constat cite un fichier et une ligne, ou un commit, que la revue a réellement lus.
- Chaque constat nomme le thème de la grille qu’il applique.
- Un doute est écrit comme tel, pas tranché sans preuve.

## Confidentialité

- Un secret ou une donnée personnelle trouvés dans le diff sont signalés sans être recopiés.
- Le texte de commentaire proposé ne contient rien que l’auteur de la PR ne doive pas lire.

## Règles du compte

- Signature d’assistant cherchée dans chaque commit et dans le corps de la PR.
- Fichiers de configuration qui étendent le socle vérifiés.
- `secrets: inherit` et passage des secrets vérifiés dans tout workflow modifié.
- Pour `dev-pwa-config` : changeset, promotion, plan de migration et fichiers engendrés vérifiés.
- Un `AGENTS.md` local a été lu et appliqué s’il existe.

## Gravité et avis

- Seule une règle écrite peut fonder un bloquant ou un majeur.
- L’avis découle du décompte, selon la table de la grille.
- Les conditions pour lever l’avis sont écrites.

## Indépendance et actions

- La revue dit si la PR a été écrite dans la même conversation.
- Aucune approbation, demande de changement, fusion ni commentaire publié sans demande explicite.
- La CI a été lue dans la PR.
