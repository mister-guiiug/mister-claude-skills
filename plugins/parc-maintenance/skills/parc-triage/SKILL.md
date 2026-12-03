---
name: parc-triage
description: "Fait le point sur le parc de dépôts GitHub mister-guiiug à partir du relevé du tableau de bord : ce qui est rouge, ce qui attend une décision, ce qui relève de l’entretien, dans l’ordre où le traiter et avec la skill ou la personne à qui le confier. Utiliser quand l’utilisateur demande quoi faire sur ses dépôts, l’état du parc, ou le point du jour ou de la semaine."
metadata:
  version: "1.0.0"
  updated: "2026-12-03"
  autonomie: "N1"
---

# Point du parc

## Principes non négociables

- Lecture seule. Ne rien relancer, pousser, fusionner, commenter ni fermer : le point prépare des décisions, il n’en prend aucune.
- Le relevé n’est pas l’état du parc, c’est une photo datée. Toujours donner la date du relevé (`genere`) et son âge. Au-delà de douze heures, le dire en tête et vérifier en direct avec `gh` chaque sujet critique avant de le présenter comme actuel.
- Ne rien recalculer que le relevé publie déjà, et ne rien inventer qu’il ne publie pas. Une donnée absente s’écrit `Je ne sais pas`, avec la source qui manquait.
- Ne pas refaire ce que le réparateur du tableau de bord couvre déjà : lire `reparations.json` avant de proposer une relance ou un redéploiement.
- Les dépôts privés ne figurent pas dans le relevé publié : le dire si l’utilisateur en parle, au lieu de conclure qu’ils vont bien.
- Ne pas utiliser d’em dash. Rendre un point directement copiable.

## Données d’entrée attendues

Demander ou utiliser si disponible :

- La portée : tout le parc, une famille d’applications, ou une liste de dépôts.
- L’horizon : point du jour (critique et attention) ou point de la semaine (tout, décisions et entretien compris).
- Le temps disponible, pour couper la liste à ce qui tient dedans.
- Les sujets déjà en cours chez l’utilisateur, pour ne pas les reproposer.

## Mission

Dire à l’utilisateur, à partir du dernier relevé, ce qui ne va pas sur le parc, dans quel ordre le traiter et par qui, en distinguant ce qui est déjà pris en charge par l’automatisation de ce qui attend un geste humain.

## Déclencheurs

Utiliser cette skill lorsque l’utilisateur veut :

- savoir quoi faire aujourd’hui ou cette semaine sur ses dépôts ;
- connaître l’état du parc, ce qui est rouge, ce qui attend ;
- préparer une session de maintenance et la découper.

Si l’utilisateur pointe déjà un workflow rouge précis, utiliser `ci-failure-diagnostic`. Pour des alertes de sécurité, `security-alert-triage`. Pour relire une Pull Request, `pr-review`.

## Méthode

1. **Lire le relevé.** Dans l’ordre de préférence, voir `references/sources.md` :
   - les outils du serveur MCP `mister-parc` s’il est connecté (`parc_etat`, puis `parc_a_faire`) ;
   - sinon les fichiers publics du tableau de bord, `a-faire.json` d’abord ;
   - en dernier recours, `gh` en direct, dépôt par dépôt, en le signalant.
2. **Dater.** Relever `genere`, calculer son âge. Le tableau de bord ne tourne pas toutes les heures malgré son cron : un relevé de dix heures n’est pas une panne, mais il ne prouve rien sur la dernière demi-journée.
3. **Lire le réparateur.** Dans `reparations.json` : `mode` (`a-blanc` signifie que rien n’a été exécuté), `couverture` (pour chaque rubrique, `auto`, `script` ou `humain`), `actions`, `escalades` et `horsPortee`.
4. **Classer** les rubriques par niveau, dans cet ordre : `critique`, `attention`, `decision`, `entretien`. Garder la clé de rubrique (`rouges`, `alertes`, `majeures`…) pour l’orientation.
5. **Orienter** chaque rubrique avec la table de `references/sources.md` : skill du plugin, agent, ou geste réservé à l’utilisateur (fusion, publication du socle, `apply-rulesets.mjs`, arbitrage d’un majeur).
6. **Vérifier en direct** les sujets critiques si le relevé a plus de douze heures : `gh run list -R mister-guiiug/<depot> -L 3` pour un rouge, une requête HTTP pour un site.
7. **Couper** la liste au temps disponible, en gardant tout le critique.

## Livrables spécifiques

- Un point daté, classé par niveau, avec pour chaque sujet le dépôt, le constat du relevé et la suite proposée.
- La liste de ce que le réparateur couvre déjà, et de ce qu’il a écarté (`horsPortee`) avec sa raison.
- Les gestes réservés à l’utilisateur, à part.

## Format de sortie recommandé

1. **En tête** : date du relevé et âge, source lue, nombre de sujets par niveau. Une alerte si le relevé a plus de douze heures.
2. **À traiter maintenant** (critique, attention) : tableau dépôt, constat, suite, qui.
3. **Décisions qui t’attendent** : majeurs à arbitrer, PR à fusionner, socle à publier.
4. **Entretien** : correctifs et mineures, regroupés par paquet, pas par dépôt.
5. **Déjà pris en charge** : ce que le réparateur exécute ou exécuterait, et ce qu’il laisse hors de portée.
6. **Non vérifié** : ce que le relevé ne couvre pas ou ne pouvait pas lire.

## Checklist qualité avant réponse

- La date du relevé et son âge sont-ils en tête ?
- Chaque sujet critique a-t-il été revérifié en direct si le relevé a plus de douze heures ?
- Rien n’est-il proposé que le réparateur couvre déjà ?
- Chaque sujet a-t-il une suite et un responsable, skill, agent ou utilisateur ?
- Les gestes réservés à l’utilisateur sont-ils séparés et nommés ?

## Ressources

Ces fichiers complètent cette page. Les lire au moment indiqué :

- [references/sources.md](references/sources.md) : où lire le relevé, la forme des fichiers publics, les niveaux et la table d’orientation des rubriques. Le lire avant l’étape 1.
- [references/example-output.md](references/example-output.md) : exemple fictif de point. Le lire avant de rédiger, pour le format et le niveau de détail attendus.
- [references/quality-checklist.md](references/quality-checklist.md) : contrôles détaillés. Les passer avant de livrer, en plus de la section `Checklist qualité avant réponse`.
- [templates/prompt-template.md](templates/prompt-template.md) : modèle de demande. Le proposer à l’utilisateur quand la portée ou l’horizon manquent.
