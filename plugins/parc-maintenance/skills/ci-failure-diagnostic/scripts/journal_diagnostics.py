#!/usr/bin/env python3
"""Journal des diagnostics de CI : ce qui a été annoncé, puis ce qui s'est vérifié.

Chaque diagnostic se note avec sa ligne de preuve. Quand la correction a
tourné, on enregistre le verdict : la cause annoncée était-elle la bonne ?
Avant un nouveau diagnostic, on cherche dans le journal les cas voisins déjà
tranchés : un repère pour lire le journal, jamais une preuve.

Le journal est un fichier JSON Lines en ajout seul, hors de tout dépôt, par
exemple `E:/Src/GithubMisterGuiiuG/_diagnostics/diagnostics.jsonl`. Une ligne
`diagnostic` par diagnostic, une ligne `verdict` par verdict ; le dernier
verdict d'un diagnostic fait foi. `parc-report` en tire le taux de diagnostics
confirmés.

Sans dépendance externe. Utilisation :

    python journal_diagnostics.py chercher  --journal <fichier> "Error: EALLOWGIT ..."
    python journal_diagnostics.py noter     --journal <fichier> --depot miss-exemple --run <lien> \\
        --signature "<ligne de preuve>" --cause "..." --classe dependance --niveau etablie --action "..."
    python journal_diagnostics.py confirmer --journal <fichier> <id> --verdict confirme|infirme [--cause-reelle "..."]
    python journal_diagnostics.py lister    --journal <fichier> [--non-tranches]

Codes de sortie :
    0  fait (pour chercher : au moins un cas voisin)
    1  chercher : aucun cas voisin
    2  commande refusée
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

CLASSES = ["transitoire", "code", "dependance", "configuration", "socle", "plateforme"]
NIVEAUX = ["etablie", "probable", "a-verifier"]
VERDICTS = ["confirme", "infirme"]
SEUIL = 0.5
HORODATAGE = re.compile(r"\d{4}-\d{2}-\d{2}[t ]\d{2}:\d{2}:\d{2}(?:\.\d+)?z?")
EMPREINTE_HEX = re.compile(r"\b[0-9a-f]{7,64}\b")
NOMBRE = re.compile(r"\d+(?:\.\d+)*")
CHEMIN = re.compile(r"(?:[a-z]:)?(?:[/\\][\w.@-]+){2,}")
MOT = re.compile(r"[a-z_@][\w@.-]*")


class Refus(Exception):
    """Commande refusée : le message dit pourquoi."""


def maintenant() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def normaliser(texte: str) -> str:
    """Retire ce qui change d'un run à l'autre : dates, empreintes, nombres, chemins."""
    t = texte.lower()
    t = HORODATAGE.sub(" ", t)
    t = CHEMIN.sub(lambda m: " " + re.split(r"[/\\]", m.group(0))[-1] + " ", t)
    t = EMPREINTE_HEX.sub(" ", t)
    t = NOMBRE.sub(" ", t)
    return " ".join(t.split())


def mots(texte: str) -> set[str]:
    return {m.strip(".-") for m in MOT.findall(normaliser(texte)) if len(m.strip(".-")) > 1}


def similarite(a: str, b: str) -> float:
    ma, mb = mots(a), mots(b)
    if not ma or not mb:
        return 0.0
    return len(ma & mb) / len(ma | mb)


def lire(journal: Path) -> dict[str, dict]:
    """Diagnostics du journal, chacun avec son dernier verdict."""
    diagnostics: dict[str, dict] = {}
    if not journal.exists():
        return diagnostics
    for ligne in journal.read_text(encoding="utf-8").splitlines():
        try:
            entree = json.loads(ligne)
        except json.JSONDecodeError:
            continue
        if not isinstance(entree, dict):
            continue
        if entree.get("type") == "diagnostic" and entree.get("id"):
            diagnostics[entree["id"]] = entree | {"verdict": None, "cause_reelle": None, "tranche_le": None}
        elif entree.get("type") == "verdict" and entree.get("id") in diagnostics:
            diagnostics[entree["id"]].update(
                verdict=entree.get("verdict"), cause_reelle=entree.get("cause_reelle"), tranche_le=entree.get("le"))
    return diagnostics


def ajouter(journal: Path, entree: dict) -> None:
    journal.parent.mkdir(parents=True, exist_ok=True)
    with journal.open("a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(entree, ensure_ascii=False) + "\n")


def noter(journal: Path, depot: str, run: str | None, signature: str, cause: str, classe: str, niveau: str,
          action: str | None) -> str:
    if not signature.strip():
        raise Refus("--signature : la ligne de preuve, ou le message d'erreur, est obligatoire")
    le = maintenant()
    ident = hashlib.sha1(f"{le}|{depot}|{signature}".encode("utf-8")).hexdigest()[:8]
    ajouter(journal, {"type": "diagnostic", "id": ident, "le": le, "depot": depot, "run": run,
                      "signature": signature, "empreinte": normaliser(signature), "cause": cause,
                      "classe": classe, "niveau": niveau, "action": action})
    return f"Diagnostic {ident} noté. Après la correction : confirmer {ident} --verdict confirme|infirme"


def confirmer(journal: Path, ident: str, verdict: str, cause_reelle: str | None, note: str | None) -> str:
    diagnostics = lire(journal)
    if ident not in diagnostics:
        raise Refus(f"diagnostic {ident} absent de {journal}")
    if verdict == "infirme" and not cause_reelle:
        raise Refus("un diagnostic infirmé demande la vraie cause (--cause-reelle)")
    ajouter(journal, {"type": "verdict", "id": ident, "le": maintenant(), "verdict": verdict,
                      "cause_reelle": cause_reelle, "note": note})
    return f"Diagnostic {ident} : {verdict}"


def chercher(journal: Path, texte: str, limite: int) -> tuple[int, str]:
    candidats = []
    for d in lire(journal).values():
        score = similarite(texte, d["signature"])
        if score >= SEUIL:
            candidats.append((score, d))
    if not candidats:
        return 1, "Aucun cas voisin dans le journal : diagnostic à faire de zéro."
    # Les cas confirmés d'abord, puis les plus proches.
    ordre = {"confirme": 0, None: 1, "infirme": 2}
    candidats.sort(key=lambda c: (ordre.get(c[1]["verdict"], 1), -c[0]))
    lignes = [f"{len(candidats)} cas voisins (repères, pas des preuves) :"]
    for score, d in candidats[:limite]:
        verdict = {"confirme": "CONFIRMÉ", "infirme": "INFIRMÉ", None: "non tranché"}[d["verdict"]]
        lignes.append(f"- {d['id']} [{verdict}, proximité {score:.2f}] {d['depot']}, {d['le'][:10]} : {d['cause']}")
        if d["verdict"] == "infirme":
            lignes.append(f"  vraie cause : {d['cause_reelle']}")
        elif d.get("action"):
            lignes.append(f"  action : {d['action']}")
    return 0, "\n".join(lignes)


def lister(journal: Path, non_tranches: bool) -> str:
    diagnostics = list(lire(journal).values())
    if non_tranches:
        diagnostics = [d for d in diagnostics if not d["verdict"]]
    if not diagnostics:
        return "Aucun diagnostic."
    lignes = ["| Id | Date | Dépôt | Niveau | Cause | Verdict |", "| --- | --- | --- | --- | --- | --- |"]
    for d in diagnostics:
        lignes.append(f"| {d['id']} | {d['le'][:10]} | `{d['depot']}` | {d['niveau']} | {d['cause']} | {d['verdict'] or 'non tranché'} |")
    return "\n".join(lignes)


def main(argv: list[str] | None = None) -> int:
    for flux in (sys.stdout, sys.stderr):
        if hasattr(flux, "reconfigure"):
            flux.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description="Journal des diagnostics de CI.")
    sous = parser.add_subparsers(dest="commande", required=True)

    p = sous.add_parser("chercher")
    p.add_argument("--journal", type=Path, required=True)
    p.add_argument("texte", help="ligne d'erreur ou extrait du journal du run")
    p.add_argument("--limite", type=int, default=5)

    p = sous.add_parser("noter")
    p.add_argument("--journal", type=Path, required=True)
    p.add_argument("--depot", required=True)
    p.add_argument("--run")
    p.add_argument("--signature", required=True, help="ligne de preuve citée, secrets masqués")
    p.add_argument("--cause", required=True)
    p.add_argument("--classe", choices=CLASSES, required=True)
    p.add_argument("--niveau", choices=NIVEAUX, required=True)
    p.add_argument("--action")

    p = sous.add_parser("confirmer")
    p.add_argument("--journal", type=Path, required=True)
    p.add_argument("id")
    p.add_argument("--verdict", choices=VERDICTS, required=True)
    p.add_argument("--cause-reelle")
    p.add_argument("--note")

    p = sous.add_parser("lister")
    p.add_argument("--journal", type=Path, required=True)
    p.add_argument("--non-tranches", action="store_true")

    args = parser.parse_args(argv)
    try:
        if args.commande == "chercher":
            code, texte = chercher(args.journal, args.texte, args.limite)
            print(texte)
            return code
        if args.commande == "noter":
            print(noter(args.journal, args.depot, args.run, args.signature, args.cause, args.classe, args.niveau, args.action))
        elif args.commande == "confirmer":
            print(confirmer(args.journal, args.id, args.verdict, args.cause_reelle, args.note))
        elif args.commande == "lister":
            print(lister(args.journal, args.non_tranches))
    except Refus as refus:
        print(f"REFUS : {refus}")
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
