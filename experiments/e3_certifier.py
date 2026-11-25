# SPDX-License-Identifier: MIT
# Copyright (c) 2026 RALAIVAO Niaiko Michaël
"""
Recalcule les écarts de la campagne E3 avec les optimums certifiés par E3-bis « longue ».

Aucune exécution de l'algorithme génétique n'est relancée : seules les valeurs de référence changent.
Pour chaque instance prouvée optimale par la PLNE plafonnée à 1 h (statut « optimal »), la valeur certifiée
est ajoutée à references.csv (colonne « certifie ») puis runs_gap.csv est régénéré à partir de runs.csv.
Les anciens fichiers sont conservés (suffixe _v1.0.1).

    python experiments/e3_certifier.py
"""
from __future__ import annotations

import os
import shutil
import sys

import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "experiments"))
from common import attach_reference

E3 = os.path.join(ROOT, "results", "e3_mkp")


def main() -> None:
    longue = pd.read_csv(os.path.join(E3, "e3_bis_longue.csv"))
    longue = longue[longue["statut"] == "optimal"].set_index("instance")["valeur"]
    for f in ("references.csv", "runs_gap.csv"):
        sauvegarde = os.path.join(E3, f.replace(".csv", "_v1.0.1.csv"))
        if not os.path.exists(sauvegarde):
            shutil.copy(os.path.join(E3, f), sauvegarde)
    ref = pd.read_csv(os.path.join(E3, "references_v1.0.1.csv"))
    ref["certifie"] = ref["instance"].map(longue)
    ref.to_csv(os.path.join(E3, "references.csv"), index=False)
    runs = pd.read_csv(os.path.join(E3, "runs.csv"))
    attach_reference(runs, ref).to_csv(os.path.join(E3, "runs_gap.csv"), index=False)
    print(f"{ref['certifie'].notna().sum()} optimums certifiés intégrés")


if __name__ == "__main__":
    main()
