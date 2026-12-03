#!/usr/bin/env python3
"""Indicateurs de la maintenance outillée du parc.

Lit les dossiers de campagne (`campagne.json`, schéma `campagne-parc/1`), les
journaux de routines (`journal-routines.jsonl`) et le journal des diagnostics
(`diagnostics.jsonl`, tenu par ci-failure-diagnostic), et calcule ce qui peut
l'être. Dit aussi ce qui ne peut pas l'être, au lieu de l'estimer.

Lit des fichiers, n'appelle pas le réseau, n'écrit rien.

Sans dépendance externe. Utilisation :

    python indicateurs.py --campagnes E:/Src/GithubMisterGuiiuG --journaux E:/Src/GithubMisterGuiiuG/_routines
    python indicateurs.py --campagnes <dossier> --depuis 2026-11-01 --jusqu-a 2026-11-30
    python indicateurs.py --journaux <dossier> --json
    python indicateurs.py --diagnostics E:/Src/GithubMisterGuiiuG/_diagnostics

Codes de sortie :
    0  indicateurs calculés (éventuellement vides)
    2  configuration invalide
"""

from __future__ import annotations

import argparse
import json
import statistics
import sys
from datetime import date, datetime
from pathlib import Path

SCHEMA = "campagne-parc/1"
CORRECTIONS = ("aucune", "mineure", "majeure")
OUVERTURES = {"pr-ouverte", "ci-rouge", "ci-verte"}
NON_MESURES = [
    ("Couverture des procédures par les skills",
     "Pas de liste des gestes de maintenance attendus ; la tenir dans la référence de parc-report et la comparer aux skills du plugin"),
    ("Temps de traitement avant et après l’outillage",
     "Aucune mesure du temps passé avant l’outillage ; seul le délai des PR sous campagne est mesuré"),
]


def trouver(chemins: list[Path], nom: str) -> list[Path]:
    fichiers: list[Path] = []
    for chemin in chemins:
        if chemin.is_file():
            fichiers.append(chemin)
        elif chemin.is_dir():
            fichiers.extend(sorted(p for p in chemin.rglob(nom) if "node_modules" not in p.parts))
    return fichiers


def dans_periode(jour: str | None, depuis: date | None, jusqua: date | None) -> bool:
    if not jour:
        return depuis is None and jusqua is None
    d = date.fromisoformat(jour[:10])
    return (depuis is None or d >= depuis) and (jusqua is None or d <= jusqua)


def lire_campagnes(fichiers: list[Path], depuis: date | None, jusqua: date | None) -> tuple[list[dict], list[str]]:
    campagnes, ignores = [], []
    for fichier in fichiers:
        try:
            donnees = json.loads(fichier.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            ignores.append(f"{fichier} : illisible")
            continue
        if not isinstance(donnees, dict) or donnees.get("schema") != SCHEMA:
            ignores.append(f"{fichier} : pas un dossier {SCHEMA}")
            continue
        if dans_periode(donnees.get("ouverte_le"), depuis, jusqua):
            campagnes.append(donnees | {"_fichier": str(fichier)})
    return campagnes, ignores


def lire_journaux(fichiers: list[Path], depuis: date | None, jusqua: date | None) -> tuple[list[dict], int]:
    passages, illisibles = [], 0
    for fichier in fichiers:
        try:
            lignes = fichier.read_text(encoding="utf-8").splitlines()
        except OSError:
            continue
        for ligne in lignes:
            if not ligne.strip():
                continue
            try:
                entree = json.loads(ligne)
            except json.JSONDecodeError:
                illisibles += 1
                continue
            if isinstance(entree, dict) and "routine" in entree and dans_periode(entree.get("date"), depuis, jusqua):
                passages.append(entree)
    return passages, illisibles


def lire_diagnostics(fichiers: list[Path], depuis: date | None, jusqua: date | None) -> list[dict]:
    """Diagnostics de la période (date du diagnostic), chacun avec son dernier verdict."""
    diagnostics: dict[str, dict] = {}
    for fichier in fichiers:
        try:
            lignes = fichier.read_text(encoding="utf-8").splitlines()
        except OSError:
            continue
        for ligne in lignes:
            try:
                e = json.loads(ligne)
            except json.JSONDecodeError:
                continue
            if not isinstance(e, dict) or not e.get("id"):
                continue
            if e.get("type") == "diagnostic" and dans_periode(e.get("le"), depuis, jusqua):
                diagnostics[e["id"]] = e | {"verdict": None}
            elif e.get("type") == "verdict" and e["id"] in diagnostics:
                diagnostics[e["id"]]["verdict"] = e.get("verdict")
    return list(diagnostics.values())


def indicateurs_diagnostics(diagnostics: list[dict]) -> dict:
    def taux(liste: list[dict]) -> float | None:
        tranches = [d for d in liste if d["verdict"] in ("confirme", "infirme")]
        return round(sum(1 for d in tranches if d["verdict"] == "confirme") / len(tranches), 3) if tranches else None

    return {
        "diagnostics": len(diagnostics),
        "confirmes": sum(1 for d in diagnostics if d["verdict"] == "confirme"),
        "infirmes": sum(1 for d in diagnostics if d["verdict"] == "infirme"),
        "non_tranches": sum(1 for d in diagnostics if not d["verdict"]),
        "taux_confirmes": taux(diagnostics),
        "taux_par_niveau": {n: taux([d for d in diagnostics if d.get("niveau") == n]) for n in ("etablie", "probable", "a-verifier")},
    }


def duree_heures(depot: dict) -> float | None:
    historique = depot.get("historique") or []
    ouverte = next((h["le"] for h in historique if h.get("statut") in OUVERTURES), None)
    fusion = next((h["le"] for h in historique if h.get("statut") == "fusionnee"), None)
    if not ouverte or not fusion:
        return None
    return (datetime.fromisoformat(fusion) - datetime.fromisoformat(ouverte)).total_seconds() / 3600


def indicateurs_campagnes(campagnes: list[dict]) -> dict:
    depots = [d for c in campagnes for d in (c.get("depots") or {}).values()]
    fusionnes = [d for d in depots if d.get("statut") == "fusionnee"]
    corrections = {c: sum(1 for d in fusionnes if d.get("correction") == c) for c in CORRECTIONS}
    renseignees = sum(corrections.values())
    durees = [h for h in (duree_heures(d) for d in fusionnes) if h is not None]
    suspensions = sum(len(c.get("suspensions") or []) + (1 if c.get("suspendue") else 0) for c in campagnes)
    vagues = [v for c in campagnes for v in (c.get("vagues") or [])]
    validees = [v for v in vagues if v.get("validee")]
    forcees = sum(1 for v in validees if v["validee"].get("forcee"))
    return {
        "campagnes": len(campagnes),
        "depots": len(depots),
        "fusionnes": len(fusionnes),
        "ecartes": sum(1 for d in depots if d.get("statut") == "ecartee"),
        "corrections": corrections,
        "corrections_non_renseignees": len(fusionnes) - renseignees,
        "taux_sans_correction_majeure": round((corrections["aucune"] + corrections["mineure"]) / renseignees, 3) if renseignees else None,
        "delai_median_heures": round(statistics.median(durees), 1) if durees else None,
        "delais_mesures": len(durees),
        "vagues_validees": len(validees),
        "vagues_forcees": forcees,
        "interventions_humaines": len(validees) + corrections["mineure"] + corrections["majeure"],
        "arrets_urgence": suspensions,
    }


def indicateurs_routines(passages: list[dict]) -> dict:
    par_routine: dict[str, dict] = {}
    for p in sorted(passages, key=lambda x: x.get("horodatage") or x.get("date") or ""):
        r = par_routine.setdefault(p["routine"], {"passages": 0, "ras": 0, "alerte": 0, "a_verifier": 0, "echec": 0,
                                                    "autre": 0, "cout_usd": 0.0, "couts_connus": 0, "dernier": None})
        r["passages"] += 1
        cle = {0: "ras", 1: "alerte", 3: "echec", 4: "a_verifier"}.get(p.get("code"), "autre")
        r[cle] += 1
        if isinstance(p.get("cout_usd"), (int, float)):
            r["cout_usd"] = round(r["cout_usd"] + p["cout_usd"], 4)
            r["couts_connus"] += 1
        r["dernier"] = p.get("date")
    total = round(sum(r["cout_usd"] for r in par_routine.values()), 4)
    return {"passages": len(passages), "cout_total_usd": total, "par_routine": par_routine}


def pourcentage(valeur: float | None) -> str:
    return "Je ne sais pas" if valeur is None else f"{valeur * 100:.0f} %"


def rendre_markdown(resultat: dict) -> str:
    c, r = resultat["campagnes"], resultat["routines"]
    periode = resultat["periode"]
    lignes = [
        "# Indicateurs de la maintenance du parc",
        "",
        f"Période : {'du ' + periode['depuis'] if periode['depuis'] else 'depuis le début'}, {'au ' + periode['jusqu_a'] if periode['jusqu_a'] else 'jusqu’à aujourd’hui'}. "
        f"{c['campagnes']} campagnes, {r['passages']} passages de routines.",
        "",
        "## Campagnes",
        "",
        "| Indicateur | Valeur |",
        "| --- | --- |",
        f"| PR fusionnées sans correction majeure | {pourcentage(c['taux_sans_correction_majeure'])} "
        f"(aucune {c['corrections']['aucune']}, mineure {c['corrections']['mineure']}, majeure {c['corrections']['majeure']}, "
        f"non renseignée {c['corrections_non_renseignees']}) |",
        f"| Délai médian de la PR ouverte à la fusion | "
        f"{'Je ne sais pas' if c['delai_median_heures'] is None else str(c['delai_median_heures']) + ' h'} ({c['delais_mesures']} PR) |",
        f"| Interventions humaines | {c['interventions_humaines']} (vagues validées {c['vagues_validees']}, dont forcées {c['vagues_forcees']}, "
        f"plus les PR corrigées) |",
        f"| Dépôts traités | {c['depots']} : fusionnés {c['fusionnes']}, écartés {c['ecartes']} |",
        f"| Arrêts d’urgence | {c['arrets_urgence']} |",
        "",
        "## Diagnostics",
        "",
    ]
    d = resultat["diagnostics"]
    if d["diagnostics"]:
        niveaux = ", ".join(f"{n} {pourcentage(v)}" for n, v in d["taux_par_niveau"].items())
        lignes += [
            "| Indicateur | Valeur |",
            "| --- | --- |",
            f"| Diagnostics confirmés | {pourcentage(d['taux_confirmes'])} (confirmés {d['confirmes']}, infirmés {d['infirmes']}, "
            f"non tranchés {d['non_tranches']}) |",
            f"| Par niveau annoncé | {niveaux} |",
        ]
    else:
        lignes.append("Diagnostics confirmés : Je ne sais pas, aucun diagnostic au journal sur la période.")
    lignes += [
        "",
        "## Routines",
        "",
    ]
    if r["par_routine"]:
        lignes += ["| Routine | Passages | RAS | ALERTE | À vérifier | Échecs | Coût | Dernier |", "| --- | --- | --- | --- | --- | --- | --- | --- |"]
        for nom, x in r["par_routine"].items():
            cout = f"{x['cout_usd']:.2f} $" + ("" if x["couts_connus"] == x["passages"] else f" ({x['couts_connus']} connus)")
            lignes.append(f"| `{nom}` | {x['passages']} | {x['ras']} | {x['alerte']} | {x['a_verifier']} | {x['echec']} | {cout} | {x['dernier']} |")
        lignes += ["", f"Coût total connu : {r['cout_total_usd']:.2f} $."]
    else:
        lignes.append("Aucun passage de routine sur la période.")
    lignes += ["", "## Non mesuré", ""]
    lignes += [f"- **{nom}** : Je ne sais pas. {raison}." for nom, raison in NON_MESURES]
    if resultat["ignores"]:
        lignes += ["", "## Fichiers ignorés", ""] + [f"- {i}" for i in resultat["ignores"]]
    return "\n".join(lignes)


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description="Indicateurs de la maintenance outillée du parc.")
    parser.add_argument("--campagnes", type=Path, nargs="*", default=[], help="fichiers campagne.json ou dossiers à parcourir")
    parser.add_argument("--journaux", type=Path, nargs="*", default=[], help="fichiers journal-routines.jsonl ou dossiers")
    parser.add_argument("--diagnostics", type=Path, nargs="*", default=[], help="fichiers diagnostics.jsonl ou dossiers")
    parser.add_argument("--depuis", type=date.fromisoformat, help="AAAA-MM-JJ inclus")
    parser.add_argument("--jusqu-a", dest="jusqua", type=date.fromisoformat, help="AAAA-MM-JJ inclus")
    parser.add_argument("--json", action="store_true", help="sortie JSON")
    args = parser.parse_args(argv)

    if not args.campagnes and not args.journaux and not args.diagnostics:
        print("ERREUR : donner au moins --campagnes, --journaux ou --diagnostics")
        return 2
    absents = [str(p) for p in args.campagnes + args.journaux + args.diagnostics if not p.exists()]
    if absents:
        print(f"ERREUR : introuvable : {', '.join(absents)}")
        return 2
    if args.depuis and args.jusqua and args.depuis > args.jusqua:
        print("ERREUR : --depuis est après --jusqu-a")
        return 2

    campagnes, ignores = lire_campagnes(trouver(args.campagnes, "campagne.json"), args.depuis, args.jusqua)
    passages, illisibles = lire_journaux(trouver(args.journaux, "journal-routines.jsonl"), args.depuis, args.jusqua)
    if illisibles:
        ignores.append(f"{illisibles} lignes de journal illisibles")
    resultat = {
        "periode": {"depuis": args.depuis.isoformat() if args.depuis else None,
                    "jusqu_a": args.jusqua.isoformat() if args.jusqua else None},
        "campagnes": indicateurs_campagnes(campagnes),
        "routines": indicateurs_routines(passages),
        "diagnostics": indicateurs_diagnostics(lire_diagnostics(trouver(args.diagnostics, "diagnostics.jsonl"), args.depuis, args.jusqua)),
        "non_mesures": [nom for nom, _ in NON_MESURES],
        "ignores": ignores,
    }
    print(json.dumps(resultat, ensure_ascii=False, indent=2) if args.json else rendre_markdown(resultat))
    return 0


if __name__ == "__main__":
    sys.exit(main())
