#!/usr/bin/env python3
"""Tests de tour.py, sans réseau. Utilisation : python test_tour.py"""

from __future__ import annotations

import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tour  # noqa: E402

NPM = "renovate/npm-(mineur-and-patch)"


def pr(depot: str = "miss-demo", n: int = 1, **champs) -> dict:
    fiche = {"depot": depot, "n": n, "titre": "fix(deps): update npm (mineur & patch)", "branche": NPM, "sha": f"sha{n}",
             "ouverte_le": "2026-12-19T10:00:00Z", "brouillon": False, "ci": "VERT", "rouges": [], "etat": "clean",
             "fichiers": ["package.json", "package-lock.json"], "paquets": [], "rupture": False} | champs
    return fiche | {"classe": champs.get("classe") or tour.classer(fiche)}


def controle(conclusion: str | None, nom: str = "CI") -> dict:
    return {"name": nom, "status": "completed" if conclusion else "in_progress", "conclusion": conclusion}


def lancer(*args: str) -> tuple[int, str]:
    sortie = io.StringIO()
    with contextlib.redirect_stdout(sortie):
        code = tour.main([str(a) for a in args])
    return code, sortie.getvalue()


class Lecture(unittest.TestCase):
    def test_paquets_de_renovate_et_de_dependabot(self) -> None:
        renovate = ("| Package | Change |\n|---|---|\n"
                    "| [vite](https://vite.dev) ([source](https://x)) | [`^8.4.2` → `^8.4.4`](https://y) |")
        self.assertEqual(tour.paquets(renovate), [{"nom": "vite", "de": "8.4.2", "a": "8.4.4"}])
        dependabot = "| Package | From | To |\n| --- | --- | --- |\n| [jsdom](https://x) | `31.2.0` | `31.3.0` |"
        self.assertEqual(tour.paquets(dependabot), [{"nom": "jsdom", "de": "31.2.0", "a": "31.3.0"}])
        self.assertEqual(tour.paquets(None), [])

    def test_rupture(self) -> None:
        m = lambda de, a: [{"nom": "x", "de": de, "a": a}]  # noqa: E731
        self.assertTrue(tour.rupture(m("2.2.0", "3.1.0"), "update x"))
        self.assertTrue(tour.rupture(m("0.7.2", "0.8.0"), "update x"))
        self.assertTrue(tour.rupture(m("11.0.10", "11.0.19"), "chore(deps): update dependency x to v11"))
        self.assertFalse(tour.rupture(m("0.7.25", "0.7.30"), "update x to ^0.7.30"))
        self.assertFalse(tour.rupture(m("26.15.0", "26.15.1"), "chore(deps): update node.js to v26.15.1"))

    def test_etat_ci(self) -> None:
        self.assertEqual(tour.etat_ci([controle("success"), controle("failure", "e2e")], []), ("ROUGE", ["e2e"]))
        self.assertEqual(tour.etat_ci([controle("success"), controle(None)], [])[0], "EN_COURS")
        self.assertEqual(tour.etat_ci([controle("success"), controle("skipped")], [])[0], "VERT")
        # Bugbot seul ne vaut pas une CI.
        self.assertEqual(tour.etat_ci([controle("success", "Cursor Bugbot")], [])[0], "AUCUN")
        self.assertEqual(tour.etat_ci([controle("success")], [{"context": "vercel", "state": "failure"}]),
                         ("ROUGE", ["vercel"]))

    def test_classes(self) -> None:
        attendues = {
            "prete": {}, "rouge": {"ci": "ROUGE", "etat": "blocked"}, "conflit": {"etat": "dirty"},
            "en-retard": {"etat": "behind"}, "en-cours": {"etat": "unknown"}, "sans-controle": {"ci": "AUCUN"},
            "bloquee": {"etat": "blocked"}, "a-arbitrer": {"rupture": True},
        }
        for classe, champs in attendues.items():
            self.assertEqual(pr(**champs)["classe"], classe)
        self.assertEqual(pr(branche="feat/nouveau")["classe"], "hors-tour")
        self.assertEqual(pr(brouillon=True)["classe"], "hors-tour")
        # Rouge et en conflit : c'est le conflit qu'il faut traiter.
        self.assertEqual(pr(ci="ROUGE", etat="dirty")["classe"], "conflit")

    def test_pr_fermee_pendant_le_releve(self) -> None:
        element = {"repository_url": "https://api.github.com/repos/o/miss-demo", "number": 1}
        with mock.patch.object(tour, "lire_pr", return_value={"state": "closed"}):
            self.assertIsNone(tour.relever_pr(element))

    def test_cause_lue_dans_la_seule_etape_en_echec(self) -> None:
        journal = ("##[group]Run npm ci\n1 critical severity vulnerability\n[budget] ❌ leurre\n"
                   "##[group]Run npm test\n✔ le budget dépasse sa borne\nnot ok 3 - les épingles sont égales\n"
                   "##[error]Process completed with exit code 1.\n##[group]Run après\n# npm audit report")
        etape = tour.etape_en_echec(journal)
        self.assertEqual(tour.cause(etape), "tests")
        self.assertEqual(tour.extrait(etape), ["not ok 3 - les épingles sont égales"])
        self.assertEqual(tour.cause("# npm audit report\nvite"), "audit")
        self.assertEqual(tour.cause("[budget] ❌ total 540 > 532"), "budget")
        self.assertEqual(tour.cause("rien de connu"), "à lire")

    def test_journal_nettoye(self) -> None:
        self.assertEqual(tour.propre("2026-12-19T10:00:00.123Z \x1b[31mFAIL\x1b[0m a"), "FAIL a")


class Vagues(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.d = Path(self.tmp.name) / "_sujet-test"
        self.mains = mock.patch.object(tour, "commits_de", return_value=[]).start()

    def tearDown(self) -> None:
        mock.patch.stopall()
        self.tmp.cleanup()

    def releve(self, *prs: dict) -> None:
        tour.ecrire(self.d / "releve.json", {"genere": "2026-12-22T00:00:00Z", "prs": list(prs)})

    def choisies(self, numero: int = 1) -> list[str]:
        return [tour.cle(p) for p in json.loads((self.d / f"vague-{numero}.json").read_text(encoding="utf-8"))["prs"]]

    def test_jamais_deux_pr_sur_le_meme_fichier(self) -> None:
        self.releve(pr(n=1, branche="renovate/x-1.x"), pr(n=2), pr(n=3, branche="renovate/node-26.x", fichiers=[".nvmrc"]),
                    pr("miss-autre", 4))
        code, texte = lancer("vague", self.d)
        self.assertEqual(code, 0)
        # Le lot npm passe avant la montée isolée, qui attend la vague suivante.
        self.assertEqual(self.choisies(), ["miss-autre#4", "miss-demo#2", "miss-demo#3"])
        self.assertIn("miss-demo#1", texte.split("Vague suivante")[1])
        self.assertIn("rien n'est fusionné", texte)

    def test_rupture_et_exclusion(self) -> None:
        self.releve(pr(n=1, rupture=True), pr("miss-autre", 2), pr("miss-rouge", 3, ci="ROUGE"))
        lancer("vague", self.d)
        self.assertEqual(self.choisies(), ["miss-autre#2"])
        lancer("vague", self.d, "--arbitrees", "miss-demo#1", "--exclure", "miss-autre#2")
        self.assertEqual(self.choisies(2), ["miss-demo#1"])
        # Arbitrer ne rend pas verte une PR rouge, et la sortie le dit. Un dépôt entier s'exclut par son nom.
        texte = lancer("vague", self.d, "--arbitrees", "miss-rouge#3", "--exclure", "miss-autre")[1]
        self.assertIn("Aucune PR prête", texte)
        self.assertIn("miss-rouge#3  classée rouge", texte)
        self.assertEqual(lancer("vague", self.d, "--exclure", "miss-inconnue#9")[0], 2)

    def test_reparation_ouverte_par_le_tour(self) -> None:
        soin = pr(n=9, branche="fix/audit", titre="fix(deps): vite 8.4.4", fichiers=["package-lock.json"])
        self.releve(pr(n=1), soin, pr(n=8, branche="feat/x", ci="ROUGE", fichiers=["a"]))
        self.mains.return_value = ["fix(deps): vite 8.4.4\n\nPourquoi."]
        lancer("vague", self.d)
        self.assertEqual(self.choisies(), ["miss-demo#1"])
        # Nommée, elle passe devant le lot ; rouge, elle n'entre pas.
        lancer("vague", self.d, "--reparations", "miss-demo#9,miss-demo#8")
        self.assertEqual(self.choisies(2), ["miss-demo#9"])
        faite = json.loads((self.d / "vague-2.json").read_text(encoding="utf-8"))["prs"][0]
        self.assertEqual((faite["sujet"], faite["corps"]), ("fix(deps): vite 8.4.4", "Pourquoi."))

    def test_commits_a_la_main(self) -> None:
        messages = ["fix(deps): update npm (mineur & patch)", "Merge branch 'main'", "fix(tests): écran\n\nPourquoi."]
        self.assertEqual(tour.commits_a_la_main(messages), ["fix(tests): écran"])

    def test_messages(self) -> None:
        un = pr(paquets=[{"nom": "vite", "de": "8.4.2", "a": "8.4.4"}])
        self.assertEqual(tour.message(un, []), ("fix(deps): vite 8.4.4", "vite de 8.4.2 à 8.4.4, PR ouverte le 19/12/2026."))
        deux = pr(paquets=[{"nom": "a", "de": "1.0.0", "a": "1.0.1"}, {"nom": "b", "de": "2.0.0", "a": "2.1.0"}])
        sujet, corps = tour.message(deux, ["fix(tests): écran de 1024 px"])
        self.assertEqual(sujet, "fix(deps): lot npm (mineur & patch) du 19/12")
        self.assertIn("a 1.0.1, b 2.1.0", corps)
        self.assertIn("- fix(tests): écran de 1024 px", corps)

    def test_signature_refusee(self) -> None:
        self.mains.return_value = ["fix: x\n\nCo-Authored-By: Robot"]
        self.releve(pr(branche="fix/x"))
        self.assertEqual(lancer("vague", self.d, "--reparations", "miss-demo#1")[0], 2)
        self.assertFalse((self.d / "vague-1.json").exists())

    def test_releve_absent_et_dossier_dans_un_depot(self) -> None:
        self.assertEqual(lancer("vague", self.d)[0], 2)
        (Path(self.tmp.name) / ".git").mkdir()
        self.assertEqual(lancer("relever", self.d)[0], 2)

    def test_fusionner_exige_un_terminal_et_un_oui(self) -> None:
        self.releve(pr())
        lancer("vague", self.d)
        with mock.patch.object(tour, "gh_texte") as reseau, mock.patch.object(tour.sys, "stdin") as entree:
            entree.isatty.return_value = False
            code, texte = lancer("fusionner", self.d, "1")
            self.assertEqual(code, 2)
            self.assertIn("réservée au propriétaire", texte)
            entree.isatty.return_value = True
            with mock.patch("builtins.input", return_value=""):
                self.assertEqual(lancer("fusionner", self.d, "1")[0], 2)
            reseau.assert_not_called()

    def test_fusion_epinglee_au_sha_du_releve(self) -> None:
        fiche = pr() | {"sujet": "s", "corps": "c"}
        actuelle = {"state": "open", "head": {"sha": "autre"}, "mergeable_state": "clean"}
        ci = {"check_runs": [controle("failure", "e2e")], "statuses": []}
        with (mock.patch.object(tour, "lire_pr", return_value=actuelle), mock.patch.object(tour, "gh", return_value=ci),
              mock.patch.object(tour, "gh_texte") as reseau):
            self.assertIn("a bougé", tour.fusionner_une(fiche))
            reseau.assert_not_called()
            actuelle["head"]["sha"] = "sha1"
            self.assertEqual(tour.fusionner_une(fiche), "sautée, CI ROUGE e2e")
            reseau.assert_not_called()
            ci["check_runs"] = [controle("success")]
            self.assertEqual(tour.fusionner_une(fiche), "FUSIONNÉE")
            demande = json.loads(reseau.call_args_list[0].args[1])
            self.assertEqual((demande["sha"], demande["merge_method"], demande["commit_title"]), ("sha1", "squash", "s (#1)"))

    def test_fusionner_enregistre_les_resultats(self) -> None:
        self.releve(pr(n=1), pr("miss-autre", 2))
        lancer("vague", self.d)
        with (mock.patch.object(tour.sys, "stdin"), mock.patch("builtins.input", return_value="oui"),
              mock.patch.object(tour.time, "sleep"),
              mock.patch.object(tour, "fusionner_une", side_effect=["FUSIONNÉE", "sautée, état dirty"])):
            code, texte = lancer("fusionner", self.d, "1")
        self.assertEqual(code, 0)
        self.assertIn("1 fusionnées sur 2", texte)
        donnees = json.loads((self.d / "vague-1.json").read_text(encoding="utf-8"))
        self.assertEqual(donnees["resultats"], {"miss-autre#2": "FUSIONNÉE", "miss-demo#1": "sautée, état dirty"})

    def test_apres(self) -> None:
        self.releve(pr())
        lancer("vague", self.d)
        self.assertEqual(lancer("apres", self.d)[0], 2)  # Pas encore fusionnée.
        fichier = self.d / "vague-1.json"
        tour.ecrire(fichier, json.loads(fichier.read_text(encoding="utf-8")) | {"fusionnees_depuis": "2026-12-22T00:00:00Z"})
        lancer("vague", self.d)  # Une vague 2 préparée ne détourne pas le contrôle de la 1.
        run = {"workflowName": "Deploy", "status": "completed", "conclusion": "success",
               "createdAt": "2026-12-22T00:05:00Z", "databaseId": 1}
        avant = "2026-12-21T00:00:00Z"
        cas = [
            ([run, run | {"conclusion": "failure", "createdAt": avant}], 0, "1 dépôts sur 1"),
            ([run | {"conclusion": "failure"}], 1, "ROUGE"),
            ([run | {"status": "in_progress", "conclusion": ""}], 3, "EN COURS"),
            # Vert, mais d'avant la fusion : ne prouve rien.
            ([run | {"createdAt": avant}], 3, "PAS DÉMARRÉ"),
            ([run, run | {"workflowName": "Audit", "conclusion": "failure", "createdAt": avant}], 1, "déjà rouge avant"),
        ]
        for runs, attendu, mot in cas:
            with mock.patch.object(tour, "gh_texte", return_value=json.dumps(runs)):
                code, texte = lancer("apres", self.d)
            self.assertEqual(code, attendu, texte)
            self.assertIn(mot, texte)


if __name__ == "__main__":
    unittest.main()
