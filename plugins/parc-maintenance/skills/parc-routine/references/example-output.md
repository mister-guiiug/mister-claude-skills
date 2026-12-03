# Exemple de sortie, fictif

Exemple fictif : les chiffres, les durées et les chemins sont inventés pour montrer le format.

---

## Routine

`triage-quotidien` (skill `parc-triage`), les jours ouvrés à 8 h 30, plafond 1 $.

## Essai du 2026-12-03

| Champ | Valeur |
| --- | --- |
| Code de sortie | 1, ALERTE |
| Ligne de tête | `ALERTE : 2 sujets critiques ou attention` |
| Coût | 0,34 $ |
| Durée | 96 s |
| Rapport | `E:\Src\GithubMisterGuiiuG\_routines\2026-12-03-triage-quotidien.md` |

Le rapport dit avoir lu les fichiers publics du tableau de bord : le serveur MCP n’était pas connecté pour la tâche planifiée.

## Planification

```powershell
schtasks /Create /TN "parc-triage-quotidien" /SC WEEKLY /D MON,TUE,WED,THU,FRI /ST 08:30 /TR "python E:\Src\GithubMisterGuiiuG\mister-claude-skills\plugins\parc-maintenance\skills\parc-routine\scripts\run_routine.py --routine triage-quotidien --sortie E:\Src\GithubMisterGuiiuG\_routines --budget 1"
```

## Non vérifié

- Le passage planifié lui-même : à lire demain dans le journal.
