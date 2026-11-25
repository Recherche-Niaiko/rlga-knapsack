# SPDX-License-Identifier: MIT
# Copyright (c) 2026 RALAIVAO Niaiko Michaël
"""Exp. 0 — Neuf configurations fixes d'opérateurs (croisement × mutation), tableau « Configurations fixes ».

Instances de calibration (SC, ASC et UC, n = 500, graines 900 et 901 ; disjointes des instances de test),
6 exécutions par configuration, budget identique (100 individus × 200 générations).
Références : celles de exp0_pilot (results/exp0_pilot/references.csv).
Sortie : results/exp0_pilot_fixed/{runs.csv, runs_gap.csv, ecart_par_classe.csv}.
Usage : python experiments/exp0_configs_fixes.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pandas as pd

from common import RESULTS, attach_reference, run_campaign
from rlga_kp.ga import ACTION_LABELS
from rlga_kp.instances import generate_pisinger

if __name__ == "__main__":
    tests = [generate_pisinger(k, 500, seed=900 + i) for k in ["SC", "ASC", "UC"] for i in range(2)]
    ref = pd.read_csv(os.path.join(RESULTS, "exp0_pilot", "references.csv"))
    keys = [f"GA-FIX-{a}" for a in ACTION_LABELS]
    df = run_campaign("exp0_pilot_fixed", tests, keys, range(6), cfg_kw={"n_generations": 200})
    df = attach_reference(df, ref)
    out = os.path.join(RESULTS, "exp0_pilot_fixed")
    df.to_csv(os.path.join(out, "runs_gap.csv"), index=False)
    tab = df.pivot_table(index="method", columns="class", values="gap_pct", aggfunc="mean")
    tab["Moyenne"] = tab.mean(axis=1)
    tab = tab.sort_values("Moyenne").round(4)
    tab.to_csv(os.path.join(out, "ecart_par_classe.csv"))
    print(tab.to_string())
