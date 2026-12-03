#!/usr/bin/env python3
"""Routines planifiées du parc mister-guiiug.

Lance une skill du plugin parc-maintenance sans interaction, avec Claude Code
en mode non interactif, enregistre le rapport daté, ajoute une ligne au
journal des routines, et signale une alerte par son code de sortie, pour le
planificateur de tâches ou la CI.

L'agent ne peut que lire : mode de permission `dontAsk`, outils limités à la
lecture, aux outils du serveur MCP `mister-parc`, aux fichiers publics du
tableau de bord et à quelques commandes `gh` de lecture. C'est ce script,
pas l'agent, qui écrit le rapport et le journal.

Sans dépendance externe. Utilisation :

    python run_routine.py --lister
    python run_routine.py --routine triage-quotidien --sortie D:/parc/rapports
    python run_routine.py --routine ci-rouges --sortie ... --plugin-dir <dossier du plugin> --budget 1.5
    python run_routine.py --routine ci-rouges --sortie ... --afficher-commande

Codes de sortie :
    0  RAS
    1  ALERTE
    2  configuration invalide (routine inconnue, dossier, plugin)
    3  échec de Claude Code ; un fichier .erreur.txt garde sa sortie
    4  réponse sans ligne ALERTE ou RAS en tête ; le rapport est enregistré à vérifier
"""

from __future__ import annotations

import argparse
import json
import re
import shlex
import shutil
import subprocess
import sys
import time
from datetime import date, datetime, timezone
from pathlib import Path

ROUTINES = Path(__file__).resolve().parent.parent / "references" / "routines.json"
JOURNAL = "journal-routines.jsonl"
OUTILS_PERMIS = [
    "Read", "Glob", "Grep", "Skill",
    "WebFetch(domain:mister-guiiug.github.io)",
    "mcp__mister-parc",
    "Bash(gh run list:*)", "Bash(gh run view:*)",
    "Bash(gh pr list:*)", "Bash(gh pr view:*)", "Bash(gh pr diff:*)", "Bash(gh pr checks:*)",
]
OUTILS_INTERDITS = ["Write", "Edit", "NotebookEdit", "Agent", "WebSearch"]
LIGNE_ALERTE = re.compile(r"^ALERTE\s*:", re.IGNORECASE)
LIGNE_RAS = re.compile(r"^RAS\s*:", re.IGNORECASE)
CHAMPS = ("nom", "skill", "description", "demande", "alerte", "ras", "max_tours")


class Configuration(Exception):
    """Configuration invalide : le message dit quoi corriger."""


def charger_routines(fichier: Path) -> dict[str, dict]:
    try:
        liste = json.loads(fichier.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as erreur:
        raise Configuration(f"routines illisibles dans {fichier} : {erreur}") from erreur
    routines = {}
    for routine in liste:
        manquants = [c for c in CHAMPS if c not in routine]
        if manquants:
            raise Configuration(f"routine {routine.get('nom', '?')} : champs manquants {', '.join(manquants)}")
        routines[routine["nom"]] = routine
    return routines


def construire_demande(routine: dict, jour: date) -> str:
    return f"""Utilise la skill {routine['skill']} du plugin parc-maintenance, en exécution planifiée.

{routine['demande']}

Date de référence : {jour.isoformat()}
Personne ne peut répondre à une question : travaille avec des hypothèses explicites et dis-les. Ne crée et ne modifie aucun fichier, ne lance aucune commande qui écrit.
Si le serveur MCP mister-parc n'est pas disponible, lis les fichiers publics du tableau de bord sur https://mister-guiiug.github.io/parc-dashboard/ avec WebFetch, et dis-le.
Commence ta réponse par une seule ligne, « {routine['alerte']} » ou « {routine['ras']} », puis une ligne vide et le rapport complet."""


def resoudre(claude: str) -> list[str]:
    """Commande Claude Code découpée, exécutable résolu dans le PATH.

    Sous Windows, `claude` installé par npm est un `claude.cmd` que subprocess
    ne trouve pas sans shell : `shutil.which` applique PATHEXT.
    """
    morceaux = shlex.split(claude, posix=True)
    if morceaux and not Path(morceaux[0]).parent.parts:
        morceaux[0] = shutil.which(morceaux[0]) or morceaux[0]
    return morceaux


def construire_commande(args: argparse.Namespace, routine: dict) -> list[str]:
    """La demande n'est pas dans la commande : elle passe par l'entrée standard de `claude -p`,
    ce qui évite qu'un shim `.cmd` la coupe à la première fin de ligne."""
    commande = resoudre(args.claude) + [
        "-p",
        "--output-format", "json",
        "--permission-mode", "dontAsk",
        "--no-session-persistence",
        "--max-turns", str(args.max_tours or routine["max_tours"]),
    ]
    if args.plugin_dir:
        commande += ["--plugin-dir", str(args.plugin_dir)]
    if args.modele:
        commande += ["--model", args.modele]
    if args.budget:
        commande += ["--max-budget-usd", str(args.budget)]
    # Listes en dernier : chaque option prend les valeurs qui la suivent.
    return commande + ["--disallowedTools", *OUTILS_INTERDITS, "--allowedTools", *OUTILS_PERMIS]


def lire_sortie(stdout: str) -> tuple[str, float | None, bool]:
    """Texte de la réponse, coût en dollars et drapeau d'erreur, depuis la sortie JSON ou texte."""
    try:
        donnees = json.loads(stdout)
    except json.JSONDecodeError:
        return stdout, None, False
    if not isinstance(donnees, dict):
        return stdout, None, False
    cout = donnees.get("total_cost_usd")
    return str(donnees.get("result") or ""), cout if isinstance(cout, (int, float)) else None, bool(donnees.get("is_error"))


def premiere_ligne(texte: str) -> str:
    return next((ligne.strip() for ligne in texte.splitlines() if ligne.strip()), "")


def journaliser(sortie: Path, entree: dict) -> None:
    with (sortie / JOURNAL).open("a", encoding="utf-8", newline="\n") as journal:
        journal.write(json.dumps(entree, ensure_ascii=False) + "\n")


def main(argv: list[str] | None = None) -> int:
    for flux in (sys.stdout, sys.stderr):
        if hasattr(flux, "reconfigure"):
            flux.reconfigure(encoding="utf-8", errors="replace")

    parser = argparse.ArgumentParser(description="Routines planifiées du parc.")
    parser.add_argument("--routine", help="nom de la routine, voir --lister")
    parser.add_argument("--lister", action="store_true", help="liste les routines et s'arrête")
    parser.add_argument("--sortie", type=Path, help="dossier des rapports datés et du journal")
    parser.add_argument("--routines", type=Path, default=ROUTINES, help="fichier des routines, celui de la skill par défaut")
    parser.add_argument("--plugin-dir", type=Path, help="dossier du plugin parc-maintenance, s'il n'est pas installé")
    parser.add_argument("--claude", default="claude", help="commande Claude Code, « claude » par défaut")
    parser.add_argument("--modele", help="modèle, par défaut celui de la configuration")
    parser.add_argument("--budget", type=float, help="plafond de dépense estimée par passage, en dollars")
    parser.add_argument("--max-tours", type=int, help="nombre maximal de tours, celui de la routine par défaut")
    parser.add_argument("--delai", type=int, default=1800, help="délai maximal d'exécution, en secondes")
    parser.add_argument("--date", type=date.fromisoformat, help="date de référence, AAAA-MM-JJ")
    parser.add_argument("--afficher-commande", action="store_true", help="affiche la commande sans la lancer")
    args = parser.parse_args(argv)

    try:
        routines = charger_routines(args.routines)
        if args.lister:
            for routine in routines.values():
                print(f"{routine['nom']} ({routine['skill']}) : {routine['description']}")
            return 0
        if not args.routine or args.routine not in routines:
            raise Configuration(f"routine inconnue : {args.routine} ; connues : {', '.join(routines)}")
        if not args.sortie:
            raise Configuration("--sortie est obligatoire")
        if args.plugin_dir and not (args.plugin_dir / ".claude-plugin" / "plugin.json").is_file():
            raise Configuration(f"{args.plugin_dir} n'est pas un dossier de plugin")
        if args.budget is not None and args.budget <= 0:
            raise Configuration("--budget doit être positif")
    except Configuration as erreur:
        print(f"ERREUR : {erreur}")
        return 2

    routine = routines[args.routine]
    jour = args.date or date.today()
    demande = construire_demande(routine, jour)
    commande = construire_commande(args, routine)
    if args.afficher_commande:
        print(shlex.join(commande))
        print("\n--- demande, passée sur l'entrée standard ---\n" + demande)
        return 0

    args.sortie.mkdir(parents=True, exist_ok=True)
    base = f"{jour.isoformat()}-{routine['nom']}"
    rapport = args.sortie / f"{base}.md"
    entree = {
        "date": jour.isoformat(),
        "horodatage": datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
        "routine": routine["nom"],
        "skill": routine["skill"],
    }
    debut = time.monotonic()
    try:
        resultat = subprocess.run(
            commande, input=demande, capture_output=True, text=True, encoding="utf-8", errors="replace",
            timeout=args.delai,
        )
    except (OSError, subprocess.TimeoutExpired) as erreur:
        echec = args.sortie / f"{base}.erreur.txt"
        echec.write_text(f"Échec du lancement de Claude Code : {erreur}\n", encoding="utf-8")
        journaliser(args.sortie, entree | {"code": 3, "tete": None, "cout_usd": None,
                                           "duree_s": round(time.monotonic() - debut, 1), "rapport": echec.name})
        print(f"ERREUR : Claude Code n'a pas pu tourner, voir {echec}")
        return 3

    duree = round(time.monotonic() - debut, 1)
    texte, cout, en_erreur = lire_sortie(resultat.stdout)
    if resultat.returncode != 0 or en_erreur or not texte.strip():
        echec = args.sortie / f"{base}.erreur.txt"
        echec.write_text(
            f"Code de sortie : {resultat.returncode}\n\n--- sortie ---\n{resultat.stdout}\n--- erreurs ---\n{resultat.stderr}\n",
            encoding="utf-8",
        )
        journaliser(args.sortie, entree | {"code": 3, "tete": None, "cout_usd": cout, "duree_s": duree, "rapport": echec.name})
        print(f"ERREUR : Claude Code a échoué (code {resultat.returncode}), voir {echec}")
        return 3

    rapport.write_text(texte if texte.endswith("\n") else texte + "\n", encoding="utf-8", newline="\n")
    tete = premiere_ligne(texte)
    code = 1 if LIGNE_ALERTE.match(tete) else 0 if LIGNE_RAS.match(tete) else 4
    journaliser(args.sortie, entree | {"code": code, "tete": tete if code != 4 else None, "cout_usd": cout,
                                       "duree_s": duree, "rapport": rapport.name})
    if code == 4:
        print(f"À VÉRIFIER : réponse sans ligne ALERTE ou RAS en tête ; rapport : {rapport}")
    else:
        print(f"{tete} ; rapport : {rapport}")
    return code


if __name__ == "__main__":
    sys.exit(main())
