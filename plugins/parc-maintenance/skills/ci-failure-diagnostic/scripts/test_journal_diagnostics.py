#!/usr/bin/env python3
"""Tests de journal_diagnostics.py. Utilisation : python test_journal_diagnostics.py"""

from __future__ import annotations

import contextlib
import io
import json
import re
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import journal_diagnostics as jd  # noqa: E402

LIGNE = "2026-11-28T06:31:02.1234567Z npm error code EALLOWGIT npm error git dependency github:mister-guiiug/dev-pwa-config#a1b2c3d not allowed"


def lancer(*args: str) -> tuple[int, str]:
    sortie = io.StringIO()
    with contextlib.redirect_stdout(sortie):
        code = jd.main([str(a) for a in args])
    return code, sortie.getvalue()


class Journal(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.journal = Path(self.tmp.name) / "_diagnostics" / "diagnostics.jsonl"

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def noter(self, signature: str = LIGNE, depot: str = "miss-a", niveau: str = "etablie") -> str:
        code, texte = lancer("noter", "--journal", self.journal, "--depot", depot, "--signature", signature,
                             "--cause", "npx github: sans --allow-git=root", "--classe", "configuration",
                             "--niveau", niveau, "--action", "placer --allow-git=root avant le paquet")
        self.assertEqual(code, 0)
        return re.search(r"Diagnostic (\w+) noté", texte).group(1)

    def test_normaliser_retire_ce_qui_change(self) -> None:
        autre = "2026-12-02T09:00:00Z npm error code EALLOWGIT npm error git dependency github:mister-guiiug/dev-pwa-config#ffee998 not allowed"
        self.assertEqual(jd.normaliser(LIGNE), jd.normaliser(autre))
        self.assertIn("eallowgit", jd.normaliser(LIGNE))
        self.assertEqual(jd.normaliser("échec dans /home/runner/work/app/src/main.ts:42"), "échec dans main.ts :")

    def test_noter_puis_chercher(self) -> None:
        self.assertEqual(lancer("chercher", "--journal", self.journal, "x")[0], 1)
        ident = self.noter()
        self.assertTrue(self.journal.is_file())
        code, texte = lancer("chercher", "--journal", self.journal,
                             "npm error code EALLOWGIT npm error git dependency github:mister-guiiug/dev-pwa-config#0000000 not allowed")
        self.assertEqual(code, 0)
        self.assertIn(f"{ident} [non tranché", texte)
        self.assertIn("placer --allow-git=root", texte)
        self.assertEqual(lancer("chercher", "--journal", self.journal, "Error: Process completed with exit code 137 out of memory")[0], 1)

    def test_confirmes_d_abord_et_vraie_cause_des_infirmes(self) -> None:
        a = self.noter(depot="miss-a")
        b = self.noter(depot="miss-b")
        lancer("confirmer", "--journal", self.journal, a, "--verdict", "infirme", "--cause-reelle", "registre npm en panne")
        lancer("confirmer", "--journal", self.journal, b, "--verdict", "confirme")
        code, texte = lancer("chercher", "--journal", self.journal, LIGNE)
        self.assertEqual(code, 0)
        self.assertLess(texte.index(f"{b} [CONFIRMÉ"), texte.index(f"{a} [INFIRMÉ"))
        self.assertIn("vraie cause : registre npm en panne", texte)

    def test_dernier_verdict_fait_foi_et_journal_en_ajout_seul(self) -> None:
        a = self.noter()
        lancer("confirmer", "--journal", self.journal, a, "--verdict", "confirme")
        lancer("confirmer", "--journal", self.journal, a, "--verdict", "infirme", "--cause-reelle", "autre")
        self.assertEqual(jd.lire(self.journal)[a]["verdict"], "infirme")
        types = [json.loads(l)["type"] for l in self.journal.read_text(encoding="utf-8").splitlines()]
        self.assertEqual(types, ["diagnostic", "verdict", "verdict"])

    def test_refus(self) -> None:
        a = self.noter()
        self.assertEqual(lancer("confirmer", "--journal", self.journal, "inconnu", "--verdict", "confirme")[0], 2)
        self.assertEqual(lancer("confirmer", "--journal", self.journal, a, "--verdict", "infirme")[0], 2)
        code, _ = lancer("noter", "--journal", self.journal, "--depot", "x", "--signature", "  ", "--cause", "c",
                         "--classe", "code", "--niveau", "probable")
        self.assertEqual(code, 2)

    def test_lister(self) -> None:
        a = self.noter(depot="miss-a")
        self.noter(depot="miss-b", niveau="probable")
        lancer("confirmer", "--journal", self.journal, a, "--verdict", "confirme")
        self.assertEqual(lancer("lister", "--journal", self.journal)[1].count("| `miss-"), 2)
        texte = lancer("lister", "--journal", self.journal, "--non-tranches")[1]
        self.assertIn("miss-b", texte)
        self.assertNotIn("miss-a", texte)


if __name__ == "__main__":
    unittest.main()
