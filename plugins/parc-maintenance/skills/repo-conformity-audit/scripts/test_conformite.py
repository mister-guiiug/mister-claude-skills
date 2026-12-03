#!/usr/bin/env python3
"""Tests de conformite.py. Utilisation : python test_conformite.py"""

from __future__ import annotations

import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import conformite  # noqa: E402


def creer(base: Path, nom: str, fichiers: dict[str, str]) -> Path:
    depot = base / nom
    (depot / ".git").mkdir(parents=True)
    for chemin, contenu in fichiers.items():
        cible = depot / chemin
        cible.parent.mkdir(parents=True, exist_ok=True)
        cible.write_text(contenu, encoding="utf-8")
    return depot


CONFORME = {
    "LICENSE": "MIT",
    "AGENTS.md": "# consignes",
    ".gitignore": "node_modules/\n_agent/\n",
    "renovate.json": "{}",
    ".nvmrc": "26.14.0\n",
    "package.json": json.dumps({"devDependencies": {"@mister-guiiug/dev-pwa-config": "^6.28.1"}}),
    "package-lock.json": json.dumps({"lockfileVersion": 3, "packages": {}}),
    ".github/workflows/ci.yml": "permissions:\n  contents: read\njobs:\n  ci:\n    uses: mister-guiiug/dev-pwa-config/.github/workflows/pwa-ci.yml@v6\n",
}


def codes(constats: list[dict]) -> set[str]:
    return {c["code"] for c in constats}


class Conformite(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.base = Path(self.tmp.name)

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_depot_conforme_na_que_l_info_socle(self) -> None:
        constats = conformite.controler_depot(creer(self.base, "ok", CONFORME))
        self.assertEqual(codes(constats), {"socle"})
        self.assertIn("^6.28.1", constats[0]["message"])

    def test_secrets_inherit_cite_en_commentaire_ne_compte_pas(self) -> None:
        workflow = (
            "# Pas de `secrets: inherit` : le reutilisable declare ce qu'il consomme.\n"
            "permissions:\n  contents: read\njobs:\n  ci:\n"
            "    uses: x/y/.github/workflows/z.yml@v1  # secrets: inherit interdit\n"
        )
        fichiers = dict(CONFORME, **{".github/workflows/ci.yml": workflow})
        self.assertNotIn("secrets-inherit", codes(conformite.controler_depot(creer(self.base, "commente", fichiers))))

    def test_secrets_inherit_permissions_et_epinglage(self) -> None:
        workflow = "jobs:\n  d:\n    uses: mister-guiiug/dev-pwa-config/.github/workflows/pwa-deploy.yml@v6.2.0\n    secrets: inherit\n"
        fichiers = dict(CONFORME, **{".github/workflows/ci.yml": workflow})
        trouves = codes(conformite.controler_depot(creer(self.base, "wf", fichiers)))
        self.assertTrue({"secrets-inherit", "permissions", "uses-epingle"} <= trouves)

    def test_fichiers_manquants_et_travail_a_la_racine(self) -> None:
        depot = creer(self.base, "nu", {"package.json": "{}", "NOTES.md": "x", "fix_bug.py": "x"})
        (depot / "tmp").mkdir()
        trouves = codes(conformite.controler_depot(depot))
        self.assertTrue({"licence", "agents", "agent-ignore", "renovate", "nvmrc", "lockfile", "travail-racine"} <= trouves)
        messages = " ".join(c["message"] for c in conformite.controler_depot(depot) if c["code"] == "travail-racine")
        for nom in ("NOTES.md", "fix_bug.py", "tmp"):
            self.assertIn(nom, messages)

    def test_depot_sans_node_ne_reclame_ni_nvmrc_ni_lockfile(self) -> None:
        trouves = codes(conformite.controler_depot(creer(self.base, "rust", {"LICENSE": "x", "Cargo.toml": ""})))
        self.assertNotIn("nvmrc", trouves)
        self.assertNotIn("lockfile", trouves)

    def test_package_json_illisible(self) -> None:
        fichiers = dict(CONFORME, **{"package.json": "{pas du json"})
        self.assertIn("package-json", codes(conformite.controler_depot(creer(self.base, "casse", fichiers))))

    def test_main_codes_de_sortie_et_selection(self) -> None:
        creer(self.base, "ok", CONFORME)
        creer(self.base, "sans-licence", {k: v for k, v in CONFORME.items() if k != "LICENSE"})
        (self.base / "_sujet-x").mkdir()
        sortie = io.StringIO()
        with contextlib.redirect_stdout(sortie):
            self.assertEqual(conformite.main(["--espace", str(self.base), "ok"]), 0)
            self.assertEqual(conformite.main(["--espace", str(self.base)]), 1)
            self.assertEqual(conformite.main(["--espace", str(self.base), "absent"]), 2)
            self.assertEqual(conformite.main(["--espace", str(self.base / "rien")]), 2)
        self.assertIn("| `sans-licence` | 1 |", sortie.getvalue())
        self.assertNotIn("_sujet-x", sortie.getvalue())

    def test_sortie_json(self) -> None:
        creer(self.base, "ok", CONFORME)
        sortie = io.StringIO()
        with contextlib.redirect_stdout(sortie):
            conformite.main(["--espace", str(self.base), "--json"])
        self.assertEqual(list(json.loads(sortie.getvalue())), ["ok"])


if __name__ == "__main__":
    unittest.main()
