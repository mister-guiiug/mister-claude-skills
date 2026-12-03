---
name: multi-repo-campaign
description: "Conduit une campagne sur plusieurs dépôts mister-guiiug, du relevé au bilan : dossier de campagne partagé, vagues, statut de chaque dépôt et de sa PR, arrêt obligatoire pour la validation de l’utilisateur entre deux vagues, bilan chiffré. Utiliser quand un même changement doit être appliqué à plus de trois dépôts, ou pour reprendre une campagne déjà ouverte."
metadata:
  version: "1.1.0"
  updated: "2026-12-03"
  autonomie: "N2"
---

# Campagne multi-dépôts

## Principes non négociables

- Autonomie N2 : les changements se font par branches et PR, jamais par fusion. La campagne ne fusionne rien.
- **Arrêt entre deux vagues.** Quand une vague est terminée, la skill s’arrête, montre le bilan de la vague et attend que l’utilisateur la valide. Seul l’utilisateur valide : `--par` porte son nom, jamais celui d’un agent. Le script refuse de faire avancer un dépôt de la vague suivante tant que la précédente n’est pas validée.
- **Arrêt d’urgence.** Si l’utilisateur dit stop, annule, attends ou laisse tomber, à n’importe quel moment : `suspendre` tout de suite, sans redemander, puis ne plus rien démarrer ni relever. Montrer la liste des PR ouvertes et du travail commencé que le script rend. Fermer une PR ou supprimer une branche reste à l’utilisateur. Seul l’utilisateur fait `reprendre`.
- **Accord explicite.** Valider une vague ou reprendre demande un « oui » net à une question précise. Un « ça a l’air bien » ou un silence ne valent pas accord.
- **Attente plafonnée.** On n’attend jamais une CI sans limite : `relever --attendre` s’arrête au plus tard après 60 minutes et dit ce qui tourne encore.
- Le dossier de campagne est la mémoire commune : chaque changement de statut passe par `scripts/campagne.py`, jamais par une modification à la main de `campagne.json`.
- Le dossier vit sous la racine de l’espace de travail, en `_sujet-<nom>/`, hors de tout dépôt, et ne se committe pas.
- Une campagne n’invente pas son changement : elle applique ce qu’une autre skill a décidé (`dependency-upgrade`, `consumer-migration`, `repo-conformity-audit`, `doc-drift-check`).
- Aucune signature d’assistant. Pas d’em dash.

## Données d’entrée attendues

Demander ou utiliser si disponible :

- Le changement à appliquer et la skill qui le décrit.
- Les dépôts concernés, et pour chacun ce qui le rend pilote ou non.
- Le nom de la campagne et le dossier `_sujet-<nom>/` (créé s’il n’existe pas).
- Pour reprendre : le dossier d’une campagne existante.

## Mission

Mener un changement sur tout un lot de dépôts sans perdre le fil ni brûler d’étape, et rendre un bilan qui dit ce qui est fusionné, ce qui est écarté, et combien l’utilisateur a dû corriger.

## Déclencheurs

Utiliser cette skill lorsque l’utilisateur veut :

- appliquer un même changement à plus de trois dépôts ;
- reprendre une campagne ouverte et savoir où elle en est ;
- clore une campagne par un bilan.

Pour un changement sur un ou deux dépôts, appeler directement `dependency-upgrade` ou l’agent `upgrade-runner`. Pour mesurer plusieurs campagnes et routines dans la durée, `parc-report`.

## Méthode

Le script se lance avec `python <dossier de la skill>/scripts/campagne.py <commande> <dossier>`.

1. **Ouvrir** : `ouvrir <dossier> --nom "..." --objectif "..." [--branche <nom commun>]`.
2. **Composer les vagues** avec `references/campaign-steps.md` : `ajouter <dossier> --vague 1 <pilote>`, puis les vagues suivantes. Montrer la composition à l’utilisateur.
3. **Traiter la vague courante** : `suivant <dossier>` donne les dépôts à traiter. Pour chacun, appliquer le changement avec la skill qui le décrit (ou l’agent `upgrade-runner`), puis `marquer <dossier> <depot> pr-ouverte --pr <lien>`.
4. **Suivre** : `relever <dossier> [--attendre <minutes> --intervalle <secondes>]` lit l’état des PR avec `gh` (lecture seule) et met à jour les statuts ; avec `--attendre`, il recommence tant qu’une CI tourne, sans dépasser la durée donnée ; `marquer ... ecartee --note "<raison>"` pour un dépôt qu’on renonce à traiter.
5. **Enregistrer les fusions** faites par l’utilisateur : après `relever`, demander combien il a dû corriger chaque PR et le noter, `marquer <dossier> <depot> fusionnee --correction aucune|mineure|majeure` si le relevé ne l’a pas déjà passée en `fusionnee`, sinon le préciser dans le bilan de vague.
6. **S’arrêter** : quand `suivant` répond `ARRÊT` (code 3), montrer `etat <dossier>` et demander la validation. L’utilisateur répond ; alors seulement `valider <dossier> <n> --par "<son nom>"`. Une vague incomplète ne se valide qu’avec `--forcer --note "<raison>"`, sur sa demande explicite.
7. **Clore** : `bilan <dossier>` quand toutes les vagues sont validées.

À tout moment, sur un stop de l’utilisateur : `suspendre <dossier> --note "<ses mots>"`, puis montrer la liste rendue. `suivant` répond alors `ARRÊT` et `marquer ... en-cours` est refusé ; une PR ouverte juste avant l’arrêt s’enregistre encore avec `pr-ouverte`, pour qu’elle figure dans la liste. Quand l’utilisateur le demande : `reprendre <dossier> --par "<son nom>"`.

## Livrables spécifiques

- Le dossier `_sujet-<nom>/campagne.json`, à jour à chaque étape.
- Le bilan de chaque vague, présenté à l’arrêt de validation.
- Le bilan final : décomptes, corrections humaines, délai médian, dépôts écartés et pourquoi.

## Format de sortie recommandé

1. **Où en est la campagne** : sortie de `etat`.
2. **Ce qui vient d’être fait** dans la vague.
3. **Arrêt** : « La vague n est terminée. Je la valide en ton nom ? » avec le bilan de vague, ou « la vague continue ».
4. **Bilan final** : sortie de `bilan`.

## Checklist qualité avant réponse

- Chaque changement de statut est-il passé par le script ?
- La skill s’est-elle arrêtée à la fin de chaque vague, et la validation vient-elle de l’utilisateur ?
- Les dépôts écartés ont-ils une raison ?
- Après un stop, la campagne est-elle suspendue et la liste des PR ouvertes montrée ?
- Les corrections humaines sont-elles renseignées pour les PR fusionnées ?
- Le dossier est-il hors de tout dépôt et non committé ?

## Ressources

Ces fichiers complètent cette page. Les lire au moment indiqué :

- `scripts/campagne.py` : le dossier de campagne et ses règles. Le lancer à chaque étape ; `scripts/test_campagne.py` en est le test.
- [references/campaign-steps.md](references/campaign-steps.md) : composition des vagues, statuts, niveaux de correction, reprise. Le lire à l’étape 2.
- [references/example-output.md](references/example-output.md) : exemple fictif d’arrêt de validation et de bilan. Le lire avant le premier arrêt.
- [references/quality-checklist.md](references/quality-checklist.md) : contrôles détaillés. Les passer à chaque arrêt.
- [templates/prompt-template.md](templates/prompt-template.md) : modèle de demande. Le proposer quand le changement ou les dépôts manquent.
