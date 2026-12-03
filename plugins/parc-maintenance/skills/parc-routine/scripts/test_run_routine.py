#!/usr/bin/env python3
"""Tests de run_routine.py avec un faux Claude Code. Utilisation : python test_run_routine.py"""

from __future__ import annotations

import contextlib
import io
import json
import shlex
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run_routine  # noqa: E402

FAUX_CLAUDE = r'''
import json, sys
mode, trace = sys.argv[1], sys.argv[2]
sys.stdin.reconfigure(encoding="utf-8")
with open(trace, "w", encoding="utf-8") as f:
    json.dump({"argv": sys.argv[3:], "stdin": sys.stdin.read()}, f)
if mode == "ras":
    print(json.dumps({"type": "result", "result": "RAS : aucun sujet critique ni attention\n\nRien.", "total_cost_usd": 0.12}))
elif mode == "alerte":
    print(json.dumps({"type": "result", "result": "\nALERTE : 2 sujets critiques ou attention\n\n- a\n- b", "total_cost_usd": 0.31}))
elif mode == "sans-tete":
    print(json.dumps({"type": "result", "result": "Voici le point du jour.", "total_cost_usd": 0.2}))
elif mode == "texte":
    print("RAS : sortie texte")
elif mode == "erreur-json":
    print(json.dumps({"type": "result", "is_error": True, "result": "budget dépassé", "total_cost_usd": 1.5}))
else:
    print("plantage", file=sys.stderr)
    sys.exit(7)
'''


class Routine(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.base = Path(self.tmp.name)
        self.faux = self.base / "faux_claude.py"
        self.faux.write_text(FAUX_CLAUDE, encoding="utf-8")
        self.trace = self.base / "argv.json"
        self.sortie = self.base / "rapports"

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def lancer(self, mode: str, *extra: str, routine: str = "triage-quotidien") -> tuple[int, str]:
        claude = f"{Path(sys.executable).as_posix()} {self.faux.as_posix()} {mode} {self.trace.as_posix()}"
        sortie = io.StringIO()
        with contextlib.redirect_stdout(sortie):
            code = run_routine.main([
                "--routine", routine, "--sortie", str(self.sortie), "--claude", claude, "--date", "2026-12-03", *extra,
            ])
        return code, sortie.getvalue()

    def journal(self) -> list[dict]:
        lignes = (self.sortie / run_routine.JOURNAL).read_text(encoding="utf-8").splitlines()
        return [json.loads(ligne) for ligne in lignes]

    def test_ras(self) -> None:
        code, texte = self.lancer("ras")
        self.assertEqual(code, 0)
        rapport = self.sortie / "2026-12-03-triage-quotidien.md"
        self.assertTrue(rapport.read_text(encoding="utf-8").startswith("RAS :"))
        entree = self.journal()[0]
        self.assertEqual((entree["code"], entree["cout_usd"], entree["skill"]), (0, 0.12, "parc-triage"))
        self.assertIn("RAS : aucun sujet", texte)

    def test_alerte_et_journal_cumule(self) -> None:
        self.lancer("ras")
        code, _ = self.lancer("alerte")
        self.assertEqual(code, 1)
        self.assertEqual([e["code"] for e in self.journal()], [0, 1])
        self.assertEqual(self.journal()[1]["tete"], "ALERTE : 2 sujets critiques ou attention")

    def test_reponse_sans_tete(self) -> None:
        code, texte = self.lancer("sans-tete")
        self.assertEqual(code, 4)
        self.assertIn("À VÉRIFIER", texte)
        self.assertTrue((self.sortie / "2026-12-03-triage-quotidien.md").exists())

    def test_sortie_texte_acceptee(self) -> None:
        self.assertEqual(self.lancer("texte")[0], 0)
        self.assertIsNone(self.journal()[0]["cout_usd"])

    def test_echecs(self) -> None:
        code, _ = self.lancer("plantage")
        self.assertEqual(code, 3)
        self.assertIn("plantage", (self.sortie / "2026-12-03-triage-quotidien.erreur.txt").read_text(encoding="utf-8"))
        code, _ = self.lancer("erreur-json")
        self.assertEqual(code, 3)
        self.assertEqual([e["code"] for e in self.journal()], [3, 3])
        self.assertEqual(self.journal()[1]["cout_usd"], 1.5)

    def test_commande_lecture_seule(self) -> None:
        self.lancer("ras", "--budget", "1.5", "--modele", "sonnet", routine="ci-rouges")
        trace = json.loads(self.trace.read_text(encoding="utf-8"))
        argv, demande = trace["argv"], trace["stdin"]
        self.assertEqual(argv[0], "-p")
        self.assertEqual(argv[argv.index("--permission-mode") + 1], "dontAsk")
        self.assertEqual(argv[argv.index("--output-format") + 1], "json")
        self.assertEqual(argv[argv.index("--max-turns") + 1], "60")
        self.assertEqual(argv[argv.index("--max-budget-usd") + 1], "1.5")
        permis = argv[argv.index("--allowedTools") + 1:]
        interdits = argv[argv.index("--disallowedTools") + 1: argv.index("--allowedTools")]
        self.assertEqual(permis, run_routine.OUTILS_PERMIS)
        self.assertTrue({"Write", "Edit", "Agent"} <= set(interdits))
        self.assertFalse(any(p == "Bash" or p.startswith("Bash(gh api") for p in permis))
        self.assertNotIn(demande, argv)
        self.assertIn("\n", demande)
        self.assertIn("skill ci-failure-diagnostic", demande)
        self.assertIn("« ALERTE : <n> workflows rouges, <g> causes »", demande)
        self.assertIn("2026-12-03", demande)

    def test_afficher_commande_ne_lance_rien(self) -> None:
        sortie = io.StringIO()
        with contextlib.redirect_stdout(sortie):
            code = run_routine.main(["--routine", "alertes-securite", "--sortie", str(self.sortie), "--afficher-commande"])
        self.assertEqual(code, 0)
        premiere = sortie.getvalue().splitlines()[0]
        self.assertIn("claude", Path(shlex.split(premiere)[0]).name.lower())
        self.assertIn("--- demande, passée sur l'entrée standard ---", sortie.getvalue())
        self.assertFalse(self.sortie.exists())

    def test_resoudre_garde_un_chemin_et_cherche_un_nom(self) -> None:
        self.assertEqual(run_routine.resoudre("/opt/claude/bin/claude --x"), ["/opt/claude/bin/claude", "--x"])
        python = Path(sys.executable).stem
        self.assertTrue(Path(run_routine.resoudre(python)[0]).is_absolute())
        self.assertEqual(run_routine.resoudre("commande-qui-n-existe-pas"), ["commande-qui-n-existe-pas"])

    def test_configuration_invalide(self) -> None:
        sortie = io.StringIO()
        with contextlib.redirect_stdout(sortie):
            self.assertEqual(run_routine.main(["--routine", "inconnue", "--sortie", str(self.sortie)]), 2)
            self.assertEqual(run_routine.main(["--routine", "ci-rouges"]), 2)
            self.assertEqual(run_routine.main(["--routine", "ci-rouges", "--sortie", "x", "--plugin-dir", str(self.base)]), 2)
            self.assertEqual(run_routine.main(["--routine", "ci-rouges", "--sortie", "x", "--budget", "0"]), 2)
            casse = self.base / "casse.json"
            casse.write_text('[{"nom": "x"}]', encoding="utf-8")
            self.assertEqual(run_routine.main(["--lister", "--routines", str(casse)]), 2)
        self.assertIn("champs manquants", sortie.getvalue())

    def test_lister_et_routines_livrees(self) -> None:
        sortie = io.StringIO()
        with contextlib.redirect_stdout(sortie):
            self.assertEqual(run_routine.main(["--lister"]), 0)
        routines = run_routine.charger_routines(run_routine.ROUTINES)
        self.assertEqual(set(routines), {"triage-quotidien", "ci-rouges", "alertes-securite", "prs-en-attente"})
        for routine in routines.values():
            self.assertTrue(routine["alerte"].startswith("ALERTE :") and routine["ras"].startswith("RAS :"))
            self.assertIn(routine["skill"], sortie.getvalue())


if __name__ == "__main__":
    unittest.main()
