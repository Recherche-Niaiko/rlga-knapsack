# SPDX-License-Identifier: MIT
# Copyright (c) 2026 RALAIVAO Niaiko Michaël
"""Mode « budget de temps » de l'AG (campagne F-03) : non-régression du mode par défaut et propriétés du mode « temps »."""
import time
import unittest

import numpy as np

import _commun  # noqa: F401
from _commun import QTABLE
from rlga_kp.controllers import make_controller
from rlga_kp.ga import GAConfig, GeneticAlgorithm, time_grid_curve
from rlga_kp.instances import generate_pisinger


def _inst():
    return generate_pisinger("SC", 80, seed=3)


class TestModeParDefaut(unittest.TestCase):
    def test_generations_explicite_identique_au_defaut(self):
        a = GeneticAlgorithm(_inst(), GAConfig(n_generations=30, pop_size=30), make_controller("GA-RAND"), seed=1).run()
        b = GeneticAlgorithm(_inst(), GAConfig(n_generations=30, pop_size=30, budget="generations", time_budget=0.01),
                             make_controller("GA-RAND"), seed=1).run()
        self.assertEqual(a.curve, b.curve)
        self.assertEqual(a.actions, b.actions)
        self.assertEqual(a.generations, 30)
        self.assertEqual(a.elapsed, [])            # rien enregistré hors du mode « temps »

    def test_progression_par_generations(self):
        ga = GeneticAlgorithm(_inst(), GAConfig(n_generations=20, pop_size=20), make_controller("GA"), seed=0)
        obs = ga.observation(10, np.ones(20), 1.0, 0, np.zeros((20, 80)))
        self.assertAlmostEqual(obs["progress"], 0.5)


class TestModeTemps(unittest.TestCase):
    def _run(self, key="GA-RAND", budget=0.4, **kw):
        cfg = GAConfig(pop_size=30, budget="temps", time_budget=budget, **kw)
        t = time.process_time()
        res = GeneticAlgorithm(_inst(), cfg, make_controller(key, **({"qtable": QTABLE} if key.startswith("GA-QL-") else {})),
                               seed=2).run()
        return res, time.process_time() - t

    def test_arret_au_budget(self):
        res, dt = self._run(budget=0.4)
        self.assertGreater(res.generations, 5)
        self.assertGreaterEqual(res.elapsed[-1], 0.4)
        self.assertLess(res.elapsed[-1], 0.4 + 0.15)            # une génération de dépassement au plus
        self.assertLess(dt, 0.4 + 0.3)

    def test_plafond_de_generations(self):
        res, _ = self._run(budget=5.0, max_generations=7)
        self.assertEqual(res.generations, 7)

    def test_progression_observee_croit_vers_un(self):
        res, _ = self._run(key="GA-QL-T", budget=0.3, est_generations=50)
        self.assertEqual(len(res.elapsed), res.generations)
        self.assertTrue(all(b >= a for a, b in zip(res.elapsed, res.elapsed[1:])))

    def test_sans_budget_refuse(self):
        with self.assertRaises(ValueError):
            GeneticAlgorithm(_inst(), GAConfig(pop_size=20, budget="temps"), make_controller("GA"), seed=0).run()

    def test_grille_de_temps(self):
        res, _ = self._run(budget=0.4)
        g = time_grid_curve(res, 0.4, 50)
        self.assertEqual(len(g), 50)
        self.assertTrue(np.all(np.diff(g) >= -1e-12))           # meilleure valeur : non décroissante
        self.assertAlmostEqual(g[-1], res.value, places=6)

    def test_valeur_faisable(self):
        res, _ = self._run(budget=0.2)
        self.assertTrue(res.feasible)


if __name__ == "__main__":
    unittest.main()
