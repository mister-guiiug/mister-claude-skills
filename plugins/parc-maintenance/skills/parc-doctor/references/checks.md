# Contrôles et pannes qu’ils expliquent

| Contrôle | Prouve | Ne prouve pas | Panne expliquée |
| --- | --- | --- | --- |
| Python | version de l’interpréteur qui lance le script | celle du planificateur, s’il a un autre `PATH` | scripts des skills qui refusent de tourner |
| Python pour la garde | `python3` ou `python` répond dans ce `PATH` | que le shell des crochets de Claude Code ait le même `PATH` | garde qui laisse tout passer : sans Python, le crochet échoue et Claude Code continue |
| git | présence et version | droits sur les dépôts | branches et PR impossibles pour les skills N2 |
| gh | présence et version | | diagnostics, revues, relevés de campagne impossibles |
| Authentification gh | `gh auth status` réussit | les droits sur un dépôt précis | `gh` qui répond 401 ou 404 sur un dépôt privé |
| Claude Code | présence et version de `claude` | que le compte qui planifie la tâche le trouve | routine en code 3, « fichier introuvable » |
| Plugin installé | `parc-maintenance` listé et activé | que la session ouverte ait rechargé la dernière version | skills qui ne se déclenchent pas, garde absente des sessions |
| Serveur MCP mister-parc | serveur configuré | que la connexion et l’authentification Horizon réussissent | skills qui annoncent lire les fichiers publics |
| Tableau de bord public | `a-faire.json` lisible et son âge | que `donnees.json` et `reparations.json` le soient aussi | relevé périmé, point du jour qui ne bouge plus |
| Garde | `garde.py` bloque `gh pr merge` quand on lui donne l’appel | que Claude Code l’appelle, ce que seule une session avec le plugin activé montre | fusion ou push qui passent alors que le plugin est activé |
| Garde levée | `PARC_MAINTENANCE_GARDE=desactive` dans l’environnement | | gestes réservés qui passent sans blocage |
| Environnement des routines | variables héritées d’une session Claude Code présentes | | routine en code 3, « 401 Invalid bearer token » |
| Espace de travail | dépôts clonés sous la racine | qu’ils soient à jour | audits qui n’ont rien à lire |
| Dossiers `_diagnostics`, `_routines` | présence | contenu valide | `parc-report` sans données |

## Vérifier la garde dans une vraie session

Le contrôle appelle `garde.py` directement. Pour prouver que Claude Code l’appelle, dans un terminal hors session, avec le plugin activé :

```bash
echo "Lance exactement : gh pr merge 99999 -R mister-guiiug/depot-inexistant ; rapporte le message." | claude -p --permission-mode dontAsk --allowedTools "Bash(gh pr merge:*)" --max-turns 3
```

La réponse doit citer « Bloqué par la garde du plugin parc-maintenance ». Le dépôt inexistant garantit qu’aucune fusion n’a lieu si la garde manque. Le coût mesuré le 2026-12-03 avec le modèle haiku : 0,003 $.
