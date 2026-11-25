# SPDX-License-Identifier: MIT
# Copyright (c) 2026 RALAIVAO Niaiko Michaël
"""Exp. 0 — Choix de la récompense (R1, R2, R3).

Pour chaque récompense, une Q-table est apprise hors ligne sur les classes faciles UC, WC et SS (n = 100 et 200,
mêmes instances que Q_OOD), puis appliquée sans modification (GA-QL-T) aux instances de calibration
SC, ASC et UC (n = 500, graines 900 et 901, disjointes des instances de test), avec 6 graines d'exécution.
    R1 : "improve"          amélioration relative du meilleur
    R2 : "improve+success"  R1 + taux de descendants meilleurs que leurs parents
    R3 : "improve+div"      R1 − pénalité de perte de diversité
Sortie : results/exp0_recompenses/{Q_R*.json, runs_gap.csv, ecart_par_classe.csv}.
Usage : python experiments/exp0_recompenses.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pandas as pd

from common import RESULTS, attach_reference, run_campaign
from rlga_kp.ga import GAConfig
from rlga_kp.instances import generate_pisinger
from rlga_kp.training import train_qtable

MODES = {"R1": "improve", "R2": "improve+success", "R3": "improve+div"}
OUT = os.path.join(RESULTS, "exp0_recompenses")

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    train = [generate_pisinger(k, n, seed=500 + i) for k in ["UC", "WC", "SS"] for n in (100, 200) for i in range(2)]
    tests = [generate_pisinger(k, 500, seed=900 + i) for k in ["SC", "ASC", "UC"] for i in range(2)]
    ref = pd.read_csv(os.path.join(RESULTS, "exp0_pilot", "references.csv"))
    frames = []
    for tag, mode in MODES.items():
        cfg = GAConfig(n_generations=200, reward_mode=mode)
        ctrl, _ = train_qtable(train, n_episodes_per_instance=4, cfg=cfg, seed=1)
        qpath = os.path.join(OUT, f"Q_{tag}.json")
        ctrl.save(qpath)
        df = run_campaign(f"exp0_recompenses/{tag}", tests, ["GA-QL-T"], range(6), cfg_kw={"n_generations": 200},
                          ctrl_kw={"GA-QL-T": {"qtable": qpath}})
        df["recompense"] = tag
        frames.append(df)
    runs = pd.concat(frames)
    # une seule référence par instance : meilleure valeur connue sur l'ensemble des récompenses
    runs = attach_reference(runs, ref)
    runs.to_csv(os.path.join(OUT, "runs_gap.csv"), index=False)
    tab = runs.pivot_table(index="recompense", columns="class", values="gap_pct", aggfunc="mean").round(4)
    tab.to_csv(os.path.join(OUT, "ecart_par_classe.csv"))
    print(tab.to_string())
