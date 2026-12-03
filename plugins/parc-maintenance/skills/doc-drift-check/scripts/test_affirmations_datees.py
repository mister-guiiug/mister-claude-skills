#!/usr/bin/env python3
"""Tests de affirmations_datees.py. Utilisation : python test_affirmations_datees.py"""

from __future__ import annotations

import contextlib
import io
import json
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import affirmations_datees as ad  # noqa: E402

REF = date(2026, 12, 3)


class Dates(unittest.TestCase):
    def test_formats_complets(self) -> None:
        self.assertEqual(ad.dates_de("Relevé du 2026-10-28.", REF), [(date(2026, 10, 28), False)])
        self.assertEqual(ad.dates_de("Mesuré le 13/09/2026 : 117 sur 144", REF), [(date(2026, 9, 13), False)])
        self.assertEqual(ad.dates_de("le 5 septembre 2026", REF), [(date(2026, 9, 5), False)])
        self.assertEqual(ad.dates_de("le 1er décembre 2025", REF), [(date(2025, 12, 1), False)])

    def test_annee_deduite_ne_depasse_pas_la_reference(self) -> None:
        self.assertEqual(ad.dates_de("Mesuré le 13/09 : 117 commits", REF), [(date(2026, 9, 13), True)])
        self.assertEqual(ad.dates_de("depuis le 24/12", REF), [(date(2025, 12, 24), True)])
        self.assertEqual(ad.dates_de("+49 depuis le 12 sept.", REF), [(date(2026, 9, 12), True)])

    def test_pas_de_faux_positif(self) -> None:
        self.assertEqual(ad.dates_de("version 6.28.1, ratio 3/4 ou 45/60", REF), [])
        self.assertEqual(ad.dates_de("le 31/02/2026 n'existe pas", REF), [])
        self.assertEqual(ad.dates_de("Node 26.13.1, TypeScript ~6.0.3", REF), [])

    def test_une_date_complete_n_est_pas_relue_sans_annee(self) -> None:
        self.assertEqual(len(ad.dates_de("le 13/09/2026", REF)), 1)

    def test_nature(self) -> None:
        self.assertEqual(ad.nature("Dernière révision : 22/11/2026"), "révision")
        self.assertEqual(ad.nature("117 commits sur 144"), "mesure")
        self.assertEqual(ad.nature("Le renommage du 05/09/2026"), "date")


class Releve(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.base = Path(self.tmp.name)

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def ecrire(self, chemin: str, texte: str) -> Path:
        cible = self.base / chemin
        cible.parent.mkdir(parents=True, exist_ok=True)
        cible.write_text(texte, encoding="utf-8")
        return cible

    def test_blocs_de_code_exclus_et_numeros_de_ligne(self) -> None:
        f = self.ecrire("AGENTS.md", "Dernière révision : 22/11/2026\n```\nle 01/01/2026\n```\nMesuré le 13/09 : 3 sur 200\n")
        resultats = ad.relever(f, REF)
        self.assertEqual([(r["ligne"], r["nature"]) for r in resultats], [(1, "révision"), (5, "mesure")])
        self.assertEqual(resultats[1]["age_jours"], 81)
        self.assertTrue(resultats[1]["annee_deduite"])

    def test_espace_lit_la_racine_et_les_clones(self) -> None:
        self.ecrire("AGENTS.md", "Mesuré le 13/09/2026 : 27 sur 27\n")
        (self.base / "app" / ".git").mkdir(parents=True)
        self.ecrire("app/README.md", "Relevé du 2026-11-30 : 4 dépôts\nRien de daté\n")
        self.ecrire("app/docs/autre.md", "le 01/01/2026\n")
        (self.base / "_sujet-x").mkdir()
        self.ecrire("_sujet-x/AGENTS.md", "le 01/01/2026\n")
        sortie = io.StringIO()
        with contextlib.redirect_stdout(sortie):
            code = ad.main(["--espace", str(self.base), "--date", "2026-12-03", "--age-min", "0", "--json"])
        self.assertEqual(code, 0)
        endroits = {(a["fichier"], a["ligne"]) for a in json.loads(sortie.getvalue())}
        self.assertEqual(endroits, {("AGENTS.md", 1), ("app/README.md", 1)})

    def test_age_minimal_et_tri(self) -> None:
        f = self.ecrire("README.md", "Le 2026-12-01 tout va bien\nMesuré le 2026-01-10 : 3 sur 4\nLe 2026-02-01, renommage\n")
        sortie = io.StringIO()
        with contextlib.redirect_stdout(sortie):
            ad.main(["--fichiers", str(f), "--date", "2026-12-03", "--age-min", "30", "--json"])
        lignes = [a["ligne"] for a in json.loads(sortie.getvalue())]
        self.assertEqual(lignes, [2, 3])

    def test_markdown_et_erreurs(self) -> None:
        f = self.ecrire("README.md", "Mesuré le 2026-01-10 : 3 sur 4 | x\n")
        sortie = io.StringIO()
        with contextlib.redirect_stdout(sortie):
            self.assertEqual(ad.main(["--fichiers", str(f), "--date", "2026-12-03"]), 0)
            self.assertEqual(ad.main(["--fichiers", str(self.base / "absent.md")]), 2)
            self.assertEqual(ad.main(["--espace", str(self.base / "absent")]), 2)
            self.assertEqual(ad.main(["--espace", str(self.base), "inconnu"]), 2)
        texte = sortie.getvalue()
        self.assertIn("| 327 | mesure |", texte)
        self.assertIn("3 sur 4 / x", texte)


if __name__ == "__main__":
    unittest.main()
