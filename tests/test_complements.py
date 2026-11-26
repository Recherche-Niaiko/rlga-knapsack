# SPDX-License-Identifier: MIT
# Copyright (c) 2026 RALAIVAO Niaiko Michaël
"""Tests des méthodes complémentaires de la version 1.0.4 (F-01 table Q figée, F-02 témoin des fréquences).

Lancement : python -m unittest discover -s tests -v   (depuis 03_REALISATION_RL_GA_KP)
"""
import hashlib
import unittest

import numpy as np

import _commun  # noqa: F401
from _commun import QTABLE
from rlga_kp.controllers import make_controller, PolicyFrequencyController, METHOD_LABELS
from rlga_kp.ga import GAConfig, GeneticAlgorithm, N_ACTIONS
from rlga_kp.instances import generate_pisinger

CFG = GAConfig(n_generations=40, pop_size=30)


def _sha(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def _run(key, seed=0, **kw):
    inst = generate_pisinger("SC", 60, seed=3)
    ctrl = make_controller(key, **kw)
    res = GeneticAlgorithm(inst, CFG, ctrl, seed=seed).run()
    return ctrl, res


class TestTableFigee(unittest.TestCase):
    def test_table_identique_apres_execution(self):
        q0 = np.array(make_controller("GA-QL-T", qtable=QTABLE).Q0)
        for key in ("GA-QL-F", "GA-QL-F0"):
            ctrl, _ = _run(key, qtable=QTABLE)
            self.assertTrue(np.array_equal(ctrl.Q, q0), key)
        ctrl, _ = _run("GA-QL-T", qtable=QTABLE)
        self.assertFalse(np.array_equal(ctrl.Q, q0))      # la référence apprend bel et bien

    def test_fichier_de_la_table_jamais_modifie(self):
        avant = _sha(QTABLE)
        for key in ("GA-QL-F", "GA-QL-F0", "GA-QL-T"):
            _run(key, qtable=QTABLE)
        self.assertEqual(avant, _sha(QTABLE))

    def test_parametres_des_variantes(self):
        f = make_controller("GA-QL-F", qtable=QTABLE)
        f0 = make_controller("GA-QL-F0", qtable=QTABLE)
        t = make_controller("GA-QL-T", qtable=QTABLE)
        self.assertFalse(f.learn)
        self.assertFalse(f0.learn)
        self.assertTrue(t.learn)
        self.assertEqual((f.eps_start, f.eps_end), (0.05, 0.05))
        self.assertEqual((f0.eps_start, f0.eps_end), (0.0, 0.0))

    def test_glouton_choisit_le_maximum_unique(self):
        ctrl = make_controller("GA-QL-F0", qtable=QTABLE)
        ctrl.reset(generate_pisinger("SC", 60, seed=3), 40, np.random.default_rng(0))
        rng = np.random.default_rng(1)
        for s in range(27):
            q = ctrl.Q[s]
            if np.sum(q == q.max()) != 1:
                continue
            obs = {"diversity": [0.0, 0.03, 0.5][s // 9], "stagnation": [0, 5, 20][(s // 3) % 3],
                   "progress": [0.0, 0.4, 0.9][s % 3]}
            self.assertEqual(ctrl.state(obs), s)
            for _ in range(5):
                self.assertEqual(ctrl.select(obs), int(np.argmax(q)))
        self.assertEqual(ctrl.eps, 0.0)

    def test_variantes_non_prises_pour_des_hyperparametres(self):
        # les clés GA-QL-F / GA-QL-F0 ne doivent pas tomber dans la branche générique GA-QL-*
        self.assertIsNotNone(make_controller("GA-QL-F", qtable=QTABLE).Q0)
        self.assertIsNotNone(make_controller("GA-QL-F0", qtable=QTABLE).Q0)

    def test_libelles(self):
        for k in ("GA-QL-F", "GA-QL-F0", "GA-FREQ-P", "GA-FREQ-G"):
            self.assertIn(k, METHOD_LABELS)


class TestTemoinDesFrequences(unittest.TestCase):
    def setUp(self):
        rng = np.random.default_rng(5)
        self.f = rng.random((3, N_ACTIONS))
        self.f[:, 4] = 0.0                      # une action jamais choisie
        self.f /= self.f.sum(axis=1, keepdims=True)

    def _ctrl(self, **kw):
        c = PolicyFrequencyController(self.f, **kw)
        c.reset(generate_pisinger("SC", 60, seed=3), 100, np.random.default_rng(7))
        return c

    def test_normalisation_et_validation(self):
        c = PolicyFrequencyController(self.f * 10)
        self.assertTrue(np.allclose(c.freqs.sum(axis=1), 1.0))
        with self.assertRaises(ValueError):
            PolicyFrequencyController(np.zeros((3, N_ACTIONS)))
        with self.assertRaises(ValueError):
            PolicyFrequencyController(np.ones((3, N_ACTIONS - 1)))
        with self.assertRaises(ValueError):
            PolicyFrequencyController(None)

    def test_proportions_par_phase(self):
        c = self._ctrl()
        for ph, prog in enumerate((0.1, 0.5, 0.9)):
            obs = {"progress": prog, "diversity": 0.1, "stagnation": 0}
            tirages = np.bincount([c.select(obs) for _ in range(30000)], minlength=N_ACTIONS) / 30000
            self.assertLess(np.max(np.abs(tirages - self.f[ph])), 0.01)
            self.assertEqual(tirages[4], 0.0)                 # fréquence nulle : jamais tirée

    def test_independance_vis_a_vis_de_l_etat(self):
        a, b = self._ctrl(), self._ctrl()                     # même graine
        for g in range(200):
            p = (g % 100) / 100
            sa = a.select({"progress": p, "diversity": 0.0, "stagnation": 0})
            sb = b.select({"progress": p, "diversity": 0.9, "stagnation": 50})
            self.assertEqual(sa, sb)

    def test_distribution_globale(self):
        c = make_controller("GA-FREQ-G", freqs=self.f)
        c.reset(generate_pisinger("SC", 60, seed=3), 100, np.random.default_rng(1))
        self.assertEqual(c.cur.shape, (1, N_ACTIONS))
        self.assertTrue(np.allclose(c.cur[0], self.f.mean(axis=0)))

    def test_frequences_par_instance(self):
        inst = generate_pisinger("SC", 60, seed=3)
        autre = np.zeros(N_ACTIONS); autre[2] = 1.0
        c = PolicyFrequencyController(self.f, by_instance={inst.name: autre})
        c.reset(inst, 100, np.random.default_rng(0))
        obs = {"progress": 0.5, "diversity": 0.1, "stagnation": 0}
        self.assertTrue(all(c.select(obs) == 2 for _ in range(50)))
        c.reset(generate_pisinger("UC", 60, seed=4), 100, np.random.default_rng(0))   # instance inconnue : repli
        self.assertEqual(c.cur.shape, (3, N_ACTIONS))

    def test_execution_complete_et_reproductible(self):
        _, r1 = _run("GA-FREQ-P", freqs=self.f)
        _, r2 = _run("GA-FREQ-P", freqs=self.f)
        self.assertEqual(r1.value, r2.value)
        self.assertTrue(r1.feasible)
        self.assertEqual(len(r1.actions), CFG.n_generations)
        _, r3 = _run("GA-FREQ-G", freqs=self.f)
        self.assertTrue(r3.feasible)


if __name__ == "__main__":
    unittest.main()
