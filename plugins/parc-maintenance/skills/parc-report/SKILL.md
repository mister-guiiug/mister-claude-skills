---
name: parc-report
description: "Mesure la maintenance outillée du parc mister-guiiug sur une période : taux de PR de campagne fusionnées sans correction majeure, délai médian de la PR à la fusion, dépôts écartés, interventions humaines, taux de diagnostics de CI confirmés, passages, alertes et coût des routines planifiées, et ce qui n’est pas mesurable. Utiliser quand l’utilisateur veut un bilan mensuel, savoir si l’outillage vaut ce qu’il coûte, ou décider d’un niveau d’autonomie."
metadata:
  version: "1.1.0"
  updated: "2026-12-03"
  autonomie: "N1"
---

# Indicateurs de la maintenance du parc

## Principes non négociables

- Autonomie N1 : la skill lit des fichiers et calcule. Elle n’écrit rien, ne modifie aucun dépôt.
- Les chiffres viennent de `scripts/indicateurs.py`, jamais d’une estimation. Ce qui n’est pas mesuré est écrit `Je ne sais pas`, avec ce qu’il faudrait enregistrer pour le mesurer.
- Les PR fusionnées dont la correction n’est pas renseignée sont comptées à part, jamais rangées dans « sans correction ».
- Un indicateur sur moins de cinq PR ou cinq passages est donné, mais signalé comme trop maigre pour conclure.
- Les rapports qui citent des dépôts privés ne se publient pas.
- Pas d’em dash.

## Données d’entrée attendues

Demander ou utiliser si disponible :

- Les dossiers de campagne `_sujet-*/campagne.json`, tenus par `multi-repo-campaign` (par défaut : la racine de l’espace de travail).
- Les journaux `journal-routines.jsonl`, tenus par `parc-routine` (par défaut : le dossier des rapports de routines).
- Le journal des diagnostics `diagnostics.jsonl`, tenu par `ci-failure-diagnostic` (par défaut : `_diagnostics/` sous la racine de l’espace de travail).
- La période : dates de début et de fin, ou tout l’historique.
- La question derrière la demande : bilan mensuel, coût, décision d’autonomie.

## Mission

Dire, chiffres à l’appui, si l’outillage du parc fait gagner du temps sans coûter plus qu’il ne rapporte, et ce qu’on ne sait pas encore mesurer.

## Déclencheurs

Utiliser cette skill lorsque l’utilisateur veut :

- un bilan de la maintenance sur un mois ou une période ;
- savoir combien coûtent les routines et combien d’alertes elles lèvent ;
- décider de relever ou non un niveau d’autonomie, ou d’ajouter une routine.

Pour l’état d’une seule campagne en cours, `multi-repo-campaign` (commande `etat`). Pour l’état du parc lui-même (CI, alertes, PR), `parc-triage`.

## Méthode

1. **Situer les données** : chercher les dossiers `_sujet-*` et le dossier des rapports de routines. Les demander s’ils sont introuvables.
2. **Calculer** : `python <dossier de la skill>/scripts/indicateurs.py --campagnes <racine> --journaux <dossier des routines> --diagnostics <dossier des diagnostics> [--depuis AAAA-MM-JJ] [--jusqu-a AAAA-MM-JJ]`. Ajouter `--json` pour retravailler les chiffres.
3. **Lire** les indicateurs avec `references/indicators.md` : définition, seuil d’attention, piège de lecture.
4. **Interpréter** au regard de la question : ce que les chiffres montrent, ce qu’ils ne montrent pas, et les fichiers ignorés.
5. **Recommander** au plus trois actions, chacune reliée à un chiffre : renseigner les corrections manquantes, revoir une routine trop chère ou toujours RAS, garder le niveau d’autonomie.

## Livrables spécifiques

- Le tableau des indicateurs sortis du script, sans retouche des valeurs.
- Une lecture en quelques phrases, qui distingue le mesuré du non mesuré.
- Au plus trois recommandations reliées à un chiffre.

## Format de sortie recommandé

1. **En une phrase** : ce que dit la période.
2. **Campagnes** : tableau du script.
3. **Diagnostics** : tableau du script.
4. **Routines** : tableau du script.
5. **Non mesuré** : liste du script.
6. **Lecture et recommandations**.

## Checklist qualité avant réponse

- Chaque chiffre vient-il du script, sur la période annoncée ?
- Les corrections non renseignées sont-elles visibles ?
- Les échantillons trop maigres sont-ils signalés ?
- Le non mesuré est-il dit, avec ce qu’il faudrait enregistrer ?
- Chaque recommandation est-elle reliée à un chiffre ?

## Ressources

Ces fichiers complètent cette page. Les lire au moment indiqué :

- `scripts/indicateurs.py` : calcul des indicateurs. Le lancer à l’étape 2 ; `scripts/test_indicateurs.py` en est le test.
- [references/indicators.md](references/indicators.md) : définitions, seuils et pièges. Le lire à l’étape 3.
- [references/example-output.md](references/example-output.md) : exemple fictif de bilan mensuel. Le lire avant de rédiger.
- [references/quality-checklist.md](references/quality-checklist.md) : contrôles détaillés. Les passer avant de répondre.
- [templates/prompt-template.md](templates/prompt-template.md) : modèle de demande. Le proposer quand la période ou les dossiers manquent.
