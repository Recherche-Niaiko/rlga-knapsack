# SPDX-License-Identifier: MIT
# Copyright (c) 2026 RALAIVAO Niaiko Michaël
"""Compare les sorties d'une reproduction à celles de référence (celles du mémoire).

    python reproduction/comparer.py <racine_reproduction> [<racine_reference>]

Compare les tableaux CSV de results/analyse/ (écarts, rangs, tests) avec une tolérance de 1e-9 : l'AG est
amorcé par graine, les écarts doivent être identiques. Les temps de calcul (temps*.csv, colonnes « time »,
« temps ») dépendent de la machine et sont ignorés. Version : 1.0.2-dev.
"""
from __future__ import annotations

import glob
import os
import sys

import numpy as np
import pandas as pd

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def comparer(rep, ref):
    ok, ko, absents = 0, [], []
    for p in sorted(glob.glob(os.path.join(ref, "results", "analyse", "**", "*.csv"), recursive=True)):
        rel = os.path.relpath(p, ref)
        if os.path.basename(p).startswith("temps"):
            continue
        q = os.path.join(rep, rel)
        if not os.path.exists(q):
            absents.append(rel)
            continue
        a, b = pd.read_csv(p), pd.read_csv(q)
        if a.shape != b.shape or list(a.columns) != list(b.columns):
            ko.append((rel, "forme ou colonnes différentes"))
            continue
        num = a.select_dtypes(include=[np.number]).columns
        diff = float(np.nanmax(np.abs(a[num].to_numpy() - b[num].to_numpy()))) if len(num) else 0.0
        autres = [c for c in a.columns if c not in num]
        if diff > 1e-9 or not a[autres].equals(b[autres]):
            ko.append((rel, f"écart numérique maximal {diff:.3g}"))
        else:
            ok += 1
    return ok, ko, absents


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    rep = sys.argv[1]
    ref = sys.argv[2] if len(sys.argv) > 2 else RACINE
    ok, ko, absents = comparer(rep, ref)
    print(f"identiques : {ok} ; différents : {len(ko)} ; absents de la reproduction : {len(absents)}")
    for r, m in ko:
        print("  DIFFÉRENT", r, "—", m)
    for r in absents:
        print("  ABSENT   ", r)
