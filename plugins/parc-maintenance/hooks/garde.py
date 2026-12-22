#!/usr/bin/env python3
"""Garde du plugin parc-maintenance : bloque les gestes réservés au propriétaire.

Crochet PreToolUse sur l'outil Bash. Lit l'appel en JSON sur l'entrée
standard et refuse, par le code de sortie 2 et une raison sur la sortie
d'erreur, les commandes qui dépassent le niveau N2 : fusionner ou approuver
une PR, pousser en force ou sur la branche principale, publier, toucher aux
règles, secrets, variables ou réglages d'un dépôt, écrire par l'API GitHub,
lancer un workflow.

C'est un garde-fou contre l'erreur, pas un bac à sable : une commande
déguisée peut lui échapper. Il s'applique à toute session où le plugin est
activé. Pour une session où le propriétaire veut faire ces gestes lui-même
par Claude Code : PARC_MAINTENANCE_GARDE=desactive.

Sans dépendance externe. En cas de doute sur l'entrée, il laisse passer.
"""

from __future__ import annotations

import json
import os
import re
import shlex
import subprocess
import sys

BRANCHES_PROTEGEES = {"main", "master"}
SEPARATEURS = re.compile(r"&&|\|\||[;|&\n]")
AFFECTATION = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*=")
PREFIXES = {"sudo", "env", "command", "exec", "time", "nohup"}
COQUILLES = {"bash", "sh", "zsh", "pwsh", "powershell"}
PUSH_INTERDITS = {"--force", "-f", "--force-with-lease", "--force-if-includes", "--delete", "-d",
                  "--tags", "--mirror", "--all", "--prune"}
PUSH_AVEC_VALEUR = {"-o", "--push-option", "--repo", "--receive-pack", "--exec"}
API_CHAMPS = {"-f", "-F", "--field", "--raw-field", "--input"}
GH_INTERDITS = {
    ("pr", "merge"): "fusionner une PR",
    ("release", "create"): "publier une release",
    ("release", "delete"): "supprimer une release",
    ("secret", "set"): "modifier un secret",
    ("secret", "delete"): "supprimer un secret",
    ("secret", "remove"): "supprimer un secret",
    ("variable", "set"): "modifier une variable",
    ("variable", "delete"): "supprimer une variable",
    ("repo", "delete"): "supprimer un dépôt",
    ("repo", "archive"): "archiver un dépôt",
    ("repo", "edit"): "modifier les réglages d’un dépôt",
    ("ruleset", "create"): "créer une règle de branche",
    ("workflow", "run"): "lancer un workflow",
    ("workflow", "enable"): "activer un workflow",
    ("workflow", "disable"): "désactiver un workflow",
}


def jetons_et_operateurs(commande: str) -> list[str]:
    """Jetons de la ligne, opérateurs du shell à part, guillemets respectés."""
    lexeur = shlex.shlex(commande, posix=True, punctuation_chars="();<>|&\n")
    lexeur.whitespace = " \t\r"
    lexeur.whitespace_split = True
    try:
        return list(lexeur)
    except ValueError:
        return [j for morceau in SEPARATEURS.split(commande) for j in (morceau.split() + [";"])]


def decouper(commande: str) -> list[list[str]]:
    """Commandes simples d'une ligne de shell, en jetons. Approximatif par nature."""
    morceaux, courant = [], []
    for jeton in jetons_et_operateurs(commande):
        if jeton and set(jeton) <= set(";|&\n()"):
            morceaux.append(courant)
            courant = []
        else:
            courant.append(jeton)
    morceaux.append(courant)
    segments = []
    for jetons in morceaux:
        while jetons and (AFFECTATION.match(jetons[0]) or jetons[0] in PREFIXES):
            jetons.pop(0)
        if not jetons:
            continue
        nom = os.path.basename(jetons[0]).lower().removesuffix(".exe")
        if nom in COQUILLES and "-c" in jetons[1:-1]:
            segments.extend(decouper(jetons[jetons.index("-c") + 1]))
            continue
        segments.append([nom] + jetons[1:])
    return segments


def branche_courante(dossier: str | None) -> str | None:
    try:
        sortie = subprocess.run(["git", "symbolic-ref", "--short", "-q", "HEAD"], cwd=dossier or None,
                                capture_output=True, text=True, timeout=5)
    except (OSError, subprocess.SubprocessError):
        return None
    return sortie.stdout.strip() if sortie.returncode == 0 else None


def verifier_push(args: list[str], dossier: str | None) -> str | None:
    positionnels, i = [], 0
    while i < len(args):
        a = args[i]
        if a in PUSH_INTERDITS or a.split("=")[0] in PUSH_INTERDITS:
            return f"`git push {a}` : pousser en force, supprimer ou pousser des étiquettes est réservé au propriétaire"
        if a in PUSH_AVEC_VALEUR:
            i += 2
            continue
        if not a.startswith("-"):
            positionnels.append(a)
        i += 1
    for ref in positionnels[1:]:
        if ref.startswith("+"):
            return f"`git push {ref}` : le « + » force la mise à jour"
        if ref.startswith(":"):
            return f"`git push {ref}` : supprime une branche distante"
        cible = ref.split(":")[-1].removeprefix("refs/heads/")
        if cible in BRANCHES_PROTEGEES or cible == "HEAD" and branche_courante(dossier) in BRANCHES_PROTEGEES:
            return f"`git push` vers `{cible}` : on passe par une branche et une PR"
    if len(positionnels) <= 1 and branche_courante(dossier) in BRANCHES_PROTEGEES:
        return "`git push` depuis la branche principale : on passe par une branche et une PR"
    return None


def verifier_gh_api(args: list[str]) -> str | None:
    methode = None
    for i, a in enumerate(args):
        if a in ("-X", "--method") and i + 1 < len(args):
            methode = args[i + 1]
        elif a.startswith("--method="):
            methode = a.split("=", 1)[1]
        elif a.startswith("-X") and len(a) > 2:
            methode = a[2:]
    if methode and methode.upper() != "GET":
        return f"`gh api -X {methode.upper()}` : écrire par l’API GitHub est réservé au propriétaire"
    if methode is None and any(a in API_CHAMPS or a.split("=")[0] in API_CHAMPS for a in args):
        return "`gh api` avec des champs et sans `-X GET` : gh envoie alors un POST"
    return None


def verifier(jetons: list[str], dossier: str | None) -> str | None:
    nom, args = jetons[0], jetons[1:]
    if any("apply-rulesets" in j for j in jetons):
        return "`apply-rulesets` : appliquer les règles de branche est réservé au propriétaire"
    if any(os.path.basename(j.replace("\\", "/")) == "tour.py" for j in jetons) and "fusionner" in jetons:
        return "`tour.py fusionner` : lancer une vague de fusion est réservé au propriétaire"
    if nom == "git" and "push" in args:
        return verifier_push(args[args.index("push") + 1:], dossier)
    if nom == "gh" and len(args) >= 2:
        if args[0] == "api":
            return verifier_gh_api(args[1:])
        if (args[0], args[1]) == ("pr", "review") and any(a in ("--approve", "-a") for a in args[2:]):
            return "`gh pr review --approve` : approuver une PR est réservé au propriétaire"
        raison = GH_INTERDITS.get((args[0], args[1]))
        if raison:
            return f"`gh {args[0]} {args[1]}` : {raison} est réservé au propriétaire"
    if nom in ("npm", "pnpm", "yarn", "bun") and "publish" in args[:3]:
        return f"`{nom} publish` : publier un paquet est réservé au propriétaire"
    if "changeset" in jetons and "publish" in jetons:
        return "`changeset publish` : publier un paquet est réservé au propriétaire"
    return None


def raison_de_blocage(appel: dict) -> str | None:
    if appel.get("tool_name") != "Bash":
        return None
    commande = (appel.get("tool_input") or {}).get("command")
    if not isinstance(commande, str):
        return None
    for jetons in decouper(commande):
        raison = verifier(jetons, appel.get("cwd"))
        if raison:
            return raison
    return None


def main() -> int:
    if os.environ.get("PARC_MAINTENANCE_GARDE", "").lower() == "desactive":
        return 0
    try:
        appel = json.loads(sys.stdin.buffer.read().decode("utf-8"))
    except (ValueError, UnicodeDecodeError):
        return 0
    raison = raison_de_blocage(appel) if isinstance(appel, dict) else None
    if not raison:
        return 0
    message = (f"Bloqué par la garde du plugin parc-maintenance (niveau N2) : {raison}. "
               "Propose la commande au propriétaire au lieu de la lancer. "
               "Lui seul peut lever la garde, avec PARC_MAINTENANCE_GARDE=desactive.")
    sys.stderr.buffer.write(message.encode("utf-8"))
    return 2


if __name__ == "__main__":
    sys.exit(main())
