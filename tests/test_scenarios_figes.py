# SPDX-License-Identifier: MIT
# Copyright (c) 2026 RALAIVAO Niaiko Michaël
"""Scénarios figés et trois pages de l'application (version 1.1.0) : lecture seule, références, contenu."""
import os, re, sys, unittest
import pandas as pd

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APP = os.path.join(RACINE, "app_taipy")
sys.path.insert(0, APP)
import scenarios_figes as SF  # noqa: E402
import presentation as PRES  # noqa: E402

SOURCE_MAIN = open(os.path.join(APP, "main.py"), encoding="utf-8").read()


class TestScenariosFiges(unittest.TestCase):
    def test_sept_scenarios_identifiants_uniques(self):
        ids = [s["id"] for s in SF.SCENARIOS]
        self.assertEqual(ids, [f"SF-{i}" for i in range(1, 8)])

    def test_fiche_complete(self):
        for s in SF.SCENARIOS:
            for cle in ("titre", "campagne", "type", "question", "protocole", "attendu"):
                self.assertTrue(s.get(cle), f"{s['id']} : champ « {cle} » vide")

    def test_references_lisibles_et_numeriques(self):
        ref = pd.read_csv(os.path.join(APP, "assets", "references", "references_figees.csv"))
        self.assertGreater(len(ref), 20)
        self.assertTrue(ref["écart moyen (%)"].notna().all())

    def test_references_egales_au_memoire(self):
        ref = pd.read_csv(os.path.join(APP, "assets", "references", "references_figees.csv"))
        sc = ref[ref["id"] == "SF-2"].set_index("code")["écart moyen (%)"]
        self.assertAlmostEqual(sc["GA"], 0.1114, places=4)
        self.assertAlmostEqual(sc["GA-QL-T"], 0.0158, places=4)

    def test_lecture_seule(self):
        for interdit in ("def create_scenario", "def delete_scenario", "def run_scenario", "Nouveau scénario",
                         "Enregistrer comme scénario"):
            self.assertNotIn(interdit, SOURCE_MAIN)

    def test_trois_pages_et_anciennes_adresses(self):
        for page in ("presentation", "essai", "experiences"):
            self.assertIn(f'"{page}":', SOURCE_MAIN)
        self.assertIn('"scenarios": page_experiences', SOURCE_MAIN)

    def test_presentation_sans_taipy_ni_nom_de_fichier(self):
        html = PRES.construire("https://github.com/Recherche-Niaiko/rlga-knapsack", "1.1.0")
        self.assertNotIn("Taipy", html)
        self.assertIsNone(re.search(r"\b\w+\.(py|md|csv)\b", re.sub(r'(src|href)="[^"]*"', "", html)))

    def test_presentation_balises_equilibrees(self):
        from html.parser import HTMLParser

        class P(HTMLParser):
            def __init__(s):
                super().__init__(); s.pile = []; s.err = []
            def handle_starttag(s, t, a):
                s.pile.append(t)
            def handle_endtag(s, t):
                if not s.pile or s.pile[-1] != t:
                    s.err.append(t)
                else:
                    s.pile.pop()
        p = P(); p.feed(PRES.construire("https://x", "1.1.0"))
        self.assertEqual(p.err, [])
        self.assertEqual(p.pile, [])


if __name__ == "__main__":
    unittest.main()


class TestSolutionRetenueCasUsage(unittest.TestCase):
    """Essai libre, source « Cas d'usage réel » : objets retenus et taux d'utilisation des ressources (rétablis en 1.0.4)."""

    def test_bloc_present_dans_essai_libre(self):
        self.assertIn("def _solution_retenue", SOURCE_MAIN)
        self.assertIn("Solution retenue pour ce cas d'usage", SOURCE_MAIN)
        self.assertIn("Liste des objets retenus", SOURCE_MAIN)

    def test_consommation_coherente(self):
        import numpy as np
        import backend as B
        for nom in B.list_files("Cas d'usage réel"):
            inst, raw, meta = B.load_use_case(nom)
            items = B.generic_items(raw, meta)
            self.assertEqual(len(items), inst.n)
            self.assertEqual(list(items.columns), ["id", "libellé", "valeur", "consommation"])
            # Solution gloutonne réalisable : chaque ressource utilisée ne dépasse pas sa capacité.
            masque = np.zeros(inst.n, dtype=bool)
            charge = np.zeros(inst.m)
            for i in np.argsort(-inst.values / inst.weights.sum(axis=0)):
                if np.all(charge + inst.weights[:, i] <= inst.capacities):
                    masque[i] = True
                    charge += inst.weights[:, i]
            for c, cap in zip(meta["weight_columns"], meta["capacities"]):
                self.assertLessEqual(raw[masque][c].sum(), cap + 1e-6)
