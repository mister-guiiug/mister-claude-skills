# Étapes de migration

## Ordre des applications

1. `pwa-starter-kit`, le squelette : la CI du socle vérifie qu’il se construit, il casse le premier si la version casse.
2. Un pilote parmi les applications qui avaient une copie du module promu.
3. Le reste, par lots, sous `multi-repo-campaign` au-delà de trois applications.

`create-lg-pwa-app`, le générateur, se vérifie à part : son modèle doit pointer vers la nouvelle version.

## Ce que la simulation donne

`node scripts/migrate-consumers.mjs <x.y.z>`, lancé dans le clone du socle, découvre tout dossier frère dont le `package.json` dépend de `@mister-guiiug/dev-pwa-config`, et affiche pour chacun les lignes qu’il monterait : le socle et les pairs que le consommateur déclare déjà. Sans `--write`, rien n’est écrit.

Si un consommateur attendu manque, son clone n’est pas dans l’espace de travail : le dire, ne pas le cloner sans accord.

## Retirer une copie locale

1. Trouver la copie : le commentaire d’en-tête du module promu dit de quelles applications il vient.
2. Remplacer chaque import local par l’import du sous-chemin du socle.
3. Supprimer le fichier local et ses tests propres ; garder un test applicatif s’il couvre un usage particulier.
4. Si la copie locale faisait plus que le module du socle, ne pas la supprimer : le signaler dans le bilan, c’est un manque du socle.

## Ruptures

| Constat | Conduite |
| --- | --- |
| Une pair change de majeur (par exemple `lucide-react`) | aligner la pair dans la même PR, adapter les imports |
| La configuration partagée refuse du code de l’application | corriger le code de l’application si la règle est voulue ; sinon, corriger la règle dans le socle |
| Un workflow réutilisable change d’entrée | l’étiquette majeure avance à la publication ; adapter l’appelant dans la même PR |
| La CI casse sur un module du socle | arrêter, ouvrir le sujet dans le socle (agent `socle-steward`) |

## Suivi de couverture

La version du socle de chaque application se lit dans `parc_depots` (champ de la version du socle) ou `socle_usage <depot>` du serveur MCP `mister-parc`, ou dans `donnees.json` (`usageSocle`). Le bilan cite la date du relevé lu.
