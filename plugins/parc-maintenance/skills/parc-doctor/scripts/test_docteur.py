#!/usr/bin/env python3
"""Tests de docteur.py, avec des commandes simulées. Utilisation : python test_docteur.py"""

from __future__ import annotations

import contextlib
import io
import json
import os
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import docteur  # noqa: E402

MAINTENANT = datetime(2026, 12, 3, 12, 0, tzinfo=timezone.utc)
PLUGINS = [{"id": "parc-maintenance@mister-guiiug", "version": "0.2.0", "enabled": True}]


class Monde:
    """Poste simulé : commandes présentes, réponses, tableau de bord."""

    def __init__(self, **options) -> None:
        self.absents = set(options.get("absents", ()))
        self.gh_connecte = options.get("gh_connecte", True)
        self.plugins = options.get("plugins", PLUGINS)
        self.mcp = options.get("mcp", True)
        self.genere = options.get("genere", "2026-12-03T08:00:00Z")

    def trouver(self, nom: str) -> str | None:
        return None if nom in self.absents else f"/bin/{nom}"

    def executer(self, commande: list[str], entree: str | None = None, delai: int = 30) -> tuple[int, str]:
        nom, args = Path(commande[0]).name, commande[1:]
        if args == ["--version"]:
            return 0, f"{nom} version 1.0\n"
        if nom in ("python3", "python"):
            return 0, ""
        if args[:2] == ["auth", "status"]:
            return (0 if self.gh_connecte else 1), ""
        if args[:2] == ["plugin", "list"]:
            return 0, json.dumps(self.plugins)
        if args[:2] == ["mcp", "get"]:
            return (0 if self.mcp else 1), ""
        return 1, ""

    def lire_url(self, url: str, delai: int = 15) -> bytes:
        if self.genere is None:
            raise OSError("réseau coupé")
        return json.dumps({"genere": self.genere, "items": []}).encode("utf-8")


class Docteur(unittest.TestCase):
    def lancer(self, monde: Monde, *args: str, env: dict | None = None) -> tuple[int, str]:
        environnement = {k: v for k, v in os.environ.items()
                         if k not in ("CLAUDECODE", "ANTHROPIC_AUTH_TOKEN", "ANTHROPIC_BASE_URL",
                                      "ANTHROPIC_API_KEY", "PARC_MAINTENANCE_GARDE")}
        environnement.update(env or {})
        sortie = io.StringIO()
        with mock.patch.object(docteur, "trouver", monde.trouver), \
                mock.patch.object(docteur, "executer", monde.executer), \
                mock.patch.object(docteur, "lire_url", monde.lire_url), \
                mock.patch.dict(os.environ, environnement, clear=True), \
                contextlib.redirect_stdout(sortie):
            code = docteur.main(["--json", *args])
        return code, sortie.getvalue()

    def statuts(self, texte: str) -> dict[str, str]:
        return {r["controle"]: r["statut"] for r in json.loads(texte)}

    def test_poste_pret(self) -> None:
        with mock.patch.object(docteur, "datetime", wraps=datetime) as faux:
            faux.now.return_value = MAINTENANT
            code, texte = self.lancer(Monde())
        statuts = self.statuts(texte)
        self.assertEqual(code, 0, texte)
        self.assertEqual(statuts["Garde"], "OK")
        self.assertEqual(statuts["Plugin installé"], "OK")
        self.assertEqual(statuts["Tableau de bord public"], "OK")

    def test_gh_absent_ou_deconnecte_bloque(self) -> None:
        self.assertEqual(self.statuts(self.lancer(Monde(absents={"gh"}), "--hors-ligne")[1])["gh"], "BLOQUANT")
        code, texte = self.lancer(Monde(gh_connecte=False), "--hors-ligne")
        self.assertEqual(code, 2)
        self.assertEqual(self.statuts(texte)["Authentification gh"], "BLOQUANT")

    def test_sans_python_la_garde_ne_tourne_pas(self) -> None:
        code, texte = self.lancer(Monde(absents={"python3", "python"}), "--hors-ligne")
        self.assertEqual(code, 2)
        self.assertEqual(self.statuts(texte)["Python pour la garde"], "BLOQUANT")

    def test_modes_degrades(self) -> None:
        monde = Monde(mcp=False, plugins=[{"id": "parc-maintenance@mister-guiiug", "enabled": False}], genere="2026-11-20T00:00:00Z")
        code, texte = self.lancer(monde)
        statuts = self.statuts(texte)
        self.assertEqual(code, 1)
        self.assertEqual((statuts["Serveur MCP mister-parc"], statuts["Plugin installé"], statuts["Tableau de bord public"]),
                         ("ATTENTION", "ATTENTION", "ATTENTION"))
        self.assertEqual(self.statuts(self.lancer(Monde(genere=None))[1])["Tableau de bord public"], "ATTENTION")

    def test_variables_heritees_et_garde_levee(self) -> None:
        env = {"CLAUDECODE": "1", "ANTHROPIC_AUTH_TOKEN": "x", "PARC_MAINTENANCE_GARDE": "desactive"}
        code, texte = self.lancer(Monde(), "--hors-ligne", env=env)
        statuts = self.statuts(texte)
        self.assertEqual(code, 1)
        self.assertEqual(statuts["Environnement des routines"], "ATTENTION")
        self.assertEqual(statuts["Garde levée"], "ATTENTION")
        # La garde est testée sans la levée : elle bloque toujours.
        self.assertEqual(statuts["Garde"], "OK")
        self.assertNotIn('"x"', texte)

    def test_espace(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            racine = Path(tmp)
            (racine / "miss-a" / ".git").mkdir(parents=True)
            (racine / "_routines").mkdir()
            statuts = self.statuts(self.lancer(Monde(), "--hors-ligne", "--espace", str(racine))[1])
            self.assertEqual((statuts["Espace de travail"], statuts["Dossier _routines"], statuts["Dossier _diagnostics"]),
                             ("OK", "OK", "INFO"))
            self.assertEqual(self.lancer(Monde(), "--hors-ligne", "--espace", str(racine / "absent"))[0], 2)

    def test_rendu_markdown(self) -> None:
        texte = docteur.rendre([docteur.controle("a", "OK", "bien"), docteur.controle("b", "BLOQUANT", "mal", "réparer")])
        self.assertIn("Pas prêt", texte)
        self.assertLess(texte.index("| b | BLOQUANT"), texte.index("| a | OK"))


if __name__ == "__main__":
    unittest.main()
