#!/usr/bin/env python3
"""Dossier d'une campagne multi-dépôts : vagues, statut de chaque dépôt, arrêts de validation.

Le dossier est un fichier `campagne.json`, rangé dans un dossier de campagne
`_sujet-<nom>/` de l'espace de travail. Ce script est le seul à l'écrire : la
campagne ne passe à la vague suivante que si l'utilisateur a validé la
précédente, et le script le vérifie.

Sans dépendance externe. Utilisation :

    python campagne.py ouvrir   <dossier> --nom "Montée de vite 9" --objectif "..." [--branche chore/deps-vite-9]
    python campagne.py ajouter  <dossier> --vague 1 miss-exemple miss-demo
    python campagne.py marquer  <dossier> miss-exemple pr-ouverte --pr https://github.com/o/r/pull/12
    python campagne.py marquer  <dossier> miss-exemple fusionnee --correction aucune
    python campagne.py relever  <dossier> [--gh "gh"]
    python campagne.py valider  <dossier> 1 --par "Prénom" [--note "..."] [--forcer]
    python campagne.py suivant  <dossier>
    python campagne.py etat     <dossier>
    python campagne.py bilan    <dossier>

Codes de sortie :
    0  fait
    2  commande refusée (dossier absent ou existant, transition interdite, vague inconnue)
    3  arrêt de validation : la vague courante attend l'utilisateur
"""

from __future__ import annotations

import argparse
import json
import shlex
import statistics
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

SCHEMA = "campagne-parc/1"
FICHIER = "campagne.json"
STATUTS = ["a-faire", "en-cours", "pr-ouverte", "ci-rouge", "ci-verte", "fusionnee", "ecartee"]
TERMINAUX = {"fusionnee", "ecartee"}
AVEC_PR = {"pr-ouverte", "ci-rouge", "ci-verte", "fusionnee"}
CORRECTIONS = ["aucune", "mineure", "majeure"]


class Refus(Exception):
    """Commande refusée : le message dit pourquoi."""


def maintenant() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def chemin(dossier: Path) -> Path:
    return dossier / FICHIER


def charger(dossier: Path) -> dict:
    fichier = chemin(dossier)
    if not fichier.is_file():
        raise Refus(f"aucune campagne dans {dossier} : lancer « ouvrir » d'abord")
    donnees = json.loads(fichier.read_text(encoding="utf-8"))
    if donnees.get("schema") != SCHEMA:
        raise Refus(f"{fichier} n'est pas un dossier {SCHEMA}")
    return donnees


def enregistrer(dossier: Path, donnees: dict) -> None:
    dossier.mkdir(parents=True, exist_ok=True)
    temporaire = chemin(dossier).with_suffix(".tmp")
    temporaire.write_text(json.dumps(donnees, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    temporaire.replace(chemin(dossier))


def vague(donnees: dict, numero: int) -> dict:
    for v in donnees["vagues"]:
        if v["numero"] == numero:
            return v
    raise Refus(f"vague {numero} inconnue")


def depots_de(donnees: dict, numero: int) -> list[str]:
    return [nom for nom, d in donnees["depots"].items() if d["vague"] == numero]


def vague_courante(donnees: dict) -> dict | None:
    """La première vague non validée, ou None si toutes le sont."""
    for v in sorted(donnees["vagues"], key=lambda x: x["numero"]):
        if not v.get("validee"):
            return v
    return None


# Commandes ------------------------------------------------------------------


def ouvrir(dossier: Path, nom: str, objectif: str, branche: str | None) -> str:
    if chemin(dossier).exists():
        raise Refus(f"une campagne existe déjà dans {dossier}")
    enregistrer(dossier, {
        "schema": SCHEMA, "nom": nom, "objectif": objectif, "branche": branche,
        "ouverte_le": maintenant(), "vagues": [], "depots": {},
    })
    return f"Campagne « {nom} » ouverte dans {chemin(dossier)}"


def ajouter(dossier: Path, numero: int, noms: list[str]) -> str:
    donnees = charger(dossier)
    if numero < 1:
        raise Refus("le numéro de vague commence à 1")
    deja = [n for n in noms if n in donnees["depots"]]
    if deja:
        raise Refus(f"déjà dans la campagne : {', '.join(deja)}")
    existante = next((v for v in donnees["vagues"] if v["numero"] == numero), None)
    if existante and existante.get("validee"):
        raise Refus(f"la vague {numero} est validée, ajouter les dépôts à une vague suivante")
    if not existante:
        donnees["vagues"].append({"numero": numero, "validee": None})
    for nom in noms:
        donnees["depots"][nom] = {
            "vague": numero, "statut": "a-faire", "pr": None, "correction": None,
            "historique": [{"le": maintenant(), "statut": "a-faire", "note": None}],
        }
    enregistrer(dossier, donnees)
    return f"{len(noms)} dépôts ajoutés à la vague {numero}"


def marquer(dossier: Path, nom: str, statut: str, pr: str | None, note: str | None, correction: str | None) -> str:
    donnees = charger(dossier)
    if nom not in donnees["depots"]:
        raise Refus(f"{nom} n'est pas dans la campagne")
    depot = donnees["depots"][nom]
    if vague(donnees, depot["vague"]).get("validee"):
        raise Refus(f"la vague {depot['vague']} de {nom} est déjà validée")
    courante = vague_courante(donnees)
    if courante and depot["vague"] > courante["numero"] and statut != "ecartee":
        raise Refus(
            f"{nom} est en vague {depot['vague']}, la vague {courante['numero']} n'est pas validée : "
            "arrêt de validation"
        )
    if depot["statut"] in TERMINAUX:
        raise Refus(f"{nom} est déjà {depot['statut']}")
    if pr:
        depot["pr"] = pr
    if statut in AVEC_PR and not depot["pr"]:
        raise Refus(f"le statut {statut} demande le lien de la PR (--pr)")
    if statut == "ecartee" and not note:
        raise Refus("écarter un dépôt demande une raison (--note)")
    if correction and statut != "fusionnee":
        raise Refus("--correction ne se donne qu'avec le statut fusionnee")
    if correction:
        depot["correction"] = correction
    depot["statut"] = statut
    depot["historique"].append({"le": maintenant(), "statut": statut, "note": note})
    enregistrer(dossier, donnees)
    return f"{nom} : {statut}"


def statut_depuis_pr(vue: dict) -> str | None:
    """Statut déduit de `gh pr view --json state,statusCheckRollup`."""
    etat = (vue.get("state") or "").upper()
    if etat == "MERGED":
        return "fusionnee"
    if etat == "CLOSED":
        return "ecartee"
    if etat != "OPEN":
        return None
    conclusions = []
    for controle in vue.get("statusCheckRollup") or []:
        conclusions.append((controle.get("conclusion") or controle.get("state") or "").upper())
    if any(c in {"FAILURE", "ERROR", "TIMED_OUT", "CANCELLED", "ACTION_REQUIRED"} for c in conclusions):
        return "ci-rouge"
    if conclusions and all(c in {"SUCCESS", "NEUTRAL", "SKIPPED"} for c in conclusions):
        return "ci-verte"
    return "pr-ouverte"


def relever(dossier: Path, gh: str) -> str:
    """Met à jour, en lecture seule côté GitHub, le statut des dépôts qui ont une PR."""
    donnees = charger(dossier)
    lignes = []
    for nom, depot in donnees["depots"].items():
        if not depot["pr"] or depot["statut"] in TERMINAUX:
            continue
        commande = shlex.split(gh) + ["pr", "view", depot["pr"], "--json", "state,statusCheckRollup"]
        try:
            sortie = subprocess.run(commande, capture_output=True, text=True, encoding="utf-8", timeout=60)
            vue = json.loads(sortie.stdout) if sortie.returncode == 0 else None
        except (OSError, subprocess.TimeoutExpired, json.JSONDecodeError):
            vue = None
        if vue is None:
            lignes.append(f"- {nom} : PR illisible, statut inchangé ({depot['statut']})")
            continue
        nouveau = statut_depuis_pr(vue)
        if nouveau and nouveau != depot["statut"]:
            note = "relevé : PR fermée sans fusion" if nouveau == "ecartee" else "relevé"
            depot["statut"] = nouveau
            depot["historique"].append({"le": maintenant(), "statut": nouveau, "note": note})
            lignes.append(f"- {nom} : {nouveau}")
    enregistrer(dossier, donnees)
    return "\n".join(lignes) if lignes else "Aucun changement."


def valider(dossier: Path, numero: int, par: str, note: str | None, forcer: bool) -> str:
    donnees = charger(dossier)
    v = vague(donnees, numero)
    if v.get("validee"):
        raise Refus(f"la vague {numero} est déjà validée")
    courante = vague_courante(donnees)
    if courante and courante["numero"] != numero:
        raise Refus(f"valider d'abord la vague {courante['numero']}")
    ouverts = [n for n in depots_de(donnees, numero) if donnees["depots"][n]["statut"] not in TERMINAUX]
    if ouverts and not forcer:
        raise Refus(f"dépôts non terminés en vague {numero} : {', '.join(ouverts)} ; --forcer avec --note pour passer outre")
    if forcer and not note:
        raise Refus("--forcer demande une raison (--note)")
    v["validee"] = {"le": maintenant(), "par": par, "note": note, "forcee": bool(ouverts)}
    enregistrer(dossier, donnees)
    return f"Vague {numero} validée par {par}"


def suivant(dossier: Path) -> tuple[int, str]:
    donnees = charger(dossier)
    courante = vague_courante(donnees)
    if courante is None:
        return 0, "Toutes les vagues sont validées : lancer « bilan »."
    numero = courante["numero"]
    noms = depots_de(donnees, numero)
    a_traiter = [n for n in noms if donnees["depots"][n]["statut"] not in TERMINAUX]
    if not a_traiter:
        return 3, (
            f"ARRÊT : la vague {numero} est terminée et attend la validation de l'utilisateur.\n"
            f"Montrer le bilan de la vague, puis : campagne.py valider <dossier> {numero} --par <nom>"
        )
    lignes = [f"Vague {numero}, {len(a_traiter)} dépôts à traiter :"]
    lignes += [f"- {n} : {donnees['depots'][n]['statut']}" for n in a_traiter]
    return 0, "\n".join(lignes)


def etat(dossier: Path) -> str:
    donnees = charger(dossier)
    lignes = [f"# {donnees['nom']}", "", donnees["objectif"], ""]
    for v in sorted(donnees["vagues"], key=lambda x: x["numero"]):
        validee = v.get("validee")
        marque = f"validée le {validee['le'][:10]} par {validee['par']}" if validee else "non validée"
        lignes += [f"## Vague {v['numero']}, {marque}", "", "| Dépôt | Statut | PR | Correction |", "| --- | --- | --- | --- |"]
        for nom in depots_de(donnees, v["numero"]):
            d = donnees["depots"][nom]
            lignes.append(f"| `{nom}` | {d['statut']} | {d['pr'] or ''} | {d['correction'] or ''} |")
        lignes.append("")
    return "\n".join(lignes).rstrip()


def duree_heures(depot: dict) -> float | None:
    """Heures entre la première PR ouverte et la fusion, si les deux sont connues."""
    ouverte = next((h["le"] for h in depot["historique"] if h["statut"] in {"pr-ouverte", "ci-rouge", "ci-verte"}), None)
    fusion = next((h["le"] for h in depot["historique"] if h["statut"] == "fusionnee"), None)
    if not ouverte or not fusion:
        return None
    return (datetime.fromisoformat(fusion) - datetime.fromisoformat(ouverte)).total_seconds() / 3600


def bilan(dossier: Path) -> str:
    donnees = charger(dossier)
    depots = donnees["depots"]
    compte = {s: sum(1 for d in depots.values() if d["statut"] == s) for s in STATUTS}
    fusionnees = [d for d in depots.values() if d["statut"] == "fusionnee"]
    corrections = {c: sum(1 for d in fusionnees if d["correction"] == c) for c in CORRECTIONS}
    inconnues = sum(1 for d in fusionnees if not d["correction"])
    durees = [h for h in (duree_heures(d) for d in fusionnees) if h is not None]
    forcees = sum(1 for v in donnees["vagues"] if (v.get("validee") or {}).get("forcee"))
    lignes = [
        f"# Bilan : {donnees['nom']}",
        "",
        f"- Dépôts : {len(depots)} ; fusionnés {compte['fusionnee']}, écartés {compte['ecartee']}, "
        f"en cours {len(depots) - compte['fusionnee'] - compte['ecartee']}.",
        f"- Corrections humaines sur les PR fusionnées : aucune {corrections['aucune']}, mineure {corrections['mineure']}, "
        f"majeure {corrections['majeure']}, non renseignée {inconnues}.",
        "- Délai médian de la PR ouverte à la fusion : "
        + (f"{statistics.median(durees):.1f} h sur {len(durees)} PR." if durees else "Je ne sais pas, aucune durée complète."),
        f"- Vagues validées : {sum(1 for v in donnees['vagues'] if v.get('validee'))} sur {len(donnees['vagues'])}, dont {forcees} forcées.",
        "",
        "| Dépôt | Vague | Statut | PR | Correction |",
        "| --- | --- | --- | --- | --- |",
    ]
    for nom, d in sorted(depots.items(), key=lambda x: (x[1]["vague"], x[0])):
        lignes.append(f"| `{nom}` | {d['vague']} | {d['statut']} | {d['pr'] or ''} | {d['correction'] or ''} |")
    ecartes = [(n, d) for n, d in depots.items() if d["statut"] == "ecartee"]
    if ecartes:
        lignes += ["", "## Écartés", ""]
        lignes += [f"- `{n}` : {d['historique'][-1]['note']}" for n, d in ecartes]
    return "\n".join(lignes)


def main(argv: list[str] | None = None) -> int:
    for flux in (sys.stdout, sys.stderr):
        if hasattr(flux, "reconfigure"):
            flux.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description="Dossier d'une campagne multi-dépôts.")
    sous = parser.add_subparsers(dest="commande", required=True)

    p = sous.add_parser("ouvrir")
    p.add_argument("dossier", type=Path)
    p.add_argument("--nom", required=True)
    p.add_argument("--objectif", required=True)
    p.add_argument("--branche")

    p = sous.add_parser("ajouter")
    p.add_argument("dossier", type=Path)
    p.add_argument("--vague", type=int, required=True)
    p.add_argument("depots", nargs="+")

    p = sous.add_parser("marquer")
    p.add_argument("dossier", type=Path)
    p.add_argument("depot")
    p.add_argument("statut", choices=STATUTS)
    p.add_argument("--pr")
    p.add_argument("--note")
    p.add_argument("--correction", choices=CORRECTIONS)

    p = sous.add_parser("relever")
    p.add_argument("dossier", type=Path)
    p.add_argument("--gh", default="gh", help="commande gh, « gh » par défaut")

    p = sous.add_parser("valider")
    p.add_argument("dossier", type=Path)
    p.add_argument("vague", type=int)
    p.add_argument("--par", required=True, help="qui valide : l'utilisateur, jamais un agent")
    p.add_argument("--note")
    p.add_argument("--forcer", action="store_true")

    for nom in ("suivant", "etat", "bilan"):
        sous.add_parser(nom).add_argument("dossier", type=Path)

    args = parser.parse_args(argv)
    try:
        if args.commande == "ouvrir":
            print(ouvrir(args.dossier, args.nom, args.objectif, args.branche))
        elif args.commande == "ajouter":
            print(ajouter(args.dossier, args.vague, args.depots))
        elif args.commande == "marquer":
            print(marquer(args.dossier, args.depot, args.statut, args.pr, args.note, args.correction))
        elif args.commande == "relever":
            print(relever(args.dossier, args.gh))
        elif args.commande == "valider":
            print(valider(args.dossier, args.vague, args.par, args.note, args.forcer))
        elif args.commande == "suivant":
            code, texte = suivant(args.dossier)
            print(texte)
            return code
        elif args.commande == "etat":
            print(etat(args.dossier))
        elif args.commande == "bilan":
            print(bilan(args.dossier))
    except Refus as refus:
        print(f"REFUS : {refus}")
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
