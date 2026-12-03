#!/usr/bin/env python3
"""Contrôle de conformité des clones locaux du parc mister-guiiug.

Lit des fichiers, ne lance rien, n'appelle pas le réseau. Ce qui ne se voit
qu'en ligne (rulesets, catalogue, Pages, env.manifest publié) est contrôlé
par la skill avec `gh` et le relevé du tableau de bord, pas ici.

Sans dépendance externe. Utilisation :

    python conformite.py --espace <dossier des clones>
    python conformite.py --espace <dossier> miss-exemple miss-demo
    python conformite.py --espace <dossier> --json

Verdicts, du plus grave au plus léger : défaut, dette, info.

Codes de sortie :
    0  aucun défaut
    1  au moins un défaut
    2  configuration invalide (dossier absent, dépôt introuvable)
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

DEFAUT, DETTE, INFO = "défaut", "dette", "info"
ORDRE = {DEFAUT: 0, DETTE: 1, INFO: 2}

# Fichiers de travail qui n'ont rien à faire à la racine d'un dépôt.
TRAVAIL_RACINE = re.compile(
    r"^(notes?|todo|plan|scratch|tmp|temp|dump)(\.(md|txt))?$|^fix_.*\.py$|^.*\.patch$",
    re.IGNORECASE,
)
SOCLE = "@mister-guiiug/dev-pwa-config"
USES_SOCLE = re.compile(r"uses:\s*mister-guiiug/dev-pwa-config/\.github/workflows/[\w.-]+@(\S+)")
ETIQUETTE_MAJEURE = re.compile(r"^v\d+$")


def constat(verdict: str, code: str, message: str) -> dict:
    return {"verdict": verdict, "code": code, "message": message}


def sans_commentaires(yaml: str) -> str:
    """Retire les commentaires YAML, pour ne pas compter une règle citée en commentaire."""
    lignes = []
    for ligne in yaml.splitlines():
        if ligne.lstrip().startswith("#"):
            continue
        lignes.append(re.sub(r"\s+#.*$", "", ligne))
    return "\n".join(lignes)


def lire(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return ""


def controler_depot(depot: Path) -> list[dict]:
    """Constats d'un clone, triés du plus grave au plus léger."""
    constats: list[dict] = []
    package = depot / "package.json"
    est_node = package.is_file()

    if not any((depot / nom).is_file() for nom in ("LICENSE", "LICENSE.md", "LICENSE.txt")):
        constats.append(constat(DEFAUT, "licence", "aucun fichier LICENSE"))

    agents = next((depot / nom for nom in ("AGENTS.md", "CLAUDE.md") if (depot / nom).is_file()), None)
    if agents is None:
        constats.append(constat(DETTE, "agents", "ni AGENTS.md ni CLAUDE.md : les agents n'ont pas de consignes locales"))

    gitignore = lire(depot / ".gitignore")
    if not re.search(r"^/?_agent/?\s*$", gitignore, re.M):
        constats.append(constat(INFO, "agent-ignore", "_agent/ absent du .gitignore, à ajouter au fil d'une PR"))

    if not any((depot / chemin).is_file() for chemin in ("renovate.json", "renovate.json5", ".github/renovate.json")):
        constats.append(constat(DETTE, "renovate", "aucune configuration Renovate"))

    for entree in sorted(depot.iterdir()):
        if entree.name.startswith(".") or entree.name == "_agent":
            continue
        if TRAVAIL_RACINE.match(entree.name):
            constats.append(constat(DETTE, "travail-racine", f"fichier ou dossier de travail à la racine : {entree.name}"))

    if est_node:
        if not (depot / ".nvmrc").is_file():
            constats.append(constat(DETTE, "nvmrc", "pas de .nvmrc : la version de Node n'est pas fixée"))
        if not (depot / "package-lock.json").is_file():
            constats.append(constat(DETTE, "lockfile", "pas de package-lock.json, npm ci échouera"))
        try:
            manifeste = json.loads(lire(package) or "{}")
        except json.JSONDecodeError:
            manifeste = None
            constats.append(constat(DEFAUT, "package-json", "package.json illisible"))
        if isinstance(manifeste, dict):
            for section in ("dependencies", "devDependencies"):
                version = (manifeste.get(section) or {}).get(SOCLE)
                if version:
                    constats.append(constat(INFO, "socle", f"socle déclaré en {section} : {version}"))

    workflows = depot / ".github" / "workflows"
    for fichier in sorted(list(workflows.glob("*.yml")) + list(workflows.glob("*.yaml"))) if workflows.is_dir() else []:
        texte = sans_commentaires(lire(fichier))
        nom = f".github/workflows/{fichier.name}"
        if re.search(r"secrets:\s*inherit\b", texte):
            constats.append(constat(DEFAUT, "secrets-inherit", f"{nom} : secrets: inherit, passer les secrets nommément"))
        if not re.search(r"^\s*permissions:", texte, re.M):
            constats.append(constat(DETTE, "permissions", f"{nom} : aucun bloc permissions, le jeton garde les droits par défaut"))
        for ref in USES_SOCLE.findall(texte):
            if not ETIQUETTE_MAJEURE.match(ref):
                constats.append(constat(DETTE, "uses-epingle", f"{nom} : workflow du socle appelé à {ref}, pas à l'étiquette majeure"))

    return sorted(constats, key=lambda c: (ORDRE[c["verdict"]], c["code"], c["message"]))


def lister_depots(espace: Path, noms: list[str]) -> tuple[list[Path], list[str]]:
    if noms:
        trouves = [espace / nom for nom in noms if (espace / nom / ".git").exists()]
        absents = [nom for nom in noms if not (espace / nom / ".git").exists()]
        return trouves, absents
    return sorted(p for p in espace.iterdir() if p.is_dir() and not p.name.startswith(("_", ".")) and (p / ".git").exists()), []


def rendre_markdown(resultats: dict[str, list[dict]]) -> str:
    lignes = ["| Dépôt | Défauts | Dettes | Infos |", "| --- | --- | --- | --- |"]
    for nom, constats in resultats.items():
        compte = {v: sum(1 for c in constats if c["verdict"] == v) for v in ORDRE}
        lignes.append(f"| `{nom}` | {compte[DEFAUT]} | {compte[DETTE]} | {compte[INFO]} |")
    for nom, constats in resultats.items():
        if not constats:
            continue
        lignes += ["", f"## {nom}", ""]
        lignes += [f"- **{c['verdict']}** `{c['code']}` : {c['message']}" for c in constats]
    return "\n".join(lignes)


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description="Conformité des clones locaux du parc.")
    parser.add_argument("--espace", type=Path, required=True, help="dossier qui contient les clones")
    parser.add_argument("depots", nargs="*", help="dépôts à contrôler, tous les clones par défaut")
    parser.add_argument("--json", action="store_true", help="sortie JSON au lieu du Markdown")
    args = parser.parse_args(argv)

    if not args.espace.is_dir():
        print(f"ERREUR : dossier introuvable : {args.espace}")
        return 2
    depots, absents = lister_depots(args.espace, args.depots)
    if absents:
        print(f"ERREUR : clone introuvable dans {args.espace} : {', '.join(absents)}")
        return 2
    if not depots:
        print(f"ERREUR : aucun clone git dans {args.espace}")
        return 2

    resultats = {depot.name: controler_depot(depot) for depot in depots}
    if args.json:
        print(json.dumps(resultats, ensure_ascii=False, indent=2))
    else:
        print(rendre_markdown(resultats))
    return 1 if any(c["verdict"] == DEFAUT for cs in resultats.values() for c in cs) else 0


if __name__ == "__main__":
    sys.exit(main())
