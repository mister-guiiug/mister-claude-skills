#!/usr/bin/env python3
"""Tests de indicateurs.py. Utilisation : python test_indicateurs.py"""

from __future__ import annotations

import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import indicateurs  # noqa: E402


def depot(statut: str, correction: str | None = None, ouverte: str | None = None, fusion: str | None = None) -> dict:
    historique = [{"le": "2026-11-01T08:00:00+00:00", "statut": "a-faire", "note": None}]
    if ouverte:
        historique.append({"le": ouverte, "statut": "pr-ouverte", "note": None})
    if fusion:
        historique.append({"le": fusion, "statut": "fusionnee", "note": None})
    return {"vague": 1, "statut": statut, "pr": "x", "correction": correction, "historique": historique}


CAMPAGNE = {
    "schema": "campagne-parc/1", "nom": "Essai", "objectif": "o", "branche": None,
    "ouverte_le": "2026-11-02T08:00:00+00:00",
    "vagues": [
        {"numero": 1, "validee": {"le": "2026-11-03T00:00:00+00:00", "par": "P", "note": None, "forcee": False}},
        {"numero": 2, "validee": {"le": "2026-11-04T00:00:00+00:00", "par": "P", "note": "x", "forcee": True}},
        {"numero": 3, "validee": None},
    ],
    "depots": {
        "a": depot("fusionnee", "aucune", "2026-11-02T10:00:00+00:00", "2026-11-02T14:00:00+00:00"),
        "b": depot("fusionnee", "majeure", "2026-11-02T10:00:00+00:00", "2026-11-03T10:00:00+00:00"),
        "c": depot("fusionnee", None, "2026-11-02T10:00:00+00:00", "2026-11-02T12:00:00+00:00"),
        "d": depot("ecartee"),
        "e": depot("ci-verte", ouverte="2026-11-02T10:00:00+00:00"),
    },
}

JOURNAL = [
    {"date": "2026-11-28", "horodatage": "2026-11-28T06:30:00+00:00", "routine": "triage-quotidien", "skill": "parc-triage", "code": 0, "cout_usd": 0.2},
    {"date": "2026-11-29", "horodatage": "2026-11-29T06:30:00+00:00", "routine": "triage-quotidien", "skill": "parc-triage", "code": 1, "cout_usd": 0.3},
    {"date": "2026-11-30", "horodatage": "2026-11-30T06:30:00+00:00", "routine": "triage-quotidien", "skill": "parc-triage", "code": 3, "cout_usd": None},
    {"date": "2026-12-01", "horodatage": "2026-12-01T06:30:00+00:00", "routine": "ci-rouges", "skill": "ci-failure-diagnostic", "code": 4, "cout_usd": 0.9},
]


def lancer(*args: str) -> tuple[int, str]:
    sortie = io.StringIO()
    with contextlib.redirect_stdout(sortie):
        code = indicateurs.main([str(a) for a in args])
    return code, sortie.getvalue()


class Indicateurs(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.base = Path(self.tmp.name)
        (self.base / "_sujet-essai").mkdir()
        (self.base / "_sujet-essai" / "campagne.json").write_text(json.dumps(CAMPAGNE), encoding="utf-8")
        (self.base / "_sujet-autre").mkdir()
        (self.base / "_sujet-autre" / "campagne.json").write_text('{"schema": "autre"}', encoding="utf-8")
        (self.base / "_routines").mkdir()
        lignes = [json.dumps(e) for e in JOURNAL] + ["pas du json"]
        (self.base / "_routines" / "journal-routines.jsonl").write_text("\n".join(lignes) + "\n", encoding="utf-8")

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def resultat(self, *extra: str) -> dict:
        code, texte = lancer("--campagnes", self.base, "--journaux", self.base / "_routines", "--json", *extra)
        self.assertEqual(code, 0)
        return json.loads(texte)

    def test_campagnes(self) -> None:
        c = self.resultat()["campagnes"]
        self.assertEqual((c["campagnes"], c["depots"], c["fusionnes"], c["ecartes"]), (1, 5, 3, 1))
        self.assertEqual(c["corrections"], {"aucune": 1, "mineure": 0, "majeure": 1})
        self.assertEqual(c["corrections_non_renseignees"], 1)
        self.assertEqual(c["taux_sans_correction_majeure"], 0.5)
        self.assertEqual((c["delai_median_heures"], c["delais_mesures"]), (4.0, 3))
        self.assertEqual((c["vagues_validees"], c["vagues_forcees"]), (2, 1))
        self.assertEqual(c["interventions_humaines"], 3)

    def test_routines(self) -> None:
        r = self.resultat()["routines"]
        self.assertEqual(r["passages"], 4)
        triage = r["par_routine"]["triage-quotidien"]
        self.assertEqual((triage["ras"], triage["alerte"], triage["echec"], triage["couts_connus"]), (1, 1, 1, 2))
        self.assertEqual(triage["cout_usd"], 0.5)
        self.assertEqual(triage["dernier"], "2026-11-30")
        self.assertEqual(r["par_routine"]["ci-rouges"]["a_verifier"], 1)
        self.assertEqual(r["cout_total_usd"], 1.4)

    def test_fichiers_ignores_et_non_mesures(self) -> None:
        resultat = self.resultat()
        self.assertTrue(any("pas un dossier" in i for i in resultat["ignores"]))
        self.assertIn("1 lignes de journal illisibles", resultat["ignores"])
        self.assertIn("Taux de diagnostics confirmés", resultat["non_mesures"])

    def test_periode(self) -> None:
        resultat = self.resultat("--depuis", "2026-11-29", "--jusqu-a", "2026-11-30")
        self.assertEqual(resultat["routines"]["passages"], 2)
        self.assertEqual(resultat["campagnes"]["campagnes"], 0)

    def test_vide_dit_je_ne_sais_pas(self) -> None:
        vide = self.base / "vide"
        vide.mkdir()
        code, texte = lancer("--campagnes", vide, "--journaux", vide)
        self.assertEqual(code, 0)
        self.assertIn("| PR fusionnées sans correction majeure | Je ne sais pas", texte)
        self.assertIn("Aucun passage de routine", texte)

    def test_markdown(self) -> None:
        code, texte = lancer("--campagnes", self.base, "--journaux", self.base / "_routines")
        self.assertEqual(code, 0)
        self.assertIn("| PR fusionnées sans correction majeure | 50 %", texte)
        self.assertIn("| `triage-quotidien` | 3 | 1 | 1 | 0 | 1 | 0.50 $ (2 connus) | 2026-11-30 |", texte)
        self.assertIn("## Non mesuré", texte)

    def test_erreurs(self) -> None:
        self.assertEqual(lancer()[0], 2)
        self.assertEqual(lancer("--journaux", self.base / "absent")[0], 2)
        self.assertEqual(lancer("--journaux", self.base, "--depuis", "2026-12-02", "--jusqu-a", "2026-12-01")[0], 2)


if __name__ == "__main__":
    unittest.main()
