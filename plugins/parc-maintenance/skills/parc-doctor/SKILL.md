---
name: parc-doctor
description: "Vérifie, sans rien changer, que le poste est prêt pour l’outillage parc-maintenance : Python et la garde, git, gh et son authentification, Claude Code, plugin installé, serveur MCP mister-parc, fraîcheur du tableau de bord public, variables qui font échouer les routines, dossiers de l’espace de travail. Utiliser quand une skill, une routine ou la garde ne marche pas comme prévu, après une installation, ou quand l’utilisateur demande si tout est prêt."
metadata:
  version: "1.0.0"
  updated: "2026-12-03"
  autonomie: "N1"
---

# Santé de l’outillage du parc

## Principes non négociables

- Autonomie N1, et plus strict encore : la skill n’installe rien, ne s’authentifie pas, ne change aucun réglage, ne crée aucun dossier. Elle constate et propose le remède ; l’utilisateur le fait.
- Aucun secret à l’écran : des codes de retour, des versions, des noms de variables, jamais leur valeur.
- Le constat vient de `scripts/docteur.py`. Ce que le script ne vérifie pas (la connexion effective au serveur MCP, un workflow GitHub Actions planifié) est dit non vérifié.
- Un BLOQUANT se traite avant de lancer une skill qui en dépend ; une ATTENTION dit dans quel mode dégradé on travaille.
- Pas d’em dash.

## Données d’entrée attendues

Demander ou utiliser si disponible :

- Le symptôme, s’il y en a un : skill qui ne se déclenche pas, routine en code 3, garde qui ne bloque pas, relevé introuvable.
- La racine de l’espace de travail des dépôts (par défaut `E:/Src/GithubMisterGuiiuG`).
- Le contexte d’exécution visé : session interactive, planificateur de tâches, GitHub Actions.

## Mission

Dire en une passe si l’outillage peut tourner sur ce poste, ce qui le bloque, ce qui le dégrade, et le geste exact qui répare chaque point.

## Déclencheurs

Utiliser cette skill lorsque l’utilisateur veut :

- savoir si le plugin, la garde, les routines et les sources de données sont prêts ;
- comprendre pourquoi une routine échoue en code 3, ou pourquoi la garde ne bloque pas ;
- vérifier un poste après une installation ou une mise à jour du plugin.

Pour l’état des dépôts eux-mêmes (CI, alertes, PR), utiliser `parc-triage`. Pour les conventions des dépôts, `repo-conformity-audit`.

## Méthode

1. **Lancer le contrôle** : `python <dossier de la skill>/scripts/docteur.py --espace <racine>`. Ajouter `--hors-ligne` si le réseau est coupé, `--json` pour retravailler la sortie.
2. **Lire chaque ligne** avec `references/checks.md` : ce que le contrôle prouve, ce qu’il ne prouve pas, la panne qu’il explique.
3. **Relier au symptôme** : si l’utilisateur a décrit une panne, dire quel contrôle l’explique, ou qu’aucun ne l’explique.
4. **Rendre le verdict** : prêt, prêt en mode dégradé, ou pas prêt, avec les remèdes dans l’ordre (bloquants d’abord). Les commandes de remède sont données à copier, pas lancées.

## Livrables spécifiques

- Le tableau du script, trié par gravité.
- Le lien entre le symptôme et le contrôle qui l’explique.
- La liste ordonnée des gestes à faire par l’utilisateur.
- Ce qui n’a pas été vérifié.

## Format de sortie recommandé

1. **Verdict** en une phrase.
2. **Tableau** du script.
3. **À faire**, bloquants puis attentions, une commande par ligne.
4. **Non vérifié**.

## Checklist qualité avant réponse

- Le verdict vient-il de la sortie du script, lancée dans cette conversation ?
- Aucune valeur de variable ni aucun jeton n’apparaît-il ?
- Chaque BLOQUANT a-t-il un remède précis ?
- Le symptôme décrit est-il relié à un contrôle, ou dit inexpliqué ?
- Rien n’a-t-il été installé, authentifié ou modifié ?

## Ressources

Ces fichiers complètent cette page. Les lire au moment indiqué :

- `scripts/docteur.py` : les contrôles. Le lancer à l’étape 1 ; `scripts/test_docteur.py` en est le test.
- [references/checks.md](references/checks.md) : ce que chaque contrôle prouve et les pannes qu’il explique. Le lire à l’étape 2.
- [references/example-output.md](references/example-output.md) : exemple fictif de verdict. Le lire avant de rédiger.
- [references/quality-checklist.md](references/quality-checklist.md) : contrôles détaillés. Les passer avant de répondre.
- [templates/prompt-template.md](templates/prompt-template.md) : modèle de demande. Le proposer quand le symptôme ou le contexte manquent.
