#!/usr/bin/env python3
"""Tests de campagne.py. Utilisation : python test_campagne.py"""

from __future__ import annotations

import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import campagne  # noqa: E402

PR = "https://github.com/mister-guiiug/{}/pull/1"


def lancer(*args: str) -> tuple[int, str]:
    sortie = io.StringIO()
    with contextlib.redirect_stdout(sortie):
        code = campagne.main([str(a) for a in args])
    return code, sortie.getvalue()


class Campagne(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.d = Path(self.tmp.name) / "_sujet-test"
        self.assertEqual(lancer("ouvrir", self.d, "--nom", "Montée", "--objectif", "Monter exemple-lib")[0], 0)

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def donnees(self) -> dict:
        return json.loads((self.d / "campagne.json").read_text(encoding="utf-8"))

    def fusionner(self, depot: str, correction: str = "aucune") -> None:
        self.assertEqual(lancer("marquer", self.d, depot, "pr-ouverte", "--pr", PR.format(depot))[0], 0)
        self.assertEqual(lancer("marquer", self.d, depot, "fusionnee", "--correction", correction)[0], 0)

    def test_ouvrir_deux_fois_est_refuse(self) -> None:
        code, texte = lancer("ouvrir", self.d, "--nom", "x", "--objectif", "y")
        self.assertEqual(code, 2)
        self.assertIn("existe déjà", texte)

    def test_arret_de_validation_entre_deux_vagues(self) -> None:
        lancer("ajouter", self.d, "--vague", "1", "a")
        lancer("ajouter", self.d, "--vague", "2", "b", "c")
        code, texte = lancer("suivant", self.d)
        self.assertEqual(code, 0)
        self.assertIn("Vague 1", texte)
        # La vague 2 ne démarre pas tant que la 1 n'est pas validée.
        code, texte = lancer("marquer", self.d, "b", "en-cours")
        self.assertEqual(code, 2)
        self.assertIn("arrêt de validation", texte)
        self.fusionner("a")
        code, texte = lancer("suivant", self.d)
        self.assertEqual(code, 3)
        self.assertIn("ARRÊT", texte)
        self.assertEqual(lancer("valider", self.d, "1", "--par", "Personne A")[0], 0)
        self.assertEqual(lancer("marquer", self.d, "b", "en-cours")[0], 0)
        code, texte = lancer("suivant", self.d)
        self.assertIn("Vague 2, 2 dépôts", texte)

    def test_valider_refuse_une_vague_ouverte_sauf_forcee_avec_raison(self) -> None:
        lancer("ajouter", self.d, "--vague", "1", "a", "b")
        self.fusionner("a")
        self.assertEqual(lancer("valider", self.d, "1", "--par", "P")[0], 2)
        self.assertEqual(lancer("valider", self.d, "1", "--par", "P", "--forcer")[0], 2)
        self.assertEqual(lancer("valider", self.d, "1", "--par", "P", "--forcer", "--note", "b attendra")[0], 0)
        self.assertTrue(self.donnees()["vagues"][0]["validee"]["forcee"])
        self.assertEqual(lancer("valider", self.d, "1", "--par", "P")[0], 2)

    def test_valider_dans_l_ordre(self) -> None:
        lancer("ajouter", self.d, "--vague", "1", "a")
        lancer("ajouter", self.d, "--vague", "2", "b")
        code, texte = lancer("valider", self.d, "2", "--par", "P")
        self.assertEqual(code, 2)
        self.assertIn("valider d'abord la vague 1", texte)

    def test_transitions_refusees(self) -> None:
        lancer("ajouter", self.d, "--vague", "1", "a")
        self.assertEqual(lancer("marquer", self.d, "a", "pr-ouverte")[0], 2)  # sans --pr
        self.assertEqual(lancer("marquer", self.d, "a", "ecartee")[0], 2)  # sans raison
        self.assertEqual(lancer("marquer", self.d, "a", "en-cours", "--correction", "aucune")[0], 2)
        self.assertEqual(lancer("marquer", self.d, "inconnu", "en-cours")[0], 2)
        self.assertEqual(lancer("ajouter", self.d, "--vague", "1", "a")[0], 2)  # doublon
        self.assertEqual(lancer("ajouter", self.d, "--vague", "0", "z")[0], 2)
        self.fusionner("a")
        self.assertEqual(lancer("marquer", self.d, "a", "ci-rouge")[0], 2)  # déjà terminé

    def test_ajout_refuse_dans_une_vague_validee(self) -> None:
        lancer("ajouter", self.d, "--vague", "1", "a")
        self.fusionner("a")
        lancer("valider", self.d, "1", "--par", "P")
        self.assertEqual(lancer("ajouter", self.d, "--vague", "1", "z")[0], 2)
        self.assertEqual(lancer("ajouter", self.d, "--vague", "2", "z")[0], 0)

    def test_statut_depuis_pr(self) -> None:
        self.assertEqual(campagne.statut_depuis_pr({"state": "MERGED"}), "fusionnee")
        self.assertEqual(campagne.statut_depuis_pr({"state": "CLOSED"}), "ecartee")
        rouge = {"state": "OPEN", "statusCheckRollup": [{"conclusion": "SUCCESS"}, {"conclusion": "FAILURE"}]}
        self.assertEqual(campagne.statut_depuis_pr(rouge), "ci-rouge")
        verte = {"state": "OPEN", "statusCheckRollup": [{"conclusion": "SUCCESS"}, {"state": "SUCCESS"}, {"conclusion": "SKIPPED"}]}
        self.assertEqual(campagne.statut_depuis_pr(verte), "ci-verte")
        self.assertEqual(campagne.statut_depuis_pr({"state": "OPEN", "statusCheckRollup": [{"conclusion": ""}]}), "pr-ouverte")
        self.assertEqual(campagne.statut_depuis_pr({"state": "OPEN"}), "pr-ouverte")

    def test_relever_avec_un_gh_simule(self) -> None:
        lancer("ajouter", self.d, "--vague", "1", "a", "b", "c")
        for depot in ("a", "b", "c"):
            lancer("marquer", self.d, depot, "pr-ouverte", "--pr", PR.format(depot))
        reponses = {
            PR.format("a"): {"state": "MERGED"},
            PR.format("b"): {"state": "OPEN", "statusCheckRollup": [{"conclusion": "FAILURE"}]},
        }
        faux_gh = Path(self.tmp.name) / "faux_gh.py"
        faux_gh.write_text(
            "import json, sys\n"
            f"R = json.loads({json.dumps(json.dumps(reponses))})\n"
            "url = sys.argv[3]\n"
            "if url not in R:\n    sys.exit(1)\n"
            "print(json.dumps(R[url]))\n",
            encoding="utf-8",
        )
        code, texte = lancer("relever", self.d, "--gh", f"{Path(sys.executable).as_posix()} {faux_gh.as_posix()}")
        self.assertEqual(code, 0)
        statuts = {n: d["statut"] for n, d in self.donnees()["depots"].items()}
        self.assertEqual(statuts, {"a": "fusionnee", "b": "ci-rouge", "c": "pr-ouverte"})
        self.assertIn("c : PR illisible", texte)

    def test_bilan_et_etat(self) -> None:
        lancer("ajouter", self.d, "--vague", "1", "a", "b", "c")
        self.fusionner("a", "aucune")
        self.fusionner("b", "majeure")
        lancer("marquer", self.d, "c", "ecartee", "--note", "dépôt archivé")
        lancer("valider", self.d, "1", "--par", "P")
        code, texte = lancer("bilan", self.d)
        self.assertEqual(code, 0)
        self.assertIn("fusionnés 2, écartés 1, en cours 0", texte)
        self.assertIn("aucune 1, mineure 0, majeure 1, non renseignée 0", texte)
        self.assertIn("Délai médian", texte)
        self.assertIn("`c` : dépôt archivé", texte)
        self.assertIn("1 sur 1, dont 0 forcées", texte)
        code, texte = lancer("etat", self.d)
        self.assertIn("## Vague 1, validée le", texte)
        self.assertEqual(lancer("suivant", self.d), (0, "Toutes les vagues sont validées : lancer « bilan ».\n"))

    def faux_gh(self, reponses: dict) -> str:
        script = Path(self.tmp.name) / "faux_gh_attente.py"
        script.write_text(
            "import json, sys\n"
            f"R = json.loads({json.dumps(json.dumps(reponses))})\n"
            "print(json.dumps(R.get(sys.argv[3], {'state': 'OPEN'})))\n",
            encoding="utf-8",
        )
        return f"{Path(sys.executable).as_posix()} {script.as_posix()}"

    def test_arret_d_urgence(self) -> None:
        lancer("ajouter", self.d, "--vague", "1", "a", "b", "c")
        lancer("marquer", self.d, "a", "pr-ouverte", "--pr", PR.format("a"))
        lancer("marquer", self.d, "b", "en-cours")
        code, texte = lancer("suspendre", self.d, "--note", "demande de l'utilisateur")
        self.assertEqual(code, 0)
        self.assertIn(PR.format("a"), texte)
        self.assertIn("- b", texte)
        self.assertEqual(lancer("suspendre", self.d, "--note", "x")[0], 2)
        code, texte = lancer("suivant", self.d)
        self.assertEqual(code, 3)
        self.assertIn("suspendue", texte)
        self.assertEqual(lancer("marquer", self.d, "c", "en-cours")[0], 2)
        # Une PR ouverte juste avant l'arrêt s'enregistre encore, pour figurer dans la liste.
        self.assertEqual(lancer("marquer", self.d, "b", "pr-ouverte", "--pr", PR.format("b"))[0], 0)
        self.assertEqual(lancer("valider", self.d, "1", "--par", "P", "--forcer", "--note", "x")[0], 2)
        self.assertIn("SUSPENDUE", lancer("etat", self.d)[1])
        self.assertEqual(lancer("reprendre", self.d, "--par", "Prénom")[0], 0)
        self.assertEqual(lancer("reprendre", self.d, "--par", "Prénom")[0], 2)
        self.assertEqual(lancer("marquer", self.d, "c", "en-cours")[0], 0)
        self.assertEqual(self.donnees()["suspensions"][0]["par"], "Prénom")
        self.assertIn("Arrêts d'urgence : 1.", lancer("bilan", self.d)[1])

    def test_attente_plafonnee(self) -> None:
        lancer("ajouter", self.d, "--vague", "1", "a")
        lancer("marquer", self.d, "a", "pr-ouverte", "--pr", PR.format("a"))
        temps = [0.0]
        siestes = []
        ancien = (campagne.dormir, campagne.horloge)
        campagne.dormir = lambda s: (siestes.append(s), temps.__setitem__(0, temps[0] + s))
        campagne.horloge = lambda: temps[0]
        try:
            code, texte = lancer("relever", self.d, "--gh", self.faux_gh({}), "--attendre", "3", "--intervalle", "60")
        finally:
            campagne.dormir, campagne.horloge = ancien
        self.assertEqual(code, 0)
        self.assertEqual(siestes, [60, 60, 60])
        self.assertIn("Attente arrêtée après 4 relevés", texte)
        self.assertEqual(lancer("relever", self.d, "--attendre", "61")[0], 2)
        self.assertEqual(lancer("relever", self.d, "--attendre", "5", "--intervalle", "10")[0], 2)

    def test_attente_finit_des_que_la_ci_conclut(self) -> None:
        lancer("ajouter", self.d, "--vague", "1", "a")
        lancer("marquer", self.d, "a", "pr-ouverte", "--pr", PR.format("a"))
        gh = self.faux_gh({PR.format("a"): {"state": "OPEN", "statusCheckRollup": [{"conclusion": "SUCCESS"}]}})
        ancien = campagne.dormir
        campagne.dormir = lambda s: self.fail("aucune attente quand la CI a conclu")
        try:
            code, texte = lancer("relever", self.d, "--gh", gh, "--attendre", "10")
        finally:
            campagne.dormir = ancien
        self.assertEqual(code, 0)
        self.assertIn("a : ci-verte", texte)

    def test_dossier_absent(self) -> None:
        code, texte = lancer("etat", Path(self.tmp.name) / "rien")
        self.assertEqual(code, 2)
        self.assertIn("aucune campagne", texte)


if __name__ == "__main__":
    unittest.main()
