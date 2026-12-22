#!/usr/bin/env python3
"""Tour de réparation du parc : relève les PR ouvertes, explique les rouges, prépare les vagues de fusion.

Tout est en lecture seule sur GitHub, sauf `fusionner`, réservée au propriétaire :
elle exige un vrai terminal et une confirmation tapée, et la garde du plugin la
refuse à un agent. Le dossier du tour vit sous la racine de l'espace de travail,
en `_sujet-<nom>/`, hors de tout dépôt.

Sans dépendance externe, à part `gh` authentifié. Utilisation :

    python tour.py relever   <dossier>
    python tour.py rouges    <dossier>
    python tour.py mesurer   <depot> [<numero>]
    python tour.py vague     <dossier> [--exclure depot#n,depot,...] [--arbitrees depot#n,...] [--reparations depot#n,...]
    python tour.py fusionner <dossier> <numero de vague>
    python tour.py apres     <dossier> [<numero de vague>]

Codes de sortie :
    0  fait
    1  un workflow est rouge sur main (`apres`)
    2  commande refusée ou relevé absent
    3  rien de rouge, mais des workflows tournent ou n'ont pas démarré (`apres`)
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import textwrap
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

COMPTE = "mister-guiiug"
EN_PARALLELE = 10
PAUSE_FUSION_S = 1.0
ECHECS = {"failure", "timed_out", "cancelled", "action_required", "startup_failure"}
BONS = {"success", "skipped", "neutral"}
ANSI = re.compile(r"\x1b\[[0-9;]*m")
HORODATAGE = re.compile(r"^\ufeff?\d{4}-\d\d-\d\dT[\d:.]+Z ?")
SIGNATURE = re.compile(r"co-authored-by|generated with|généré (?:par|avec)|noreply@anthropic", re.I)
CLASSES = ["prete", "rouge", "conflit", "en-retard", "a-arbitrer", "en-cours", "sans-controle", "bloquee", "hors-tour"]
LIBELLES = {
    "prete": "Prêtes à fusionner",
    "rouge": "Rouges, à corriger",
    "conflit": "En conflit avec main",
    "en-retard": "En retard sur main",
    "a-arbitrer": "Ruptures, à arbitrer par le propriétaire",
    "en-cours": "CI ou calcul de l'état en cours, à relever de nouveau",
    "sans-controle": "Aucun contrôle passé",
    "bloquee": "Vertes mais bloquées par une règle",
    "hors-tour": "Hors tour (pas une PR de dépendances, ou brouillon)",
}
# Du plus précis au plus vague : la première cause trouvée dans le journal l'emporte.
CAUSES = [
    ("audit", re.compile(r"^# npm audit report", re.M)),
    ("verrou", re.compile(r"npm ci. can only install|EUSAGE|lock ?file.*(?:sync|désynchronis)|EALLOWREMOTE", re.I)),
    ("budget", re.compile(r"^\[budget\] ❌", re.M)),
    ("types", re.compile(r"error TS\d+")),
    ("tests", re.compile(r"^\s*(?:not ok|✖|×|FAIL)\b|AssertionError|\d+ failed|failing tests", re.I | re.M)),
]
LIGNE_UTILE = re.compile(
    r"##\[error\]|^\s*not ok|✖|×|\bFAIL\b|AssertionError|error TS\d+|npm error|npm ERR|Severity:|advisories/|"
    r"\[budget\] ❌|\d+ failed|^\s*Error:", re.I)
BRUIT = re.compile(r"^\s*(?:ok \d|✔|✓|# Subtest)|Process completed with exit code")


class Refus(Exception):
    """Commande refusée : le message dit pourquoi."""


# Accès à GitHub -------------------------------------------------------------


def gh_texte(args: list[str], entree: str | None = None) -> str:
    fin = subprocess.run(["gh", *args], capture_output=True, input=(entree or "").encode("utf-8") if entree else None)
    if fin.returncode:
        raise RuntimeError(fin.stderr.decode("utf-8", "replace").strip().splitlines()[-1:] or ["gh en échec"])
    return fin.stdout.decode("utf-8", "replace")


def gh(chemin: str) -> dict | list:
    return json.loads(gh_texte(["api", chemin]))


def lire_pr(depot: str, n: int) -> dict:
    """La PR, en laissant à GitHub le temps de calculer son état de fusion."""
    pr = gh(f"repos/{COMPTE}/{depot}/pulls/{n}")
    for _ in range(4):
        if pr["mergeable_state"] != "unknown" or pr["state"] != "open":
            break
        time.sleep(2)
        pr = gh(f"repos/{COMPTE}/{depot}/pulls/{n}")
    return pr


def en_parallele(fonction, elements: list) -> list:
    with ThreadPoolExecutor(EN_PARALLELE) as groupe:
        return list(groupe.map(fonction, elements))


# Lecture d'une PR -----------------------------------------------------------


def paquets(corps: str | None) -> list[dict]:
    """Les montées annoncées par le tableau de Renovate ou de Dependabot."""
    trouves = []
    for ligne in (corps or "").splitlines():
        if not ligne.startswith("|"):
            continue
        nom = re.match(r"\|\s*\[?([^\]|(]+)", ligne)
        versions = re.search(r"`([^`]+)`\s*(?:->|→|\|)\s*`([^`]+)`", ligne)
        if nom and versions:
            de, a = (re.sub(r"^[\^~>=v\s]+", "", v) for v in versions.groups())
            trouves.append({"nom": nom.group(1).strip(), "de": de, "a": a})
    return trouves


def rupture(montees: list[dict], titre: str) -> bool:
    """Majeur différent, mineure différente sous 1.0, ou titre de Renovate en « to v11 »."""
    if re.search(r"\bto v\d+$", titre):
        return True
    for m in montees:
        de, a = (re.findall(r"\d+", m[c]) for c in ("de", "a"))
        if not de or not a:
            continue
        if de[0] != a[0] or de[0] == "0" and len(de) > 1 and len(a) > 1 and de[1] != a[1]:
            return True
    return False


def etat_ci(controles: list[dict], statuts: list[dict]) -> tuple[str, list[str]]:
    rouges = [c["name"] for c in controles if c["conclusion"] in ECHECS]
    rouges += [s["context"] for s in statuts if s["state"] in ("failure", "error")]
    if rouges:
        return "ROUGE", rouges
    # Bugbot ne prouve rien : une PR qui n'a que lui n'a pas été vérifiée.
    vrais = [c for c in controles if "bugbot" not in c["name"].lower()]
    if any(c["status"] != "completed" for c in vrais) or any(s["state"] == "pending" for s in statuts):
        return "EN_COURS", []
    return ("VERT" if vrais else "AUCUN"), []


def classer(pr: dict) -> str:
    if pr["brouillon"] or not re.match(r"(renovate|dependabot)/", pr["branche"]):
        return "hors-tour"
    # Le conflit d'abord : rebaser relance la CI, son rouge actuel est périmé.
    if pr["etat"] == "dirty":
        return "conflit"
    if pr["ci"] == "ROUGE":
        return "rouge"
    if pr["ci"] == "EN_COURS" or pr["etat"] == "unknown":  # GitHub calcule encore l'état de fusion.
        return "en-cours"
    if pr["ci"] == "AUCUN":
        return "sans-controle"
    if pr["etat"] == "behind":
        return "en-retard"
    if pr["etat"] not in ("clean", "unstable"):
        return "bloquee"
    return "a-arbitrer" if pr["rupture"] else "prete"


def relever_pr(element: dict) -> dict | None:
    depot, n = element["repository_url"].rsplit("/", 1)[-1], element["number"]
    base = f"repos/{COMPTE}/{depot}"
    pr = lire_pr(depot, n)
    if pr["state"] != "open":
        return None  # Fusionnée ou fermée depuis la recherche.
    sha = pr["head"]["sha"]
    ci, rouges = etat_ci(gh(f"{base}/commits/{sha}/check-runs?per_page=100")["check_runs"],
                         gh(f"{base}/commits/{sha}/status")["statuses"])
    fichiers = [f["filename"] for f in gh(f"{base}/pulls/{n}/files?per_page=100")]
    montees = paquets(pr["body"])
    fiche = {
        "depot": depot, "n": n, "titre": pr["title"], "branche": pr["head"]["ref"], "sha": sha,
        "ouverte_le": pr["created_at"], "brouillon": pr["draft"], "ci": ci, "rouges": rouges,
        "etat": pr["mergeable_state"], "fichiers": fichiers, "paquets": montees,
        "rupture": rupture(montees, pr["title"]),
    }
    return fiche | {"classe": classer(fiche)}


# Dossier du tour ------------------------------------------------------------


def ecrire(fichier: Path, donnees: dict) -> None:
    fichier.parent.mkdir(parents=True, exist_ok=True)
    fichier.write_text(json.dumps(donnees, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")


def lire(fichier: Path, geste: str) -> dict:
    if not fichier.is_file():
        raise Refus(f"{fichier} absent : lancer « {geste} » d'abord")
    return json.loads(fichier.read_text(encoding="utf-8"))


def maintenant() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def cle(pr: dict) -> str:
    return f"{pr['depot']}#{pr['n']}"


def liste(valeur: str | None) -> set[str]:
    return {v.strip() for v in (valeur or "").split(",") if v.strip()}


def verifier_dossier(dossier: Path) -> None:
    """Le dossier d'un tour est jetable : jamais dans un dépôt git."""
    if any((p / ".git").exists() for p in [dossier.resolve(), *dossier.resolve().parents]):
        raise Refus(f"{dossier} est dans un dépôt git : prendre un dossier _sujet-<nom>/ à la racine de l'espace de travail")


# Commandes ------------------------------------------------------------------


def relever(dossier: Path) -> str:
    verifier_dossier(dossier)
    elements, page = [], 1
    while True:
        lot = gh(f"search/issues?q=user:{COMPTE}+is:pr+is:open&per_page=100&page={page}")["items"]
        elements += lot
        if len(lot) < 100:
            break
        page += 1
    prs = sorted(filter(None, en_parallele(relever_pr, elements)), key=lambda p: (p["depot"], p["n"]))
    ecrire(dossier / "releve.json", {"genere": maintenant(), "prs": prs})
    lignes = [f"{len(prs)} PR ouvertes"]
    for classe in CLASSES:
        siennes = [p for p in prs if p["classe"] == classe]
        if not siennes:
            continue
        lignes.append(f"\n{LIBELLES[classe]} : {len(siennes)}")
        if classe != "prete":
            lignes += [f"  {cle(p)}  {p['titre']}" + ("  (RUPTURE)" if p["rupture"] else "") + (f"  [{', '.join(p['rouges'])}]" if p["rouges"] else "")
                       for p in siennes]
    return "\n".join(lignes)


def propre(journal: str) -> str:
    return "\n".join(HORODATAGE.sub("", ANSI.sub("", ligne)) for ligne in journal.splitlines())


def etape_en_echec(journal: str) -> str:
    """Le journal de la seule étape qui a échoué : ailleurs, « audit » ou « budget » ne prouvent rien."""
    lignes = journal.splitlines()
    fin = next((i for i, ligne in enumerate(lignes) if "Process completed with exit code" in ligne), len(lignes))
    debut = max((i for i, ligne in enumerate(lignes[:fin]) if ligne.startswith("##[group]Run ")), default=0)
    return "\n".join(ligne for ligne in lignes[debut:fin] if not BRUIT.search(ligne))


def cause(etape: str) -> str:
    return next((nom for nom, motif in CAUSES if motif.search(etape)), "à lire")


def extrait(etape: str, maximum: int = 12) -> list[str]:
    vues: list[str] = []
    for ligne in etape.splitlines():
        texte = ligne.strip()[:220]
        if LIGNE_UTILE.search(ligne) and texte not in vues:
            vues.append(texte)
    return vues[:maximum]


def rouge_sur_main(depot: str, workflow: str) -> str:
    """Le dernier passage terminé du même workflow sur main : la PR n'y est peut-être pour rien."""
    try:
        runs = json.loads(gh_texte(["run", "list", "-R", f"{COMPTE}/{depot}", "--branch", "main", "--workflow", workflow,
                                    "-L", "5", "--json", "conclusion,createdAt"]))
    except RuntimeError as erreur:
        return f"état sur main inconnu ({erreur})"
    runs = [r for r in runs if r["conclusion"]]
    if not runs:
        return "jamais passé sur main"
    dernier = runs[0]
    return f"{'ROUGE' if dernier['conclusion'] in ECHECS else 'vert'} sur main le {dernier['createdAt'][:10]}"


def expliquer(dossier: Path, pr: dict) -> str:
    base = f"repos/{COMPTE}/{pr['depot']}"
    lignes = [f"\n## {cle(pr)}  {pr['titre']}"]
    controles = gh(f"{base}/commits/{pr['sha']}/check-runs?per_page=100&filter=latest")["check_runs"]
    for controle in [c for c in controles if c["conclusion"] in ECHECS]:
        job = re.search(r"/job/(\d+)", controle.get("details_url") or "")
        if not job:
            lignes.append(f"- {controle['name']} : pas un job Actions, {controle.get('html_url')}")
            continue
        try:
            workflow = gh(f"{base}/actions/jobs/{job[1]}")["workflow_name"]
            journal = propre(gh_texte(["api", f"{base}/actions/jobs/{job[1]}/logs"]))
        except RuntimeError as erreur:
            lignes.append(f"- {controle['name']} : journal illisible ({erreur})")
            continue
        fichier = dossier / "journaux" / f"{pr['depot']}-{pr['n']}-{job[1]}.log"
        fichier.parent.mkdir(parents=True, exist_ok=True)
        fichier.write_text(journal, encoding="utf-8")
        etape = etape_en_echec(journal)
        lignes.append(f"- {controle['name']} ({workflow}) : cause probable « {cause(etape)} », "
                      f"{rouge_sur_main(pr['depot'], workflow)}, journal {fichier.name}")
        lignes += [f"    {ligne}" for ligne in extrait(etape)]
    return "\n".join(lignes)


def rouges(dossier: Path) -> str:
    prs = [p for p in lire(dossier / "releve.json", "relever")["prs"] if p["classe"] == "rouge"]
    if not prs:
        return "Aucune PR de dépendances rouge."
    return f"{len(prs)} PR rouges" + "\n".join(en_parallele(lambda p: expliquer(dossier, p), prs))


def mesure(depot: str, run: int) -> dict | None:
    try:
        journal = propre(gh_texte(["run", "view", str(run), "-R", f"{COMPTE}/{depot}", "--log"]))
    except RuntimeError:
        return None
    total = re.findall(r"([\d.]+) kB\s+TOTAL gzip", journal)
    precharge = re.findall(r"([\d.]+) kB\s+PRÉCHARGÉ", journal)
    return {"total": float(total[-1]), "precharge": float(precharge[-1]) if precharge else None} if total else None


def mesurer(depot: str, n: int | None) -> str:
    """Poids lus dans les journaux : CI de la PR, et CI puis déploiement du même commit de main."""
    champs = "databaseId,workflowName,conclusion,headSha"
    liste_runs = lambda *a: json.loads(gh_texte(["run", "list", "-R", f"{COMPTE}/{depot}", *a, "--json", champs]))  # noqa: E731
    est_ci = lambda r: "ci" in re.split(r"\W+", r["workflowName"].lower())  # noqa: E731
    main_ = [r for r in liste_runs("--branch", "main", "--event", "push", "-L", "40") if r["conclusion"]]
    a_lire: dict[str, int] = {}
    if n:
        sha = gh(f"repos/{COMPTE}/{depot}/pulls/{n}")["head"]["sha"]
        for run in liste_runs("--commit", sha, "-L", "20"):  # Du plus récent au plus ancien.
            if est_ci(run):
                a_lire.setdefault("CI de la PR", run["databaseId"])
    for deploiement in main_:
        jumelle = next((r for r in main_ if est_ci(r) and r["headSha"] == deploiement["headSha"]), None)
        if "deploy" in deploiement["workflowName"].lower() and deploiement["conclusion"] == "success" and jumelle:
            a_lire |= {"CI de main": jumelle["databaseId"], "déploiement de main": deploiement["databaseId"]}
            break
    mesures = dict(zip(a_lire, en_parallele(lambda r: mesure(depot, r), list(a_lire.values()))))
    lignes = [f"{nom} : {m or 'pas de mesure dans le journal'}" for nom, m in mesures.items()]
    if all(mesures.get(c) for c in ("CI de main", "déploiement de main")):
        for poids in ("total", "precharge"):
            deploye, ci = mesures["déploiement de main"][poids], mesures["CI de main"][poids]
            if deploye is not None and ci is not None:
                lignes.append(f"écart déploiement moins CI, {poids} : {deploye - ci:+.1f} kB")
    return "\n".join(lignes) or "Aucun passage à mesurer."


def message(pr: dict, ajouts: list[str]) -> tuple[str, str]:
    """Sujet et corps du squash, écrits d'après la PR."""
    jour = datetime.fromisoformat(pr["ouverte_le"].replace("Z", "+00:00")).strftime("%d/%m/%Y")
    genre = "fix" if pr["titre"].startswith("fix") else "chore"
    montees = pr["paquets"]
    noms = ", ".join(f"{m['nom']} {m['a']}" for m in montees)
    if len(montees) > 1 or not montees:
        propre_ = re.sub(r"^\w+(\([^)]*\))?!?: (?:update|bump) ", "", pr["titre"])
        sujet = f"{genre}(deps): lot {propre_} du {jour[:5]}" if montees else pr["titre"]
        corps = f"Lot ouvert le {jour} : {noms}." if montees else f"Montée proposée le {jour} : {propre_}."
    else:
        m = montees[0]
        sujet = f"{genre}(deps): {m['nom']} {m['a']}"
        corps = f"{m['nom']} de {m['de']} à {m['a']}, PR ouverte le {jour}."
    if pr["rupture"]:
        corps += " Annoncée comme rupture, acceptée par le propriétaire."
    corps = textwrap.fill(corps, 72, break_long_words=False, break_on_hyphens=False)
    if ajouts:
        corps += "\n\nAjouté à la main pour que la CI passe :\n" + "\n".join(f"- {a}" for a in ajouts)
    return sujet, corps


def est_reparation(pr: dict, reparations: set[str]) -> bool:
    """Une PR ouverte par le tour, nommée par l'appelant : elle passe les mêmes contrôles que les autres."""
    return (cle(pr) in reparations and pr["classe"] == "hors-tour" and not pr["brouillon"]
            and pr["ci"] == "VERT" and pr["etat"] in ("clean", "unstable"))


def composer(prs: list[dict], exclues: set[str], arbitrees: set[str], reparations: set[str]) -> tuple[list[dict], list[dict]]:
    """Les PR de la vague, et celles qui attendent la suivante parce qu'elles touchent les mêmes fichiers."""
    rang = lambda p: (-1 if cle(p) in reparations else 0 if "(mineur-and-patch)" in p["branche"] else 2 if p["rupture"] else 1, p["n"])  # noqa: E731
    pris: dict[str, set[str]] = {}
    choisies, reportees = [], []
    for pr in sorted(prs, key=lambda p: (p["depot"], rang(p))):
        prete = (pr["classe"] == "prete" or pr["classe"] == "a-arbitrer" and cle(pr) in arbitrees
                 or est_reparation(pr, reparations))
        if not prete or {cle(pr), pr["depot"]} & exclues:
            continue
        fichiers = pris.setdefault(pr["depot"], set())
        if fichiers & set(pr["fichiers"]):
            reportees.append(pr)
            continue
        fichiers.update(pr["fichiers"])
        choisies.append(pr)
    return choisies, reportees


def commits_de(pr: dict) -> list[str]:
    commits = gh(f"repos/{COMPTE}/{pr['depot']}/pulls/{pr['n']}/commits?per_page=100")
    return [c["commit"]["message"] for c in commits]


def commits_a_la_main(messages: list[str]) -> list[str]:
    sujets = [m.splitlines()[0] for m in messages]
    return [s for s in sujets if not re.match(r"(\w+\(deps[^)]*\)!?: (update|bump|pin|lock file maintenance|roll back)|Merge )", s)]


def vague(dossier: Path, exclues: set[str], arbitrees: set[str], reparations: set[str]) -> str:
    releve = lire(dossier / "releve.json", "relever")
    connues = {cle(p) for p in releve["prs"]} | {p["depot"] for p in releve["prs"]}
    if inconnues := (exclues | arbitrees | reparations) - connues:
        raise Refus(f"absentes du relevé : {', '.join(sorted(inconnues))}")
    choisies, reportees = composer(releve["prs"], exclues, arbitrees, reparations)
    prises = {cle(p) for p in choisies + reportees}
    absentes = [f"  {cle(p)}  classée {p['classe']}, CI {p['ci']}, état {p['etat']}" for p in releve["prs"]
                if cle(p) in (arbitrees | reparations) - prises]
    alerte = ["", "ATTENTION, nommées mais pas prêtes, hors de la vague :", *absentes] if absentes else []
    if not choisies:
        return "\n".join(["Aucune PR prête : rien à fusionner.", *alerte])
    for pr, messages in zip(choisies, en_parallele(commits_de, choisies)):
        if cle(pr) in reparations:
            pr["sujet"], pr["corps"] = pr["titre"], messages[0].partition("\n")[2].strip()
        else:
            pr["sujet"], pr["corps"] = message(pr, commits_a_la_main(messages))
        if SIGNATURE.search(pr["sujet"] + pr["corps"]):
            raise Refus(f"{cle(pr)} : le message contient une signature d'assistant, corriger ou passer par --exclure")
    numero = 1 + max([int(f.stem.split("-")[1]) for f in dossier.glob("vague-*.json")], default=0)
    ecrire(dossier / f"vague-{numero}.json", {"preparee": maintenant(), "releve": releve["genere"],
                                              "fusionnees_depuis": None, "resultats": {}, "prs": choisies})
    lignes = [f"Vague {numero} : {len(choisies)} PR sur {len({p['depot'] for p in choisies})} dépôts, rien n'est fusionné"]
    lignes += [f"  {cle(p)}  {p['sujet']}" for p in choisies]
    if reportees:
        lignes += ["", "Vague suivante, mêmes fichiers qu'une PR de celle-ci :"] + [f"  {cle(p)}" for p in reportees]
    commande = f'python "{Path(__file__).resolve().as_posix()}" fusionner "{dossier.resolve().as_posix()}" {numero}'
    return "\n".join(lignes + alerte + ["", "Commande du propriétaire :", commande])


def fusionner_une(pr: dict) -> str:
    base = f"repos/{COMPTE}/{pr['depot']}"
    actuelle = lire_pr(pr["depot"], pr["n"])
    if actuelle["state"] != "open":
        return "déjà fermée ou fusionnée"
    if actuelle["head"]["sha"] != pr["sha"]:
        return "sautée, la branche a bougé depuis le relevé"
    if actuelle["mergeable_state"] not in ("clean", "unstable"):
        return f"sautée, état {actuelle['mergeable_state']}"
    # Un contrôle non obligatoire relancé depuis le relevé peut être devenu rouge sur le même commit.
    ci, rouges_ = etat_ci(gh(f"{base}/commits/{pr['sha']}/check-runs?per_page=100")["check_runs"],
                          gh(f"{base}/commits/{pr['sha']}/status")["statuses"])
    if ci != "VERT":
        return f"sautée, CI {ci} {', '.join(rouges_)}".rstrip()
    demande = {"merge_method": "squash", "sha": pr["sha"], "commit_title": f"{pr['sujet']} (#{pr['n']})",
               "commit_message": pr["corps"]}
    try:
        gh_texte(["api", "-X", "PUT", f"{base}/pulls/{pr['n']}/merge", "--input", "-"], json.dumps(demande))
    except RuntimeError as erreur:
        return f"refusée par GitHub : {erreur}"
    try:
        gh_texte(["api", "-X", "DELETE", f"{base}/git/refs/heads/{pr['branche']}"])
    except RuntimeError:
        pass  # Le dépôt supprime déjà la branche à la fusion.
    return "FUSIONNÉE"


def fusionner(dossier: Path, numero: int) -> str:
    if not sys.stdin.isatty():
        raise Refus("fusionner est réservée au propriétaire, dans son terminal")
    fichier = dossier / f"vague-{numero}.json"
    donnees = lire(fichier, "vague")
    prs = donnees["prs"]
    print(f"Vague {numero} : {len(prs)} PR vont être fusionnées dans main, les applications seront redéployées.")
    if input("Taper « oui » pour continuer : ").strip().lower() != "oui":
        raise Refus("rien n'a été fusionné")
    donnees["fusionnees_depuis"] = donnees["fusionnees_depuis"] or maintenant()
    ecrire(fichier, donnees)
    faites = 0
    for pr in prs:
        resultat = fusionner_une(pr)
        faites += resultat == "FUSIONNÉE"
        print(f"{cle(pr)} : {resultat}", flush=True)
        donnees.setdefault("resultats", {})[cle(pr)] = resultat
        ecrire(fichier, donnees)
        time.sleep(PAUSE_FUSION_S)
    return f"{faites} fusionnées sur {len(prs)}"


def etat_main(depot: str, depuis: str) -> tuple[list[str], list[str]]:
    """Ce qui est rouge et ce qui n'a pas fini sur main. Un vert d'avant la fusion ne prouve rien."""
    runs = json.loads(gh_texte(["run", "list", "-R", f"{COMPTE}/{depot}", "--branch", "main", "-L", "60", "--json",
                                "workflowName,status,conclusion,createdAt,databaseId"]))
    derniers: dict[str, dict] = {}
    for run in sorted(runs, key=lambda r: r["createdAt"]):
        derniers[run["workflowName"]] = run
    rouges_, en_attente = [], []
    for r in derniers.values():
        ligne = f"{depot}  {r['workflowName']}  {r['createdAt'][:16]}  run {r['databaseId']}"
        if r["status"] != "completed":
            en_attente.append(f"EN COURS  {ligne}")
        elif r["conclusion"] not in BONS:
            rouges_.append(f"ROUGE  {ligne}" + ("  (déjà rouge avant la vague)" if r["createdAt"] < depuis else ""))
    if not any(r["createdAt"] >= depuis for r in runs):
        en_attente.append(f"PAS DÉMARRÉ  {depot}  aucun workflow depuis la fusion")
    return rouges_, en_attente


def apres(dossier: Path, numero: int | None) -> tuple[int, str]:
    if numero is None:
        lancees = [f for f in dossier.glob("vague-*.json") if lire(f, "vague")["fusionnees_depuis"]]
        if not lancees:
            raise Refus("aucune vague n'a été fusionnée")
        numero = max(int(f.stem.split("-")[1]) for f in lancees)
    donnees = lire(dossier / f"vague-{numero}.json", "vague")
    if not donnees["fusionnees_depuis"]:
        raise Refus(f"la vague {numero} n'a pas été fusionnée")
    resultats = donnees.get("resultats") or {}
    faites = [p for p in donnees["prs"] if resultats.get(cle(p), "FUSIONNÉE") == "FUSIONNÉE"]
    depots = sorted({p["depot"] for p in faites})
    etats = en_parallele(lambda d: etat_main(d, donnees["fusionnees_depuis"]), depots)
    lignes = [f"Vague {numero} : {len(faites)} PR fusionnées sur {len(donnees['prs'])}" if resultats
              else f"Vague {numero} : résultats de la fusion non enregistrés, tous ses dépôts sont contrôlés"]
    lignes += [f"NON FUSIONNÉE  {c}  {r}" for c, r in resultats.items() if r != "FUSIONNÉE"]
    rouges_ = [ligne for bloc, _ in etats for ligne in bloc]
    en_attente = [ligne for _, bloc in etats for ligne in bloc]
    lignes += rouges_ + en_attente
    lignes.append(f"{sum(not a and not b for a, b in etats)} dépôts sur {len(depots)} tout verts sur main")
    return (1 if rouges_ else 3 if en_attente else 0), "\n".join(lignes)


def main(argv: list[str] | None = None) -> int:
    for flux in (sys.stdout, sys.stderr):
        if hasattr(flux, "reconfigure"):
            flux.reconfigure(encoding="utf-8")
    analyseur = argparse.ArgumentParser(description="Tour de réparation du parc")
    commandes = analyseur.add_subparsers(dest="commande", required=True)
    for nom in ("relever", "rouges", "vague", "fusionner", "apres"):
        c = commandes.add_parser(nom)
        c.add_argument("dossier", type=Path)
        if nom == "vague":
            c.add_argument("--exclure")
            c.add_argument("--arbitrees")
            c.add_argument("--reparations")
        if nom in ("fusionner", "apres"):
            c.add_argument("numero", type=int, nargs=None if nom == "fusionner" else "?")
    c = commandes.add_parser("mesurer")
    c.add_argument("depot")
    c.add_argument("numero", type=int, nargs="?")
    a = analyseur.parse_args(argv)
    code = 0
    try:
        if a.commande == "relever":
            texte = relever(a.dossier)
        elif a.commande == "rouges":
            texte = rouges(a.dossier)
        elif a.commande == "mesurer":
            texte = mesurer(a.depot, a.numero)
        elif a.commande == "vague":
            texte = vague(a.dossier, liste(a.exclure), liste(a.arbitrees), liste(a.reparations))
        elif a.commande == "fusionner":
            texte = fusionner(a.dossier, a.numero)
        else:
            code, texte = apres(a.dossier, a.numero)
    except (Refus, RuntimeError) as erreur:
        print(f"REFUS : {erreur}")
        return 2
    print(texte)
    return code


if __name__ == "__main__":
    sys.exit(main())
