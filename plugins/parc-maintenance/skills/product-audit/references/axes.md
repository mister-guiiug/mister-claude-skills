# Axes de l’audit produit

Des questions pour regarder, pas une liste à remplir. Une question sans constat ne laisse pas de trace dans le rapport.

## Technique

- Que se passe-t-il quand le réseau, un service tiers ou une donnée ancienne fait défaut ?
- Les tests échoueraient-ils si la fonction principale cassait ?
- Les règles d’accès aux données sont-elles tenues par la base ou seulement par l’interface ?
- Le premier affichage est-il rapide sur un téléphone moyen ? Mesurer, ou lire la mesure de la CI.

## Fonctionnel

- Qu’est-ce que l’utilisateur vient faire, et peut-il aller jusqu’au bout ?
- Que propose un bon produit comparable et qui manque ici au point de faire partir ?
- Qu’est-ce qui est en trop, inachevé, ou présent sans que personne puisse l’atteindre ?

## Maintenabilité

- Que doit savoir ou faire à la main l’auteur pour que cela continue de marcher ?
- Quel changement courant oblige à toucher plusieurs endroits, ou plusieurs dépôts ?
- La documentation dit-elle encore vrai ?

## UX et UI

- Première visite : comprend-on en quelques secondes ce que c’est, pour qui, et quoi faire ?
- États vide, chargement, erreur, hors connexion : chacun dit-il quoi faire ensuite ?
- Parcours principal au pouce, au clavier et au lecteur d’écran ; contraste, taille des cibles, focus visible.
- Les textes parlent-ils la langue de l’utilisateur ? L’interface est-elle cohérente d’un écran à l’autre ?

## Selon le type de produit

| Type | À regarder en plus |
| --- | --- |
| PWA | installation, mise à jour, reprise hors connexion, données gardées sur l’appareil et leur sauvegarde |
| Extension de navigateur | permissions demandées et leur justification, fiche du magasin, comportement quand le site visé change |
| Programme de bureau ou en ligne de commande | installation par un inconnu, signature, mise à jour, message d’erreur utile |
| Service, collecteur, serveur | supervision, reprise après échec, coût et quota, ce qui se passe s’il s’arrête un mois |
| Outillage, socle, générateur | temps gagné réellement, coût d’une rupture pour les consommateurs, prise en main par un tiers |
| Site vitrine | promesse claire, produits à jour, chemin vers l’essai |

## Les axes non demandés

Relire le produit avec chacun de ces regards et noter ce que les quatre axes précédents n’auraient pas montré :

| Regard | Ce qu’il demande |
| --- | --- |
| L’utilisateur mécontent | J’ai perdu mes données, je veux signaler un problème, je veux partir avec mes données : comment ? |
| Le visiteur méfiant | Qui est derrière, que deviennent mes données, pourquoi est-ce gratuit ? |
| Le responsable juridique | Données personnelles, mineurs, santé, licences des contenus et des données, mentions dues |
| Le repreneur du code | L’auteur disparaît six mois : qu’est-ce qui s’arrête en premier ? |
| Le comptable | Quel quota gratuit casse si l’usage est multiplié par dix ? Quel service peut fermer ? |
| Le concurrent | Pourquoi choisir ce produit plutôt qu’un autre ? Quelle force n’est montrée nulle part ? |
| L’analyste | Sait-on si quelqu’un s’en sert et où il abandonne ? Quelle décision s’appuie sur cette mesure ? |
| L’architecte du portefeuille | Quels produits se recouvrent, se renforceraient ensemble, ou coûtent plus qu’ils n’apportent ? |

Ces regards sont un point de départ : un axe qui n’y figure pas et qu’un constat appuie est le bienvenu.
