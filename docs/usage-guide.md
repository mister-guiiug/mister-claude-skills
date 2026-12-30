# Guide d’usage

## En cas de doute

Passer par `career-skills-router`. Il pose deux questions au maximum, identifie l’objectif réel et propose l’enchaînement adapté.

## Choisir la bonne skill

| Besoin | Skill |
| --- | --- |
| Je ne sais pas par où commencer | `career-skills-router` |
| Audit complet du profil depuis son export PDF | `linkedin-pdf-profile-audit` |
| Profil LinkedIn, une section précise | `linkedin-profile-optimizer` |
| Photo de profil et bannière LinkedIn | `linkedin-profile-photo-prompt` |
| Positionnement senior | `executive-personal-branding` |
| Réalisations et preuves d’impact | `achievement-extractor` |
| CV | `cv-optimizer` |
| Relecture recruteur | `recruiter-perspective-reviewer` |
| Préparation d’entretien | `interview-preparation` |
| Salaire, package, contre-offre | `salary-negotiation` |
| Message de mise en relation ou relance | `networking-outreach` |
| Idées et angles de posts | `thought-leadership-generator` |
| Rédaction finale d’un contenu | `executive-content-writer` |
| Récit de projet d’architecture | `architecture-storytelling-expert` |
| Réponse à un appel à conférenciers | `call-for-papers-responder` |
| Préparation d’un talk | `conference-speaker-coach` |
| Évolution de carrière architecte | `it-architect-career-advisor` |
| Veille technologique | `technology-watch` |
| Gouvernance IA | `ai-governance` |

## Enchaînements utiles

| Objectif | Enchaînement de skills |
| --- | --- |
| Recherche de poste complète | `achievement-extractor`, `cv-optimizer`, `linkedin-profile-optimizer`, `recruiter-perspective-reviewer`, `interview-preparation`, `salary-negotiation` |
| Refonte du profil LinkedIn | `achievement-extractor`, `linkedin-profile-optimizer`, `linkedin-profile-photo-prompt`, `recruiter-perspective-reviewer` |
| Gagner en visibilité experte | `executive-personal-branding`, `technology-watch`, `thought-leadership-generator`, `executive-content-writer` |
| Prise de parole publique | `call-for-papers-responder`, `conference-speaker-coach`, `architecture-storytelling-expert` |
| Approche directe d’une entreprise | `networking-outreach`, `achievement-extractor`, `interview-preparation` |
| Cadrer une pratique interne | `technology-watch`, `ai-governance` |

## Règles de désambiguïsation

- `linkedin-pdf-profile-audit` diagnostique tout le profil et priorise, `linkedin-profile-optimizer` réécrit une section une fois la priorité connue.
- `achievement-extractor` produit la matière, `cv-optimizer` et `linkedin-profile-optimizer` la mettent en forme.
- `thought-leadership-generator` produit les angles, `executive-content-writer` rédige le texte final.
- `call-for-papers-responder` traite la candidature à un événement, `conference-speaker-coach` traite la préparation du talk retenu.
- `executive-personal-branding` définit le positionnement, les autres skills le déclinent sur un support.
- `it-architect-career-advisor` traite la trajectoire, `interview-preparation` et `salary-negotiation` traitent une opportunité identifiée.

## Étudier et lancer une activité, plugin business-team

| Besoin | Agent ou skill |
| --- | --- |
| Faits sur le marché, les concurrents, les prix publics, avec sources | `enqueteur` |
| Vérifier un brainstorm ou une étude faits avec une autre IA | `enqueteur` |
| Prix de vente, marge, seuil de rentabilité, scénarios, sensibilité | `comptable` |
| Tout ce qui peut faire échouer le projet | `avocat-du-diable` |
| Parades, tests, critères d’arrêt, verdict sur un dossier réuni | `stratege` |
| Fiche produit, post, newsletter, page de test de la demande | `redacteur` |
| Dois-je démarrer, renforcer ou abandonner cette activité ? | `etude-opportunite` |
| C’est décidé, préparer prix, fiche produit, posts et risques | `lancement-produit` |

| Objectif | Enchaînement |
| --- | --- |
| De l’idée au lancement | `etude-opportunite`, puis si le verdict le permet et après les tests, `lancement-produit` |

- Un agent sollicité hors de son métier le dit et ne livre que sa partie. Pour une tâche, appeler l’agent ; pour un dossier complet, une skill.
- `etude-opportunite` traite un brainstorm comme une liste d’hypothèses : l’enregistrer dans un fichier et le citer avec `@fichier`. Donner aussi ses critères de décision (budget, temps, revenu visé), sans eux le Stratège ne peut pas trancher pour toi.
- `redacteur` n’invente aucun chiffre : lui donner les résultats de `enqueteur` et le prix du `comptable`.
- `avocat-du-diable` ne propose pas de solution, c’est voulu. Les parades viennent du `stratege`.
- `business-team` ne recoupe pas `career-skills` : `executive-content-writer` rédige un contenu professionnel au ton sobre, `redacteur` une fiche produit ou un post commercial au tutoiement.

## Entretenir les dépôts mister-guiiug, plugin parc-maintenance

| Besoin | Agent ou skill |
| --- | --- |
| Qu’est-ce qui est cassé ou en attente sur le parc, par quoi commencer ? | `parc-triage`, ou l’agent `parc-lead` qui ajoute le plan |
| Pourquoi ce workflow, ce build ou ce déploiement est rouge ? | `ci-failure-diagnostic` |
| Ce site répond-il, fonctionne-t-il, est-il à jour de `main` ? | agent `ci-doctor` |
| Quelles alertes Dependabot ou CodeQL me concernent vraiment ? | `security-alert-triage` |
| Relire une PR avant de la fusionner | `pr-review`, ou l’agent `parc-reviewer` pour une relecture en contexte neuf |
| Monter une dépendance après arbitrage | `dependency-upgrade`, ou l’agent `upgrade-runner` |
| Passer les apps à la nouvelle version du socle | `consumer-migration`, ou l’agent `upgrade-runner` |
| Changer le socle `dev-pwa-config` ou préparer sa release | agent `socle-steward` |
| Quel code répété mériterait de monter dans le socle ? | `promotion-scout` |
| Qu’est-ce qui sépare mes produits d’un niveau professionnel, quels chantiers lancer ? | `product-audit` |
| Mes dépôts respectent-ils les conventions du parc ? | `repo-conformity-audit` |
| Ma documentation affirme-t-elle encore des choses vraies ? | `doc-drift-check` |
| Un même changement sur plus de trois dépôts | `multi-repo-campaign` |
| Mettre à jour tous les dépôts, vider les PR Renovate en attente | `parc-self-healing-mode` |
| Recevoir le point du parc sans rien lancer | `parc-routine` |
| L’outillage vaut-il ce qu’il coûte ? | `parc-report` |
| Une skill, une routine ou la garde ne marche pas, ou le poste est-il prêt ? | `parc-doctor` |
| Stopper une campagne en cours | `multi-repo-campaign`, qui suspend aussitôt et liste les PR ouvertes |

| Objectif | Enchaînement |
| --- | --- |
| Session de maintenance | `parc-lead`, puis `ci-doctor` pour chaque rouge, `security-alert-triage` pour les alertes, `parc-reviewer` pour les PR à fusionner |
| Corriger une alerte | `security-alert-triage`, PR de correction par `dependency-upgrade` ou Renovate, puis `pr-review` |
| Nouvelle version du socle | `socle-steward` prépare la PR de release, tu publies, puis `multi-repo-campaign` mène `consumer-migration` par vagues, `parc-reviewer` relit chaque PR |
| Élever le niveau des produits | `product-audit` propose les chantiers, tu choisis, puis `promotion-scout` et `socle-steward` pour le socle, `multi-repo-campaign` pour plusieurs dépôts |
| Bilan mensuel | `parc-routine` tourne chaque jour, `parc-report` fait le bilan du mois |
| Poste neuf ou routine en échec | `parc-doctor`, puis la skill concernée |
| CI rouge déjà vue ailleurs | `ci-failure-diagnostic` consulte d’abord le journal des diagnostics ; une fois la correction faite, dis-lui si la cause était la bonne |

- Plafond N2 : les agents ouvrent des PR, tu les fusionnes. Publication du socle, application des rulesets et validation des vagues de campagne te reviennent toujours. La garde du plugin bloque ces gestes, même dans ta propre session ; `PARC_MAINTENANCE_GARDE=desactive` la lève.
- `parc-lead` ne peut pas appeler les autres agents, un sous-agent n’en lance pas d’autre : il rend un plan, et la conversation principale appelle `ci-doctor`, `parc-reviewer`, `upgrade-runner` ou `socle-steward` avec les pièces qu’il a listées.
- Un relevé du tableau de bord peut avoir plusieurs heures. Au-delà de douze, les skills revérifient le critique avec `gh` et le disent.
- Pour une PR écrite dans la même conversation, préférer `parc-reviewer` à `pr-review` : la revue n’est indépendante que dans un contexte neuf.
- Les dossiers de campagne vivent sous la racine de l’espace de travail, en `_sujet-<nom>/`, et les rapports de routines hors des dépôts publics.

## Bonnes pratiques

1. Fournir des faits bruts, y compris ce qui n’a pas fonctionné.
2. Indiquer l’audience cible.
3. Préciser le niveau de confidentialité et ce qui est publiable.
4. Demander une version courte et une version détaillée.
5. Relire les chiffres, dates et responsabilités avant publication.
6. Consulter le fichier `references/example-output.md` de la skill pour voir le niveau de détail attendu.
