# SPDX-License-Identifier: MIT
# Copyright (c) 2026 RALAIVAO Niaiko Michaël
"""Prépare les résultats de référence des expériences reproductibles (à lancer après chaque campagne).

Lit les fichiers de résultats des campagnes (jamais modifiés) et écrit de petits fichiers dans
app_taipy/assets/references/ (écarts moyens par méthode et périmètre) et copie les figures de la page de
présentation dans app_taipy/assets/figures/. Aucun calcul long n'est fait au démarrage de l'application.

    python app_taipy/preparer_references.py
"""
import os
import shutil

import pandas as pd

APP = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(os.path.dirname(APP), "results")
SORTIE = os.path.join(APP, "assets", "references")
FIGS = os.path.join(APP, "assets", "figures")
COMP = os.path.join(RES, "complements")

LIBELLES = {"GREEDY": "Glouton étendu", "DP": "Programmation dynamique", "MILP": "PLNE (HiGHS, Branch-and-Cut)",
            "GA": "AG standard (1P + BF 1/n)", "GA-RAND": "AG opérateurs aléatoires", "GA-UCB": "AG + bandit UCB1",
            "GA-QL": "AG + Q-learning (en ligne)", "GA-QL-T": "AG + Q-learning pré-entraîné",
            "GA-FIX-UX+BF3": "AG fixe UX + BF3 (oracle de la calibration)",
            "GA-QL-F": "AG + Q-learning, table figée", "GA-FREQ-P": "AG + fréquences de la politique (témoin sans état)"}


def lignes(sid, df, perimetre, methodes):
    out = []
    for m in methodes:
        d = df[df.method == m]
        if len(d):
            out.append({"id": sid, "code": m, "méthode": LIBELLES.get(m, m),
                        "écart moyen (%)": d.groupby("instance").gap_pct.mean().mean(),
                        "instances": d.instance.nunique(), "périmètre": perimetre})
    return out


def main():
    os.makedirs(SORTIE, exist_ok=True)
    rows = []
    e1 = pd.read_csv(os.path.join(RES, "e1_kp01_generes", "runs_gap.csv"))
    f01 = pd.read_csv(os.path.join(COMP, "f01", "e1_kp01_generes", "runs_gap.csv"))
    f02 = pd.read_csv(os.path.join(COMP, "f02", "e1_kp01_generes", "runs_gap.csv"))
    sc = ["GA", "GA-RAND", "GA-QL", "GA-QL-T", "GA-FIX-UX+BF3"]
    rows += lignes("SF-2", e1[e1["class"] == "SC"], "E1, classe SC : 9 instances × 10 graines", sc)
    e2 = pd.read_csv(os.path.join(RES, "e2_kp01_benchmarks", "runs_gap.csv"))
    jk = e2[e2["class"] == "JOOKEN"]
    rows += lignes("SF-3", jk, "E2, instances de Jooken : 16 instances × 10 graines", ["GA", "GA-RAND", "GA-QL-T"])
    ref = pd.read_csv(os.path.join(RES, "e2_kp01_benchmarks", "references.csv"))
    ref = ref[ref["class"] == "JOOKEN"].set_index("instance")
    rr = jk.groupby("instance").reference.first()
    milp = (100 * (rr - ref.loc[rr.index, "milp"]) / rr).dropna()
    rows.append({"id": "SF-3", "code": "MILP", "méthode": LIBELLES["MILP"], "écart moyen (%)": milp.mean(),
                 "instances": len(milp), "périmètre": "E2, Jooken, PLNE limitée à 60 s"})
    e3 = pd.read_csv(os.path.join(RES, "e3_mkp", "runs_gap.csv"))
    rows += lignes("SF-4", e3[e3["class"] == "MKP-OR5x100"], "E3, OR5x100 : 30 instances × 10 graines", sc)
    sca = pd.read_csv(os.path.join(RES, "e5_scalabilite", "scalability.csv"))
    s2 = sca[(sca["class"] == "UC") & (sca.n == 2000)].groupby("method").value.mean()
    opt = max(s2.get("DP", 0), s2.get("MILP", 0))
    for m in ("GREEDY", "GA", "GA-QL-T"):
        rows.append({"id": "SF-5", "code": m, "méthode": LIBELLES[m], "écart moyen (%)": 100 * (opt - s2[m]) / opt,
                     "instances": 1, "périmètre": "E5, classe UC, n = 2 000 : 3 graines"})
    cu = pd.read_csv(os.path.join(os.path.dirname(APP), "cas_usage", "resultats_cas_usage.csv"))
    cu = cu[cu["cas"] == "placement_vm_cloud"]
    cod = {v: k for k, v in LIBELLES.items()}
    for _, r in cu.iterrows():
        if r["méthode"] in cod and pd.notna(r["écart moyen (%)"]):
            rows.append({"id": "SF-6", "code": cod[r["méthode"]], "méthode": r["méthode"],
                         "écart moyen (%)": r["écart moyen (%)"], "instances": 1,
                         "périmètre": "Cas d'usage, 300 demandes de machines virtuelles"})
    a = pd.concat([e1, f01, f02], ignore_index=True)
    rows += lignes("SF-7", a[a["class"] == "SC"], "E1, classe SC : 9 instances × 10 graines",
                   ["GA-RAND", "GA-FREQ-P", "GA-QL-F", "GA-QL-T"])
    pd.DataFrame(rows).to_csv(os.path.join(SORTIE, "references_figees.csv"), index=False)
    # figures de la page de présentation (variantes claire et sombre)
    os.makedirs(FIGS, exist_ok=True)
    for f in ("fig01_e1_ecart_par_classe", "fig04_politique_actions", "fig03_e3_ecart_par_classe"):
        shutil.copy(os.path.join(RES, "figures", f + ".png"), os.path.join(FIGS, f + ".png"))
        shutil.copy(os.path.join(RES, "figures", "sombre", f + ".png"), os.path.join(FIGS, f + "_sombre.png"))
    print(f"{len(rows)} lignes de référence écrites dans {SORTIE}")


if __name__ == "__main__":
    main()
