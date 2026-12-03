---
name: security-alert-triage
description: "Trie les alertes Dependabot et CodeQL des dépôts mister-guiiug : exposition réelle en production, version corrigée, regroupement par paquet sur tout le parc, priorité et motif proposé pour écarter une alerte. Utiliser quand l’utilisateur demande quelles alertes de sécurité, CVE ou vulnérabilités traiter d’abord, ou si une alerte le concerne vraiment."
metadata:
  version: "1.0.0"
  updated: "2026-12-03"
  autonomie: "N1"
---

# Tri des alertes de sécurité

## Principes non négociables

- Lecture seule. Ne pas écarter (`dismiss`) une alerte, ne pas monter de dépendance, ne pas ouvrir de PR : proposer, l’utilisateur décide et agit.
- Une gravité CVSS n’est pas une priorité. La priorité dépend de l’exposition : le code vulnérable part-il dans le bundle servi aux utilisateurs, ou ne sert-il qu’à construire ou tester ?
- Ne jamais affirmer qu’une alerte est sans danger sans dire pourquoi, preuve à l’appui : portée du manifeste, chemin d’import, condition d’exploitation tirée de l’avis.
- Citer l’identifiant de l’avis (GHSA, CVE) et sa source. Ne pas paraphraser un avis qu’on n’a pas lu : `Je ne sais pas`.
- Une dépendance qui vient du socle `dev-pwa-config` se corrige dans le socle, puis se migre : ne pas proposer un `overrides` local dans chaque application.
- Ne jamais recopier de secret détecté par une alerte de secret scanning, même partiellement.
- Ne pas utiliser d’em dash.

## Données d’entrée attendues

Demander ou utiliser si disponible :

- La portée : un dépôt, une liste, ou tout le parc.
- Les alertes, si l’utilisateur les a déjà : lien, capture ou liste. Sinon, les lire (voir Méthode).
- Ce qui est servi en production pour les dépôts concernés : site statique, Worker, base Supabase, extension.
- Les alertes déjà écartées ou en cours de traitement, pour ne pas les reproposer.

## Mission

Dire quelles alertes demandent une action, dans quel ordre, avec quelle version corrige, où faire la correction, et lesquelles peuvent être écartées avec quel motif.

## Déclencheurs

Utiliser cette skill lorsque l’utilisateur veut :

- savoir quelles alertes Dependabot ou CodeQL traiter d’abord ;
- savoir si une CVE le concerne vraiment ;
- préparer la montée d’un paquet vulnérable sur plusieurs dépôts ;
- écarter une alerte avec un motif défendable.

Pour une CI rouge, utiliser `ci-failure-diagnostic`. Pour relire la PR qui corrige une alerte, `pr-review`.

## Méthode

1. **Lire les alertes.** De préférence l’outil `parc_alertes` du serveur MCP `mister-parc`, qui donne déjà la part en production. Sinon, en lecture : `gh api repos/mister-guiiug/<depot>/dependabot/alerts?state=open` et `gh api repos/mister-guiiug/<depot>/code-scanning/alerts?state=open`. Un refus `403` signifie un jeton sans les droits de sécurité : le dire, ne pas conclure qu’il n’y a pas d’alerte.
2. **Regrouper par paquet** et par avis sur tout le parc : une montée de `vite` qui ferme douze alertes est un seul sujet.
3. **Qualifier l’exposition** de chaque groupe avec `references/triage-rules.md` : portée du manifeste (`runtime` ou `development`), dépendance directe ou transitive, chemin d’import, présence dans le bundle, condition d’exploitation de l’avis.
4. **Trouver la correction** : `first_patched_version` de l’avis, compatibilité avec la plage déclarée, dépendance parente à monter si elle est transitive, origine socle ou application.
5. **Pour CodeQL**, lire la règle, le fichier et la ligne, puis juger vrai ou faux positif avec la raison.
6. **Prioriser** de P1 à P3, ou proposer d’écarter avec le motif GitHub correspondant.
7. **Rendre le plan** : un sujet par groupe, dans l’ordre de priorité.

## Livrables spécifiques

- Tableau des groupes : paquet, avis, gravité de l’avis, dépôts, exposition, version corrigée, priorité.
- Pour chaque alerte à écarter : motif GitHub proposé et justification.
- Pour CodeQL : verdict vrai ou faux positif par alerte, avec la ligne.
- Où corriger : application, socle, ou attente d’un correctif amont.

## Format de sortie recommandé

1. **En tête** : nombre d’alertes lues, nombre de groupes, nombre de P1, source et date.
2. **À corriger** : tableau trié par priorité.
3. **À écarter** : tableau alerte, motif, justification. Rappeler que l’utilisateur écarte lui-même.
4. **CodeQL** : tableau règle, fichier et ligne, verdict, raison.
5. **Non lu ou incertain** : dépôts sans accès, avis non trouvés.

## Checklist qualité avant réponse

- Chaque priorité est-elle justifiée par l’exposition, pas seulement par la gravité ?
- Chaque alerte à écarter a-t-elle un motif et une preuve ?
- Les alertes sont-elles regroupées par paquet sur tout le parc ?
- L’origine socle est-elle repérée quand la dépendance vient de `dev-pwa-config` ?
- Les refus d’accès sont-ils signalés, et non lus comme une absence d’alerte ?

## Ressources

Ces fichiers complètent cette page. Les lire au moment indiqué :

- [references/triage-rules.md](references/triage-rules.md) : règles d’exposition, échelle de priorité et motifs pour écarter. Le lire à l’étape 3.
- [references/example-output.md](references/example-output.md) : exemple fictif de tri. Le lire avant de rédiger, pour le format attendu.
- [references/quality-checklist.md](references/quality-checklist.md) : contrôles détaillés. Les passer avant de livrer, en plus de la section `Checklist qualité avant réponse`.
- [templates/prompt-template.md](templates/prompt-template.md) : modèle de demande. Le proposer à l’utilisateur quand la portée manque.
