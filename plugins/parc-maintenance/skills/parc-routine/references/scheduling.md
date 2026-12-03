# Planifier une routine

Dans les exemples, `<script>` est le chemin de `scripts/run_routine.py` dans la copie locale du dépôt `mister-claude-skills`, et `<plugin>` celui de `plugins/parc-maintenance`. Si le plugin est installé par `/plugin install`, `--plugin-dir` est inutile.

## Planificateur de tâches Windows

```powershell
schtasks /Create /TN "parc-triage-quotidien" /SC WEEKLY /D MON,TUE,WED,THU,FRI /ST 08:30 /TR "python <script> --routine triage-quotidien --sortie E:\Src\GithubMisterGuiiuG\_routines --budget 1"
```

La tâche tourne sous le compte de l’utilisateur, avec sa connexion Claude Code et `gh`. Le serveur MCP `mister-parc` est disponible s’il a été ajouté avec `claude mcp add`.

## cron, macOS ou Linux

```text
30 8 * * 1-5  python3 <script> --routine triage-quotidien --sortie ~/parc/_routines --budget 1
```

## GitHub Actions

Le modèle `templates/github-actions-routine.yml` se place dans un dépôt du compte (par exemple un dépôt d’outillage), avec le secret `ANTHROPIC_API_KEY`. Points à savoir :

- Le serveur MCP `mister-parc` n’y est pas connecté (authentification interactive de Horizon) : la routine lit les fichiers publics du tableau de bord, et le dit dans son rapport.
- Le jeton `github.token` suffit pour lire les runs et les PR des dépôts publics.
- Le planificateur de GitHub ne garantit pas l’heure : le tableau de bord a mesuré des écarts de plusieurs heures entre deux passages planifiés.
- Une ALERTE ne fait pas échouer le job, elle le signale par un avertissement ; un code 2, 3 ou 4 le fait échouer.

## Coût

| Routine | Tours maximum | Plafond conseillé pour commencer |
| --- | --- | --- |
| `triage-quotidien` | 30 | 1 $ |
| `alertes-securite` | 40 | 1 $ |
| `ci-rouges` | 60 | 2 $ |
| `prs-en-attente` | 80 | 3 $ |

Ce sont des plafonds, pas des estimations : lire le coût réel dans `journal-routines.jsonl` après quelques passages, et ajuster. `parc-report` les additionne. Seule mesure à ce jour : un passage de `triage-quotidien` le 2026-12-03, 0,42 $ et 135 s, sans le serveur MCP.

## Pannes connues

Avant de chercher plus loin, lancer `parc-doctor` dans le même contexte que la routine (même compte, même `PATH`) : il reconnaît les deux pannes ci-dessous.

- **Code 3, « 401 Invalid bearer token »** dans le `.erreur.txt` : la routine a été lancée depuis une session Claude Code, dont elle hérite les variables `ANTHROPIC_AUTH_TOKEN` et `ANTHROPIC_BASE_URL`. Lancée depuis un terminal ou le planificateur, elle utilise la connexion de `claude` et ce problème disparaît. Pour un essai depuis une session : `env -u ANTHROPIC_AUTH_TOKEN -u ANTHROPIC_BASE_URL python run_routine.py ...`.
- **Code 3, « Le fichier spécifié est introuvable »** sous Windows : `claude` n’est pas dans le `PATH` du compte qui lance la tâche. Donner le chemin complet avec `--claude`.

## Journal

Chaque passage ajoute une ligne à `journal-routines.jsonl` du dossier de sortie : `date`, `horodatage`, `routine`, `skill`, `code`, `tete`, `cout_usd`, `duree_s`, `rapport`. Ne pas le modifier à la main : `parc-report` le lit.
