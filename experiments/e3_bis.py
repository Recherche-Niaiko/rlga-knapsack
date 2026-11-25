# SPDX-License-Identifier: MIT
# Copyright (c) 2026 RALAIVAO Niaiko Michaël
"""
Campagne complémentaire E3-bis : PLNE (HiGHS) sur les 58 instances du sac à dos multidimensionnel de E3,
sans toucher aux exécutions de l'algorithme génétique ni aux références existantes.

    python experiments/e3_bis.py budget   # PLNE à budget de temps égal à celui de l'AG (≈ 2 s), 58 instances
    python experiments/e3_bis.py longue   # PLNE plafonnée à 1 h, sur les instances non prouvées optimales en 60 s

Sorties : results/e3_mkp/e3_bis_budget_egal.csv et results/e3_mkp/e3_bis_longue.csv
(la seconde est écrite instance par instance : elle peut être interrompue et reprise).
HiGHS : mip_rel_gap = 0 (voir rlga_kp/exact.py).
"""
from __future__ import annotations

import os
import sys

import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from rlga_kp.exact import solve_milp
from rlga_kp.instances import load_orlib_mkp

SORTIE = os.path.join(ROOT, "results", "e3_mkp")


def instances():
    insts = (load_orlib_mkp("chubeas/OR5x100") + load_orlib_mkp("chubeas/OR10x100")[:10]
             + load_orlib_mkp("chubeas/OR5x250")[:10] + load_orlib_mkp("sac94/weing"))
    return insts


def lancer(mode: str) -> None:
    refs = pd.read_csv(os.path.join(SORTIE, "references.csv")).set_index("instance")
    limite, fichier = (2.0, "e3_bis_budget_egal.csv") if mode == "budget" else (3600.0, "e3_bis_longue.csv")
    chemin = os.path.join(SORTIE, fichier)
    faits = set(pd.read_csv(chemin)["instance"]) if os.path.exists(chemin) else set()
    for inst in instances():
        nom = inst.name
        if nom in faits:
            continue
        if mode == "longue" and refs.loc[nom, "milp_status"] == "optimal":
            continue
        r = solve_milp(inst, time_limit=limite)
        ligne = {"instance": nom, "limite_s": limite, "valeur": r["value"], "temps_s": round(r["time"], 3),
                 "statut": r["status"], "borne_duale": r.get("bound"), "milp_60s": refs.loc[nom, "milp"],
                 "reference": refs.loc[nom, "optimum_file"] if "optimum_file" in refs.columns else None}
        pd.DataFrame([ligne]).to_csv(chemin, mode="a", header=not os.path.exists(chemin), index=False)
        print(nom, ligne["valeur"], ligne["statut"], ligne["temps_s"], flush=True)


if __name__ == "__main__":
    lancer(sys.argv[1] if len(sys.argv) > 1 else "budget")
