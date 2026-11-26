# SPDX-License-Identifier: MIT
# Copyright (c) 2026 RALAIVAO Niaiko Michaël
"""Analyse des campagnes F-01 et F-02 (plan : docs/PLAN_CAMPAGNES_FUTURES.md ; critères fixés le 25/11/2026).

Écart moyen par instance (10 graines), Wilcoxon apparié, correction de Holm par campagne, A12 de Vargha-Delaney
(probabilité que la première méthode ait le plus petit écart), bilan victoires/égalités/défaites.
Sortie : results/complements/f01/ANALYSE.md et results/complements/f02/ANALYSE.md.
"""
import os
import sys

import numpy as np
import pandas as pd
from scipy import stats

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(ROOT, "results")
COMP = os.path.join(RES, "complements")
CAMP = {"e1": "e1_kp01_generes", "e2": "e2_kp01_benchmarks", "e3": "e3_mkp"}
EPS = 1e-9


def charger(dossier, camp):
    base = pd.read_csv(os.path.join(RES, CAMP[camp], "runs_gap.csv"))
    ext = [pd.read_csv(os.path.join(COMP, d, CAMP[camp] + suf, "runs_gap.csv")) for d, suf in dossier]
    return pd.concat([base] + ext, ignore_index=True)


def par_instance(df, m):
    return df[df.method == m].groupby("instance").gap_pct.mean()


def a12(x, y):
    d = np.subtract.outer(np.asarray(x), np.asarray(y))
    return (np.sum(d < 0) + 0.5 * np.sum(d == 0)) / d.size


def holm(p):
    o = np.argsort(p); m = len(p); adj = np.empty(m); run = 0.0
    for r, i in enumerate(o):
        run = max(run, (m - r) * p[i]); adj[i] = min(1.0, run)
    return adj


def comparer(df, paires):
    lignes, ps = [], []
    for a, b in paires:
        x, y = par_instance(df, a), par_instance(df, b)
        idx = x.index.intersection(y.index)
        x, y = x[idx], y[idx]
        d = (x - y).values
        p = 1.0 if np.all(np.abs(d) < EPS) else stats.wilcoxon(x, y).pvalue
        ps.append(p)
        lignes.append({"A": a, "B": b, "n_instances": len(idx), "ecart_A": x.mean(), "ecart_B": y.mean(),
                       "diff_A_moins_B": d.mean(), "A12": a12(x, y), "A_meilleur": int(np.sum(d < -EPS)),
                       "egalites": int(np.sum(np.abs(d) <= EPS)), "A_moins_bon": int(np.sum(d > EPS)), "p": p})
    adj = holm(np.array(ps))
    for l, q in zip(lignes, adj):
        l["p_Holm"] = q
    return pd.DataFrame(lignes)


def tableau_moyennes(df, methodes):
    d = df[df.method.isin(methodes)]
    t = d.pivot_table(index="class", columns="method", values="gap_pct", aggfunc="mean")[methodes]
    t.loc["TOUTES"] = [par_instance(df, m).mean() for m in methodes]
    return t.round(4)


def md(df):
    return df.to_markdown(floatfmt=".4f") if hasattr(df, "to_markdown") else df.to_string()


def freq_realisee(dossier, camp, m):
    z = np.load(os.path.join(COMP if dossier else RES, dossier or "", CAMP[camp] + ("" if dossier else ""), "curves.npz"))
    return z


def calibration():
    """Écart absolu moyen entre les fréquences réalisées par phase du témoin et celles de GA-QL-T (E1)."""
    t = np.load(os.path.join(RES, CAMP["e1"], "curves.npz"))
    f = np.load(os.path.join(COMP, "f02", CAMP["e1"], "curves.npz"))
    kt = {str(k).split("||")[0]: i for i, k in enumerate(t["keys"]) if str(k).endswith("||GA-QL-T")}
    kf = {str(k).split("||")[0]: i for i, k in enumerate(f["keys"]) if str(k).endswith("||GA-FREQ-P")}
    ecarts = [np.abs(t["phase_freq"][kt[n]] - f["phase_freq"][kf[n]]).mean() for n in kt if n in kf]
    return float(np.mean(ecarts)), float(np.max(ecarts)), len(ecarts)


def main():
    out = []
    # ── F-01 ──
    out.append("# Analyse de F-01 : table Q figée pendant le test\n")
    for c in ("e1", "e2", "e3"):
        df = charger([("f01", "")], c)
        ms = ["GA", "GA-RAND", "GA-QL-T", "GA-QL-F", "GA-QL-F0"] + (["GA-FIX-UX+BF3"] if (df.method == "GA-FIX-UX+BF3").any() else [])
        cmp = comparer(df, [("GA-QL-F", "GA-QL-T"), ("GA-QL-F", "GA-RAND"), ("GA-QL-F0", "GA-QL-F")])
        out += [f"\n## {CAMP[c]}\n\nÉcart moyen (%) par classe :\n", md(tableau_moyennes(df, ms)),
                "\nComparaisons appariées par instance (Holm sur 3) :\n", md(cmp.round(4))]
        cmp.to_csv(os.path.join(COMP, "f01", f"comparaisons_{c}.csv"), index=False)
        tableau_moyennes(df, ms).to_csv(os.path.join(COMP, "f01", f"ecarts_{c}.csv"))
    open(os.path.join(COMP, "f01", "ANALYSE.md"), "w", encoding="utf-8").write("\n".join(out) + "\n")
    # ── F-02 ──
    out = ["# Analyse de F-02 : témoin des fréquences de la politique\n"]
    moy, mx, n = calibration()
    out.append(f"\nCalibration (E1, {n} instances) : écart absolu moyen entre fréquences réalisées par phase du témoin "
               f"et celles de GA-QL-T = {moy:.4f} (maximum {mx:.4f}).\n")
    for c in ("e1", "e2"):
        df = charger([("f01", ""), ("f02", "")] + ([("f02", "_loo")] if c == "e1" else []), c)
        if c == "e1":                                    # le témoin LOO porte le même nom de méthode : on le renomme
            loo = pd.read_csv(os.path.join(COMP, "f02", CAMP[c] + "_loo", "runs_gap.csv"))
            loo["method"] = "GA-FREQ-P-LOO"
            df = pd.concat([df[~((df.method == "GA-FREQ-P") & df.instance.isin(loo.instance) & False)], loo], ignore_index=True)
            # (les lignes GA-FREQ-P de f02/e1 et f02/e1_loo ont été concaténées : on retire les doublons)
            d1 = pd.read_csv(os.path.join(COMP, "f02", CAMP[c], "runs_gap.csv"))
            df = pd.concat([pd.read_csv(os.path.join(RES, CAMP[c], "runs_gap.csv")),
                            pd.read_csv(os.path.join(COMP, "f01", CAMP[c], "runs_gap.csv")), d1, loo], ignore_index=True)
        ms = ["GA", "GA-RAND", "GA-FREQ-G", "GA-FREQ-P"] + (["GA-FREQ-P-LOO"] if c == "e1" else []) + \
             ["GA-QL-F", "GA-QL-T", "GA-FIX-UX+BF3"]
        paires = [("GA-QL-T", "GA-FREQ-P"), ("GA-FREQ-P", "GA-RAND"), ("GA-FREQ-P", "GA-FREQ-G")]
        cmp = comparer(df, paires)
        out += [f"\n## {CAMP[c]}\n\nÉcart moyen (%) par classe :\n", md(tableau_moyennes(df, ms)),
                "\nComparaisons appariées (Holm sur 3) :\n", md(cmp.round(4))]
        if c == "e1":
            cmp2 = comparer(df, [("GA-QL-T", "GA-FREQ-P-LOO")])
            out += ["\nSensibilité (fréquences en laisser-une-instance-dehors) :\n", md(cmp2.round(4))]
            cmp = pd.concat([cmp, cmp2])
        cmp.to_csv(os.path.join(COMP, "f02", f"comparaisons_{c}.csv"), index=False)
        tableau_moyennes(df, ms).to_csv(os.path.join(COMP, "f02", f"ecarts_{c}.csv"))
    open(os.path.join(COMP, "f02", "ANALYSE.md"), "w", encoding="utf-8").write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
