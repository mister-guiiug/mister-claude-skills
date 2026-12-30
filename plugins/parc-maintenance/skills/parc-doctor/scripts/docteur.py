#!/usr/bin/env python3
"""Contrôle de santé de l'outillage parc-maintenance, sans rien changer.

Vérifie ce dont les skills, les agents, la garde et les routines du plugin
ont besoin sur ce poste : Python, git, gh et son authentification, Claude
Code, le plugin installé et sa version, le serveur MCP mister-parc, les
fichiers publics du tableau de bord, la garde, les variables d'environnement
qui font échouer une routine, les dossiers de l'espace de travail.

Ne s'authentifie pas, n'installe rien, ne change aucun réglage, n'affiche
aucun secret : seulement des codes de retour, des versions et des noms de
variables.

Sans dépendance externe. Utilisation :

    python docteur.py
    python docteur.py --espace E:/Src/GithubMisterGuiiuG --json
    python docteur.py --hors-ligne

Codes de sortie :
    0  tout est prêt
    1  au moins une ATTENTION : ça marche, en mode dégradé
    2  au moins un BLOQUANT : une partie de l'outillage ne marchera pas
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

OK, INFO, ATTENTION, BLOQUANT = "OK", "INFO", "ATTENTION", "BLOQUANT"
GRAVITE = {OK: 0, INFO: 0, ATTENTION: 1, BLOQUANT: 2}
TABLEAU = "https://mister-guiiug.github.io/parc-dashboard/a-faire.json"
GARDE = Path(__file__).resolve().parents[3] / "hooks" / "garde.py"
PLUGIN = "parc-maintenance"
VARIABLES_HERITEES = ("ANTHROPIC_AUTH_TOKEN", "ANTHROPIC_BASE_URL")


def executer(commande: list[str], entree: str | None = None, delai: int = 30) -> tuple[int, str]:
    """Code de retour et sortie standard ; 127 si la commande ne se lance pas."""
    try:
        r = subprocess.run(commande, input=entree, capture_output=True, text=True, encoding="utf-8",
                           errors="replace", timeout=delai)
    except (OSError, subprocess.TimeoutExpired):
        return 127, ""
    return r.returncode, r.stdout


def trouver(nom: str) -> str | None:
    return shutil.which(nom)


def lire_url(url: str, delai: int = 15) -> bytes:
    with urllib.request.urlopen(url, timeout=delai) as reponse:  # noqa: S310, URL fixe en https
        return reponse.read()


def controle(nom: str, statut: str, constat: str, remede: str = "") -> dict:
    return {"controle": nom, "statut": statut, "constat": constat, "remede": remede}


def version(commande: str) -> str:
    code, sortie = executer([commande, "--version"])
    return sortie.strip().splitlines()[0] if code == 0 and sortie.strip() else "version illisible"


def controler_python() -> list[dict]:
    v = sys.version_info
    resultats = [controle("Python", OK if v >= (3, 10) else BLOQUANT, f"{v.major}.{v.minor}.{v.micro}",
                          "" if v >= (3, 10) else "installer Python 3.10 ou plus")]
    # La garde se lance par python3, sinon python : il faut l'un des deux dans le PATH du shell des crochets.
    lanceur = next((n for n in ("python3", "python") if trouver(n) and executer([trouver(n), "-c", ""])[0] == 0), None)
    resultats.append(controle(
        "Python pour la garde", OK if lanceur else BLOQUANT,
        f"`{lanceur}` répond" if lanceur else "ni `python3` ni `python` ne répondent",
        "" if lanceur else "sans Python, la garde laisse tout passer : mettre Python dans le PATH"))
    return resultats


def controler_git_gh() -> list[dict]:
    resultats = []
    git = trouver("git")
    resultats.append(controle("git", OK if git else BLOQUANT, version(git) if git else "absent",
                              "" if git else "installer git"))
    gh = trouver("gh")
    if not gh:
        return resultats + [controle("gh", BLOQUANT, "absent", "installer GitHub CLI : diagnostics, revues et relevés en dépendent")]
    resultats.append(controle("gh", OK, version(gh)))
    code, _ = executer([gh, "auth", "status"])
    resultats.append(controle("Authentification gh", OK if code == 0 else BLOQUANT,
                              "connecté" if code == 0 else "non connecté, ou jeton expiré",
                              "" if code == 0 else "lancer toi-même `gh auth login`"))
    return resultats


def controler_claude() -> list[dict]:
    claude = trouver("claude")
    if not claude:
        return [controle("Claude Code", BLOQUANT, "commande `claude` absente du PATH",
                         "les routines en ont besoin ; sinon donner son chemin à run_routine.py --claude")]
    resultats = [controle("Claude Code", OK, version(claude))]
    code, sortie = executer([claude, "plugin", "list", "--json"])
    try:
        plugins = json.loads(sortie) if code == 0 else None
    except json.JSONDecodeError:
        plugins = None
    if not isinstance(plugins, list):
        resultats.append(controle("Plugin installé", INFO, "liste des plugins illisible", "vérifier avec `/plugin`"))
    else:
        trouves = [p for p in plugins if isinstance(p, dict) and str(p.get("id", "")).split("@")[0] == PLUGIN]
        actifs = [p for p in trouves if p.get("enabled")]
        if actifs:
            resultats.append(controle("Plugin installé", OK, ", ".join(f"{p['id']} {p.get('version', '?')}" for p in actifs)))
        elif trouves:
            resultats.append(controle("Plugin installé", ATTENTION, f"{trouves[0]['id']} installé mais désactivé",
                                      "l’activer avec `/plugin`, sinon ni skills ni garde dans les sessions"))
        else:
            resultats.append(controle("Plugin installé", ATTENTION, "non installé ici",
                                      "`/plugin install parc-maintenance@mister-guiiug`, ou `--plugin-dir` pour les routines"))
    code, _ = executer([claude, "mcp", "get", "mister-parc"])
    resultats.append(controle(
        "Serveur MCP mister-parc", OK if code == 0 else ATTENTION,
        "configuré (connexion non testée)" if code == 0 else "non configuré",
        "" if code == 0 else "les skills liront les fichiers publics ; pour le brancher : "
        "`claude mcp add --transport http mister-parc https://mister-parc-mcp.fastmcp.app/mcp`"))
    return resultats


def controler_tableau(maintenant: datetime) -> list[dict]:
    try:
        donnees = json.loads(lire_url(TABLEAU))
        genere = datetime.fromisoformat(str(donnees["genere"]).replace("Z", "+00:00"))
    except Exception as erreur:  # noqa: BLE001, toute panne réseau ou de forme se rapporte de la même façon
        return [controle("Tableau de bord public", ATTENTION, f"`a-faire.json` illisible ({type(erreur).__name__})",
                         "sans lui ni serveur MCP, parc-triage et les routines n’ont pas de relevé")]
    if genere.tzinfo is None:
        genere = genere.replace(tzinfo=timezone.utc)
    age = (maintenant - genere).total_seconds() / 3600
    frais = age <= 24
    return [controle("Tableau de bord public", OK if frais else ATTENTION,
                     f"relevé généré le {genere.isoformat()[:16]}, il y a {age:.0f} h",
                     "" if frais else "relevé de plus de 24 h : le workflow du tableau de bord ne tourne peut-être plus")]


def controler_garde() -> list[dict]:
    if not GARDE.is_file():
        return [controle("Garde", INFO, "skill copiée hors du plugin : garde non trouvée à côté",
                         "la garde vit dans `hooks/garde.py` du plugin")]
    appel = json.dumps({"tool_name": "Bash", "tool_input": {"command": "gh release create v1"}})
    env_sans_levee = {k: v for k, v in os.environ.items() if k != "PARC_MAINTENANCE_GARDE"}
    try:
        r = subprocess.run([sys.executable, str(GARDE)], input=appel.encode("utf-8"), capture_output=True,
                           timeout=15, env=env_sans_levee)
        code = r.returncode
    except (OSError, subprocess.TimeoutExpired):
        code = 127
    resultats = [controle("Garde", OK if code == 2 else BLOQUANT,
                          "bloque `gh release create`" if code == 2 else f"ne bloque pas `gh release create` (code {code})",
                          "" if code == 2 else "relancer `python hooks/test_garde.py` et lire l’échec")]
    if os.environ.get("PARC_MAINTENANCE_GARDE", "").lower() == "desactive":
        resultats.append(controle("Garde levée", ATTENTION, "PARC_MAINTENANCE_GARDE=desactive dans cet environnement",
                                  "la retirer dès que les gestes réservés sont faits"))
    return resultats


def controler_environnement() -> list[dict]:
    heritees = [v for v in VARIABLES_HERITEES if os.environ.get(v)]
    if heritees and os.environ.get("CLAUDECODE"):
        return [controle("Environnement des routines", ATTENTION,
                         f"lancé depuis une session Claude Code, avec {', '.join(heritees)}",
                         "une routine lancée d’ici échoue en 401 : la lancer du planificateur ou d’un terminal, "
                         "ou retirer ces variables (`env -u`)")]
    if os.environ.get("ANTHROPIC_API_KEY"):
        return [controle("Environnement des routines", INFO, "ANTHROPIC_API_KEY définie",
                         "les routines seront facturées sur cette clé d’API, pas sur l’abonnement")]
    return [controle("Environnement des routines", OK, "aucune variable héritée gênante")]


def controler_espace(espace: Path | None) -> list[dict]:
    if espace is None:
        return []
    if not espace.is_dir():
        return [controle("Espace de travail", BLOQUANT, f"{espace} introuvable", "donner la racine des dépôts avec --espace")]
    depots = sum(1 for p in espace.iterdir() if (p / ".git").exists())
    resultats = [controle("Espace de travail", OK if depots else ATTENTION, f"{depots} dépôts git sous {espace}",
                          "" if depots else "aucun dépôt cloné : audit de conformité et dérive de doc n’auront rien à lire")]
    for dossier, usage in (("_diagnostics", "journal des diagnostics"), ("_routines", "rapports et journal des routines")):
        present = (espace / dossier).is_dir()
        resultats.append(controle(f"Dossier {dossier}", OK if present else INFO,
                                  "présent" if present else "absent", "" if present else f"créé au premier usage : {usage}"))
    return resultats


def diagnostiquer(espace: Path | None, hors_ligne: bool, maintenant: datetime) -> list[dict]:
    resultats = controler_python() + controler_git_gh() + controler_claude()
    if not hors_ligne:
        resultats += controler_tableau(maintenant)
    return resultats + controler_garde() + controler_environnement() + controler_espace(espace)


def rendre(resultats: list[dict]) -> str:
    pire = max((GRAVITE[r["statut"]] for r in resultats), default=0)
    tete = {0: "Prêt", 1: "Prêt en mode dégradé", 2: "Pas prêt"}[pire]
    lignes = [f"# Santé de l’outillage parc-maintenance : {tete}", "", "| Contrôle | Statut | Constat | Remède |", "| --- | --- | --- | --- |"]
    ordre = sorted(resultats, key=lambda r: -GRAVITE[r["statut"]])
    lignes += [f"| {r['controle']} | {r['statut']} | {r['constat']} | {r['remede']} |" for r in ordre]
    return "\n".join(lignes)


def main(argv: list[str] | None = None) -> int:
    for flux in (sys.stdout, sys.stderr):
        if hasattr(flux, "reconfigure"):
            flux.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description="Santé de l'outillage parc-maintenance, sans rien changer.")
    parser.add_argument("--espace", type=Path, help="racine de l'espace de travail des dépôts")
    parser.add_argument("--hors-ligne", action="store_true", help="ne pas lire le tableau de bord public")
    parser.add_argument("--json", action="store_true", help="sortie JSON")
    args = parser.parse_args(argv)
    resultats = diagnostiquer(args.espace, args.hors_ligne, datetime.now(timezone.utc))
    print(json.dumps(resultats, ensure_ascii=False, indent=2) if args.json else rendre(resultats))
    return max((GRAVITE[r["statut"]] for r in resultats), default=0)


if __name__ == "__main__":
    sys.exit(main())
