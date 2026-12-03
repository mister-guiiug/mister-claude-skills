# Exemple de sortie, santé de l’outillage

> Exemple fictif. Le poste, les versions et les dates sont inventés pour montrer la forme attendue.

**Verdict** : prêt en mode dégradé. La routine planifiée échouait parce que la tâche Windows ne trouve pas `claude` ; le reste tourne, sans le serveur MCP.

| Contrôle | Statut | Constat | Remède |
| --- | --- | --- | --- |
| Claude Code | BLOQUANT | commande `claude` absente du PATH | les routines en ont besoin ; sinon donner son chemin à run_routine.py --claude |
| Serveur MCP mister-parc | ATTENTION | non configuré | les skills liront les fichiers publics |
| Python | OK | 3.13.2 | |
| Python pour la garde | OK | `python` répond | |
| Authentification gh | OK | connecté | |
| Tableau de bord public | OK | relevé généré le 2026-11-14T06:12, il y a 4 h | |
| Garde | OK | bloque `gh pr merge` | |

**Le symptôme** : la routine `triage-quotidien` sortait en code 3 avec « Le fichier spécifié est introuvable ». Le contrôle Claude Code l’explique : le contrôle a été lancé avec le `PATH` de la tâche planifiée.

**À faire**

1. Donner le chemin complet à la tâche planifiée : `--claude "C:\Users\exemple\AppData\Roaming\npm\claude.cmd"`.
2. Facultatif, pour des relevés plus riches : `claude mcp add --transport http mister-parc https://mister-parc-mcp.fastmcp.app/mcp`.

**Non vérifié** : la connexion au serveur MCP une fois ajouté, et l’appel de la garde par une vraie session.
