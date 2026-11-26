# SPDX-License-Identifier: MIT
# Copyright (c) 2026 RALAIVAO Niaiko Michaël
"""Analyse de la campagne F-03 (temps de calcul égal). Critères de lecture : docs/PLAN_CAMPAGNES_FUTURES.md (F-03).

Pour chaque campagne (E1, E2, E3) : écart moyen à temps égal par méthode, générations réalisées, tests appariés
(Wilcoxon sur moyennes par instance, Holm, A12), corrélation de Spearman avec le classement à générations égales,
contrôle séquentiel, et (E3) mise en regard avec la PLNE à 2 s (E3-bis).
Sortie : results/complements/f03/ANALYSE.md et comparaisons_<campagne>.csv.
"""
import json
import os

import numpy as np
import pandas as pd
from scipy import stats

from analyse_complements import CAMP, COMP, RES, comparer, md, par_instance

F03 = os.path.join(COMP, "f03")
BASE6 = ["GA", "GA-RAND", "GA-UCB", "GA-QL", "GA-QL-T", "GA-FIX-UX+BF3"]
TOUTES = BASE6 + ["GA-QL-F", "GA-FREQ-P"]
PAIRES = [("GA-QL-T", "GA"), ("GA-QL-T", "GA-RAND"), ("GA-QL-T", "GA-UCB"), ("GA-QL-T", "GA-QL"),
          ("GA-RAND", "GA"), ("GA-QL-F", "GA-QL-T"), ("GA-QL-F", "GA-RAND"), ("GA-FREQ-P", "GA-QL-T"),
          ("GA-FREQ-P", "GA-RAND"), ("GA-FIX-UX+BF3", "GA-QL-T")]


def charger_temps(c):
    return pd.read_csv(os.path.join(F03, CAMP[c], "runs_gap.csv"))


def charger_generations(c):
    """Écarts à générations égales : campagne d'origine + F-01 + F-02 (mêmes instances, mêmes graines)."""
    df = [pd.read_csv(os.path.join(RES, CAMP[c], "runs_gap.csv"))]
    for d in ("f01", "f02"):
        p = os.path.join(COMP, d, CAMP[c], "runs_gap.csv")
        if os.path.exists(p):
            df.append(pd.read_csv(p))
    return pd.concat(df, ignore_index=True)


def classement(df, methodes):
    return pd.Series({m: par_instance(df, m).mean() for m in methodes if (df.method == m).any()}).sort_values()


def analyse(c, sortie):
    t = charger_temps(c)
    g = charger_generations(c)
    methodes = [m for m in TOUTES if (t.method == m).any()]
    sortie.append(f"\n## {c.upper()} : écart moyen à temps égal\n")
    man = json.load(open(os.path.join(F03, CAMP[c], "MANIFESTE.json")))
    cd = man["controle_derive"]
    sortie.append(f"Budget de temps processeur : {man['budget_s']} s ; exécution : {man['mode']} ; contrôle de dérive "
                  f"(5 % des exécutions refaites à la fin) : {100 * cd['difference_relative_moyenne']:.2f} % sur "
                  f"{cd['n']} exécutions → **{cd['verdict']}** (seuil 5 %).\n")
    moy = pd.DataFrame({"écart à temps égal (%)": {m: par_instance(t, m).mean() for m in methodes},
                        "écart à générations égales (%)": {m: par_instance(g, m).mean() for m in methodes if (g.method == m).any()},
                        "générations réalisées (moyenne)": t.groupby("method").generations_realisees.mean().reindex(methodes)})
    moy["rang à temps égal"] = moy["écart à temps égal (%)"].rank()
    moy["rang à générations égales"] = moy["écart à générations égales (%)"].rank()
    sortie.append(md(moy.round(4)))
    base = [m for m in BASE6 if m in moy.index]
    rho, p = stats.spearmanr(moy.loc[base, "écart à temps égal (%)"], moy.loc[base, "écart à générations égales (%)"])
    sortie.append(f"\nCorrélation de Spearman des classements (six méthodes de base) : ρ = {rho:.3f} (p = {p:.3f}).\n")
    sortie.append("### Écart moyen par classe d'instances (temps égal)\n")
    cl = t[t.method.isin(methodes)].pivot_table(index="class", columns="method", values="gap_pct", aggfunc="mean")[methodes]
    sortie.append(md(cl.round(4)))
    comp = comparer(t, [p for p in PAIRES if p[0] in methodes and p[1] in methodes])
    comp.to_csv(os.path.join(F03, f"comparaisons_{c}.csv"), index=False)
    sortie.append("\n### Tests appariés à temps égal (Wilcoxon sur moyennes par instance, correction de Holm)\n")
    sortie.append(md(comp.round(4)))
    sortie.append("\nA12 = probabilité que la méthode A ait le plus petit écart ; 0,5 = aucune différence.\n")
    ctrl = pd.read_csv(os.path.join(F03, CAMP[c], "controle_derive.csv"))
    sortie.append("### Contrôle de dérive (générations réalisées, première exécution et répétition)\n")
    sortie.append(md(ctrl.groupby("method")[["generations_premiere", "generations_repetition", "difference_relative"]].mean().round(3)))
    return t, g, moy


def e3_bis(t, sortie):
    """PLNE à 2 s (E3-bis) contre les variantes à temps égal : même référence par instance que runs_gap."""
    p = os.path.join(RES, "e3_mkp", "e3_bis_budget_egal.csv")
    if not os.path.exists(p):
        return
    b = pd.read_csv(p)
    ref = t.groupby("instance").reference.first()
    b = b[b.instance.isin(ref.index)].copy()
    b["gap_plne"] = 100 * (b.instance.map(ref) - b.valeur) / b.instance.map(ref)
    m = t.groupby(["instance", "method"]).gap_pct.mean().unstack()
    lignes = []
    for k in ["GA", "GA-RAND", "GA-UCB", "GA-QL", "GA-QL-T", "GA-QL-F", "GA-FREQ-P", "GA-FIX-UX+BF3"]:
        x, y = m[k].reindex(b.instance).values, b.gap_plne.values
        d = x - y
        lignes.append({"méthode (2 s de calcul)": k, "écart moyen (%)": x.mean(), "écart PLNE 2 s (%)": y.mean(),
                       "méthode meilleure": int((d < -1e-9).sum()), "égalités": int((np.abs(d) <= 1e-9).sum()),
                       "PLNE meilleure": int((d > 1e-9).sum()), "p (Wilcoxon, non corrigé)": stats.wilcoxon(x, y).pvalue})
    sortie.append("\n### Mise en regard avec la PLNE à 2 s (E3-bis)\n")
    sortie.append(f"{len(b)} instances ; statuts de la PLNE : {b.statut.value_counts().to_dict()}.\n")
    sortie.append(md(pd.DataFrame(lignes).round(4)))


def main():
    sortie = ["# Analyse de la campagne F-03 : temps de calcul égal\n",
              "Critères de lecture fixés à l'avance : `docs/PLAN_CAMPAGNES_FUTURES.md` (F-03). Aucun seuil ajouté après coup.\n"]
    for c in ("e1", "e2", "e3"):
        if os.path.exists(os.path.join(F03, CAMP[c], "runs_gap.csv")):
            t, g, moy = analyse(c, sortie)
            if c == "e3":
                e3_bis(t, sortie)
    with open(os.path.join(F03, "ANALYSE.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(sortie) + "\n")
    print("écrit :", os.path.join(F03, "ANALYSE.md"))


if __name__ == "__main__":
    main()
