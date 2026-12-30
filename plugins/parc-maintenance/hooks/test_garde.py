#!/usr/bin/env python3
"""Tests de garde.py. Utilisation : python test_garde.py"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
import garde  # noqa: E402


def appel(commande: str, cwd: str | None = None) -> dict:
    return {"tool_name": "Bash", "tool_input": {"command": commande}, "cwd": cwd}


class Garde(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.tmp = tempfile.TemporaryDirectory()
        base = Path(cls.tmp.name)
        cls.sur_main, cls.sur_branche = str(base / "main"), str(base / "branche")
        for dossier, branche in ((cls.sur_main, "main"), (cls.sur_branche, "chore/maj")):
            subprocess.run(["git", "init", "-q", "-b", branche, dossier], check=True)

    @classmethod
    def tearDownClass(cls) -> None:
        cls.tmp.cleanup()

    def bloque(self, commande: str, cwd: str | None = None) -> None:
        self.assertIsNotNone(garde.raison_de_blocage(appel(commande, cwd or self.sur_branche)), commande)

    def passe(self, commande: str, cwd: str | None = None) -> None:
        self.assertIsNone(garde.raison_de_blocage(appel(commande, cwd or self.sur_branche)), commande)

    def test_fusion_et_approbation(self) -> None:
        self.passe("gh pr merge 12 --squash")
        self.bloque("gh pr review 12 --approve")
        self.bloque("gh pr review 12 -a")
        self.passe("gh pr review 12 --comment -b 'ok'")
        self.passe("gh pr create --title t --body b")
        self.passe("gh pr view 12 --json state")

    def test_vague_de_fusion(self) -> None:
        self.bloque("python skills/parc-self-healing-mode/scripts/tour.py fusionner _sujet-x 1")
        self.bloque("echo oui | python 'C:\\plugins\\tour.py' fusionner _sujet-x 1")
        self.passe("python skills/parc-self-healing-mode/scripts/tour.py vague _sujet-x")
        self.passe("python skills/parc-self-healing-mode/scripts/tour.py apres _sujet-x 1")

    def test_push(self) -> None:
        for commande in ("git push --force", "git push -f origin x", "git push --force-with-lease",
                         "git push origin +x", "git push origin :x", "git push --delete origin x",
                         "git push --tags", "git push origin main", "git push origin x:refs/heads/master"):
            self.bloque(commande)
        self.passe("git push -u origin chore/maj")
        self.passe("git push")
        self.bloque("git push", cwd=self.sur_main)
        self.bloque("git push origin HEAD", cwd=self.sur_main)
        self.passe("git push -o ci.skip origin chore/maj")

    def test_publication(self) -> None:
        for commande in ("npm publish", "pnpm publish --access public", "npx changeset publish",
                         "pnpm exec changeset publish", "gh release create v1.2.0"):
            self.bloque(commande)
        self.passe("npm run build")
        self.passe("npx changeset")
        self.passe("npm install")

    def test_api_et_reglages(self) -> None:
        for commande in ("gh api -X POST repos/o/r/issues", "gh api --method=DELETE repos/o/r",
                         "gh api -XPATCH repos/o/r", "gh api repos/o/r/labels -f name=x",
                         "gh secret set NPM_TOKEN", "gh variable delete X", "gh repo archive o/r",
                         "gh workflow run publish.yml", "node scripts/apply-rulesets.mjs --apply"):
            self.bloque(commande)
        self.passe("gh api repos/o/r/actions/runs")
        self.passe("gh api -X GET search/issues -f q=repo:o/r")
        self.passe("gh run list --limit 5")

    def test_chaines_et_deguisements(self) -> None:
        self.bloque("cd x && gh release create v1")
        self.bloque("npm test; npm publish")
        self.bloque("GH_TOKEN=x gh release create v1")
        self.bloque("bash -c 'cd x && git push --force'")
        self.bloque("echo ok\ngh release create v1")
        self.bloque("C:/Tools/gh.exe release create v1")
        self.passe("git commit -m 'ne pas lancer gh pr merge ici'")
        self.passe("echo \"npm publish\"")

    def test_autres_outils_et_entree_douteuse(self) -> None:
        self.assertIsNone(garde.raison_de_blocage({"tool_name": "Write", "tool_input": {"command": "gh pr merge"}}))
        self.assertIsNone(garde.raison_de_blocage({"tool_name": "Bash", "tool_input": {}}))
        self.passe("echo 'guillemet non fermé")

    def lancer(self, entree: str, env: dict | None = None) -> subprocess.CompletedProcess:
        return subprocess.run([sys.executable, str(ICI / "garde.py")], input=entree.encode("utf-8"),
                              capture_output=True, env={**os.environ, **(env or {})}, timeout=30)

    def test_processus(self) -> None:
        bloque = self.lancer(json.dumps(appel("gh release create v1", self.sur_branche)))
        self.assertEqual(bloque.returncode, 2)
        self.assertIn("réservé au propriétaire", bloque.stderr.decode("utf-8"))
        self.assertEqual(self.lancer(json.dumps(appel("gh pr list"))).returncode, 0)
        self.assertEqual(self.lancer("pas du json").returncode, 0)
        leve = self.lancer(json.dumps(appel("gh release create v1")), {"PARC_MAINTENANCE_GARDE": "desactive"})
        self.assertEqual(leve.returncode, 0)

    def test_hooks_json(self) -> None:
        config = json.loads((ICI / "hooks.json").read_text(encoding="utf-8"))
        entree = config["hooks"]["PreToolUse"][0]
        self.assertEqual(entree["matcher"], "Bash")
        self.assertIn("${CLAUDE_PLUGIN_ROOT}/hooks/garde.py", entree["hooks"][0]["command"])


if __name__ == "__main__":
    unittest.main()
