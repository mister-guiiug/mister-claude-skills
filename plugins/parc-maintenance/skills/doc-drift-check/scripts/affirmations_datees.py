#!/usr/bin/env python3
"""Relève les affirmations datées des documents d'un parc de dépôts.

Une phrase comme « Mesuré le 13/09 : 117 commits sur 144 » est vraie le jour
où elle est écrite, puis vieillit sans que rien ne le dise. Ce script les
trouve, les date et les classe ; il ne dit pas si elles sont encore vraies,
c'est le travail de la skill qui le lance.

Lit des fichiers, n'appelle pas le réseau, n'écrit rien.

Sans dépendance externe. Utilisation :

    python affirmations_datees.py --espace <dossier des clones>
    python affirmations_datees.py --espace <dossier> miss-exemple dev-pwa-config
    python affirmations_datees.py --fichiers AGENTS.md README.md --date 2026-12-03 --age-min 30
    python affirmations_datees.py --espace <dossier> --json

Codes de sortie :
    0  relevé fait (avec ou sans affirmation)
    2  configuration invalide
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import date
from pathlib import Path

DOCUMENTS = ("AGENTS.md", "CLAUDE.md", "README.md", "CONTRIBUTING.md", "CONFIG.md", "STRATEGIE.md")
MOIS = {
    "janvier": 1, "février": 2, "fevrier": 2, "mars": 3, "avril": 4, "mai": 5, "juin": 6,
    "juillet": 7, "août": 8, "aout": 8, "septembre": 9, "octobre": 10, "novembre": 11,
    "décembre": 12, "decembre": 12,
}
MOIS_ABREGES = {"janv": 1, "févr": 2, "fevr": 2, "sept": 9, "oct": 10, "nov": 11, "déc": 12, "dec": 12}

DATE_ISO = re.compile(r"(?<!\d)(\d{4})-(\d{2})-(\d{2})(?!\d)")
DATE_FR = re.compile(r"(?<![\d/])(\d{1,2})/(\d{1,2})/(\d{4})(?![\d/])")
DATE_FR_SANS_ANNEE = re.compile(r"(?<![\d/.])(\d{1,2})/(\d{2})(?![\d/])")
DATE_LONGUE = re.compile(
    r"(?<!\d)(\d{1,2})(?:er)?\s+(" + "|".join(sorted(MOIS, key=len, reverse=True)) + r")\.?(?:\s+(\d{4}))?",
    re.IGNORECASE,
)
DATE_ABREGEE = re.compile(r"(?<!\d)(\d{1,2})\s+(" + "|".join(MOIS_ABREGES) + r")\.\s*(?:(\d{4}))?", re.IGNORECASE)

REVISION = re.compile(r"révision|revision|mis à jour|mise à jour|relu le", re.IGNORECASE)
MESURE = re.compile(
    r"\d+(?:\s+[^\W\d]+){0,3}\s+sur\s+\d+|\d+\s*%|mesur|relev|constat|compt|vérifié|verifie|aujourd|à ce jour|actuellement",
    re.IGNORECASE,
)


def construire(annee: int, mois: int, jour: int) -> date | None:
    try:
        return date(annee, mois, jour)
    except ValueError:
        return None


def annee_probable(mois: int, jour: int, reference: date) -> date | None:
    """Date sans année : la plus récente qui ne dépasse pas la date de référence."""
    for annee in (reference.year, reference.year - 1):
        candidate = construire(annee, mois, jour)
        if candidate and candidate <= reference:
            return candidate
    return None


def dates_de(ligne: str, reference: date) -> list[tuple[date, bool]]:
    """Dates de la ligne, chacune avec un drapeau « année déduite »."""
    trouvees: list[tuple[date, bool]] = []
    masque = ligne
    for motif, ordre in ((DATE_ISO, "amj"), (DATE_FR, "jma")):
        for m in motif.finditer(masque):
            a, b, c = (int(x) for x in m.groups())
            d = construire(a, b, c) if ordre == "amj" else construire(c, b, a)
            if d:
                trouvees.append((d, False))
        masque = motif.sub(" ", masque)
    for motif, table in ((DATE_LONGUE, MOIS), (DATE_ABREGEE, MOIS_ABREGES)):
        for m in motif.finditer(masque):
            jour, mois, annee = int(m.group(1)), table[m.group(2).lower()], m.group(3)
            d = construire(int(annee), mois, jour) if annee else annee_probable(mois, jour, reference)
            if d:
                trouvees.append((d, not annee))
        masque = motif.sub(" ", masque)
    for m in DATE_FR_SANS_ANNEE.finditer(masque):
        jour, mois = int(m.group(1)), int(m.group(2))
        if 1 <= mois <= 12:
            d = annee_probable(mois, jour, reference)
            if d:
                trouvees.append((d, True))
    return trouvees


def nature(ligne: str) -> str:
    if REVISION.search(ligne):
        return "révision"
    if MESURE.search(ligne):
        return "mesure"
    return "date"


def extrait(ligne: str, largeur: int = 160) -> str:
    texte = " ".join(ligne.split())
    return texte if len(texte) <= largeur else texte[: largeur - 3] + "..."


def relever(fichier: Path, reference: date, racine: Path | None = None) -> list[dict]:
    """Affirmations datées d'un fichier Markdown, blocs de code exclus."""
    try:
        lignes = fichier.read_text(encoding="utf-8").splitlines()
    except (OSError, UnicodeDecodeError):
        return []
    nom = fichier.relative_to(racine).as_posix() if racine else fichier.as_posix()
    resultats = []
    dans_code = False
    for numero, ligne in enumerate(lignes, start=1):
        if ligne.lstrip().startswith("```"):
            dans_code = not dans_code
            continue
        if dans_code:
            continue
        dates = dates_de(ligne, reference)
        if not dates:
            continue
        plus_recente, deduite = max(dates, key=lambda x: x[0])
        resultats.append({
            "fichier": nom,
            "ligne": numero,
            "date": plus_recente.isoformat(),
            "annee_deduite": deduite,
            "age_jours": (reference - plus_recente).days,
            "nature": nature(ligne),
            "extrait": extrait(ligne),
        })
    return resultats


def lister_fichiers(espace: Path, depots: list[str]) -> tuple[list[Path], list[str]]:
    if depots:
        absents = [d for d in depots if not (espace / d).is_dir()]
        dossiers = [espace / d for d in depots if (espace / d).is_dir()]
    else:
        absents = []
        dossiers = [espace] + sorted(
            p for p in espace.iterdir() if p.is_dir() and not p.name.startswith(("_", ".")) and (p / ".git").exists()
        )
    fichiers = [d / nom for d in dossiers for nom in DOCUMENTS if (d / nom).is_file()]
    return fichiers, absents


ORDRE_NATURE = {"mesure": 0, "révision": 1, "date": 2}


def trier(affirmations: list[dict]) -> list[dict]:
    return sorted(affirmations, key=lambda a: (ORDRE_NATURE[a["nature"]], -a["age_jours"], a["fichier"], a["ligne"]))


def rendre_markdown(affirmations: list[dict], reference: date, age_min: int) -> str:
    entete = [
        f"Affirmations datées d’au moins {age_min} jours au {reference.isoformat()} : {len(affirmations)}.",
        "",
        "| Endroit | Date | Âge (j) | Nature | Extrait |",
        "| --- | --- | --- | --- | --- |",
    ]
    lignes = [
        f"| `{a['fichier']}:{a['ligne']}` | {a['date']}{' (année déduite)' if a['annee_deduite'] else ''} "
        f"| {a['age_jours']} | {a['nature']} | {a['extrait'].replace('|', '/')} |"
        for a in affirmations
    ]
    return "\n".join(entete + lignes)


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description="Relève les affirmations datées des documents.")
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--espace", type=Path, help="dossier des clones ; son AGENTS.md est lu aussi")
    source.add_argument("--fichiers", type=Path, nargs="+", help="fichiers Markdown à lire")
    parser.add_argument("depots", nargs="*", help="avec --espace, dépôts à lire, tous par défaut")
    parser.add_argument("--date", type=date.fromisoformat, help="date de référence, AAAA-MM-JJ, aujourd'hui par défaut")
    parser.add_argument("--age-min", type=int, default=30, help="âge minimal en jours, 30 par défaut")
    parser.add_argument("--json", action="store_true", help="sortie JSON")
    args = parser.parse_args(argv)

    reference = args.date or date.today()
    if args.age_min < 0:
        print("ERREUR : --age-min doit être positif")
        return 2
    if args.espace:
        if not args.espace.is_dir():
            print(f"ERREUR : dossier introuvable : {args.espace}")
            return 2
        fichiers, absents = lister_fichiers(args.espace, args.depots)
        if absents:
            print(f"ERREUR : dossier introuvable dans {args.espace} : {', '.join(absents)}")
            return 2
        racine = args.espace
    else:
        absents = [str(f) for f in args.fichiers if not f.is_file()]
        if absents:
            print(f"ERREUR : fichier introuvable : {', '.join(absents)}")
            return 2
        fichiers, racine = args.fichiers, None

    affirmations = trier([
        a for f in fichiers for a in relever(f, reference, racine) if a["age_jours"] >= args.age_min
    ])
    if args.json:
        print(json.dumps(affirmations, ensure_ascii=False, indent=2))
    else:
        print(rendre_markdown(affirmations, reference, args.age_min))
    return 0


if __name__ == "__main__":
    sys.exit(main())
