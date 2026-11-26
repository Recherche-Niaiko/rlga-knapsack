# SPDX-License-Identifier: MIT
# Copyright (c) 2026 RALAIVAO Niaiko Michaël
"""
Campagnes complémentaires de la version 1.0.4 (plan : docs/PLAN_CAMPAGNES_FUTURES.md).

  python experiments/complements.py garde                  # garde-fou de reproductibilité (petit calcul)
  python experiments/complements.py f02-freq --execute     # fréquences d'actions (sources 1 et 2)
  python experiments/complements.py f01 [e1 e2 e3] --execute   # table Q figée (GA-QL-F, GA-QL-F0)
  python experiments/complements.py f02 [e1 e2] --execute     # témoin des fréquences (GA-FREQ-P, GA-FREQ-G)

Garanties :
  * aucune campagne ne démarre sans l'option --execute ;
  * rien n'est écrit en dehors de results/complements/ (les résultats existants ne sont jamais touchés) ;
  * mêmes instances, mêmes graines (0 à 9) et même configuration (200 générations, 100 individus)
    que E1, E2 et E3 ; écarts calculés avec les references.csv existants (aucun appel à la PLNE) ;
  * chaque dossier de sortie reçoit un MANIFESTE.json (date, commit, versions, graines, durée).
"""
import json
import os
import platform
import subprocess
import sys
import time
from concurrent.futures import ProcessPoolExecutor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import pandas as pd

from common import MP, N_WORKERS, RESULTS, ROOT, attach_reference, run_campaign
from rlga_kp.controllers import PROG_THRESHOLDS, _bin, make_controller
from rlga_kp.ga import GAConfig, GeneticAlgorithm, N_ACTIONS
from rlga_kp.instances import generate_pisinger, load_jooken, load_kp01_large_scale, load_orlib_mkp

SEEDS = range(10)
CFG = {"n_generations": 200, "pop_size": 100}
QT = os.path.join(RESULTS, "qtables", "Q_OOD.json")
OUT = os.path.join(RESULTS, "complements")
CAMPAGNES = {"e1": "e1_kp01_generes", "e2": "e2_kp01_benchmarks", "e3": "e3_mkp"}


def log(*a):
    msg = time.strftime("%H:%M:%S ") + " ".join(str(x) for x in a)
    print(msg, flush=True)
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "complements.log"), "a") as f:
        f.write(msg + "\n")


# ── instances : identiques à celles de run_all.py ─────────────────────────────────────────
def instances_e1():
    return [generate_pisinger(k, n, seed=i) for k in ["UC", "WC", "SC", "ISC", "ASC", "SS"]
            for n in (200, 500, 1000) for i in range(3)]


def instances_e2():
    return load_kp01_large_scale(max_n=2000) + load_jooken()


def instances_e3():
    insts = (load_orlib_mkp("chubeas/OR5x100") + load_orlib_mkp("chubeas/OR10x100")[:10]
             + load_orlib_mkp("chubeas/OR5x250")[:10] + load_orlib_mkp("sac94/weing"))
    for i in insts:
        i.klass = "MKP-" + i.meta["subset"].split("/")[-1]
    return insts


INSTANCES = {"e1": instances_e1, "e2": instances_e2, "e3": instances_e3}


def instances_entrainement():
    """Les 12 instances d'entraînement de Q_OOD (UC, WC, SS ; n = 100, 200 ; graines 500 et 501)."""
    return [generate_pisinger(k, n, seed=500 + i) for k in ["UC", "WC", "SS"] for n in (100, 200)
            for i in range(2)]


# ── manifeste et écarts ───────────────────────────────────────────────────────────────────
def _commit():
    try:
        r = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True)
        d = subprocess.run(["git", "status", "--short", "rlga_kp", "experiments"], cwd=ROOT,
                           capture_output=True, text=True)
        return r.stdout.strip() + (" (+ modifications non commitées)" if d.stdout.strip() else "")
    except Exception:
        return "inconnu"


def ecrire_manifeste(dossier, **extra):
    m = {"date": time.strftime("%Y-%m-%d %H:%M:%S"), "commit": _commit(),
         "python": platform.python_version(), "numpy": np.__version__, "pandas": pd.__version__,
         "graines": list(SEEDS), "configuration": CFG, "qtable": os.path.relpath(QT, ROOT), **extra}
    with open(os.path.join(dossier, "MANIFESTE.json"), "w") as f:
        json.dump(m, f, indent=2, ensure_ascii=False)


def finir(sous_dossier, campagne, df, **extra):
    """Écart avec le references.csv EXISTANT de la campagne d'origine, puis manifeste."""
    ref = pd.read_csv(os.path.join(RESULTS, CAMPAGNES[campagne], "references.csv"))
    d = attach_reference(df, ref)
    dossier = os.path.join(RESULTS, sous_dossier)
    d.to_csv(os.path.join(dossier, "runs_gap.csv"), index=False)
    ecrire_manifeste(dossier, campagne_origine=CAMPAGNES[campagne], **extra)
    log(sous_dossier, "\n" + d.pivot_table(index="class", columns="method", values="gap_pct",
                                          aggfunc="mean").round(4).to_string())


def _garde_interdite_hors_complements(sous_dossier):
    assert sous_dossier.startswith("complements" + os.sep) or sous_dossier.startswith("complements/"), sous_dossier


# ── garde-fou de reproductibilité (O-07) ──────────────────────────────────────────────────
def etape_garde():
    """GA-QL-T relancé sur 3 instances de E1 × 2 graines : valeurs identiques à runs.csv ?"""
    runs = pd.read_csv(os.path.join(RESULTS, CAMPAGNES["e1"], "runs.csv"))
    insts = instances_e1()
    choisies = [insts[0], insts[18], insts[36]]
    ok, lignes = True, []
    for inst in choisies:
        for seed in (0, 1):
            ctrl = make_controller("GA-QL-T", qtable=QT)
            r = GeneticAlgorithm(inst, GAConfig(**CFG), ctrl, seed=seed).run()
            att = runs[(runs.instance == inst.name) & (runs.method == "GA-QL-T") & (runs.seed == seed)]
            att = float(att.value.iloc[0])
            egal = abs(att - r.value) < 1e-9
            ok &= egal
            lignes.append(f"{inst.name} graine {seed} : obtenu {r.value:.0f}, attendu {att:.0f} → "
                          f"{'identique' if egal else 'DIFFÉRENT'}")
    for l in lignes:
        log("garde", l)
    log("garde", "RÉSULTAT :", "reproductible, appariement avec les anciens résultats possible" if ok
        else "NON reproductible : apparier contre une réexécution de GA-QL-T dans le même lot")
    return ok


# ── F-01 ──────────────────────────────────────────────────────────────────────────────────
def etape_f01(camps):
    for c in camps:
        sous = os.path.join("complements", "f01", CAMPAGNES[c])
        _garde_interdite_hors_complements(sous)
        t0 = time.time()
        df = run_campaign(sous, INSTANCES[c](), ["GA-QL-F", "GA-QL-F0"], SEEDS, CFG,
                          {k: {"qtable": QT} for k in ("GA-QL-F", "GA-QL-F0")}, log=log)
        finir(sous, c, df, methodes=["GA-QL-F", "GA-QL-F0"], duree_s=round(time.time() - t0, 1))


# ── F-02 : fréquences ─────────────────────────────────────────────────────────────────────
def _tache_freq(args):
    inst, seed = args
    ctrl = make_controller("GA-QL-T", qtable=QT)
    r = GeneticAlgorithm(inst, GAConfig(**CFG), ctrl, seed=seed).run()
    G = CFG["n_generations"]
    cnt = np.zeros((3, N_ACTIONS))
    for g, a in enumerate(r.actions):          # même phase que l'agent : progress = g / G
        cnt[_bin(g / G, PROG_THRESHOLDS), a] += 1
    return cnt


def etape_f02_freq():
    dossier = os.path.join(OUT, "f02")
    os.makedirs(dossier, exist_ok=True)
    t0 = time.time()
    # Source 1 : instances d'entraînement de Q_OOD, aucune instance de test (pas de fuite)
    insts = instances_entrainement()
    with ProcessPoolExecutor(N_WORKERS, mp_context=MP) as ex:
        cnts = list(ex.map(_tache_freq, [(i, s) for i in insts for s in SEEDS]))
    cnt = np.sum(cnts, axis=0)
    freq = cnt / cnt.sum(axis=1, keepdims=True)
    with open(os.path.join(dossier, "frequences_entrainement.json"), "w") as f:
        json.dump({"source": "GA-QL-T sur les 12 instances d'entraînement de Q_OOD, 10 graines",
                   "frequences_par_phase": freq.tolist(), "frequences_globales": (cnt.sum(axis=0) / cnt.sum()).tolist(),
                   "effectifs_par_phase": cnt.sum(axis=1).tolist(), "n_instances": len(insts),
                   "actions": list(range(N_ACTIONS))}, f, indent=2)
    log("f02-freq", "source 1 écrite ; effectifs par phase :", cnt.sum(axis=1).tolist())
    # Source 2 : E1 en laisser-une-instance-dehors, depuis phase_freq déjà enregistré
    z = np.load(os.path.join(RESULTS, CAMPAGNES["e1"], "curves.npz"))
    cles = [str(k) for k in z["keys"]]
    pf = {k.split("||")[0]: z["phase_freq"][i] for i, k in enumerate(cles) if k.endswith("||GA-QL-T")}
    noms = sorted(pf)
    loo = {n: np.mean([pf[m] for m in noms if m != n], axis=0).tolist() for n in noms}
    with open(os.path.join(dossier, "frequences_e1_loo.json"), "w") as f:
        json.dump({"source": "E1, GA-QL-T, moyenne des phase_freq des autres instances (tiers de générations G // 3)",
                   "par_instance": loo}, f, indent=2)
    log("f02-freq", f"source 2 écrite ({len(loo)} instances)")
    ecrire_manifeste(dossier, etape="f02-freq", duree_s=round(time.time() - t0, 1))


def _freqs():
    with open(os.path.join(OUT, "f02", "frequences_entrainement.json")) as f:
        return json.load(f)


def etape_f02(camps):
    d = _freqs()
    ph, gl = np.array(d["frequences_par_phase"]), np.array(d["frequences_globales"])
    with open(os.path.join(OUT, "f02", "frequences_e1_loo.json")) as f:
        loo = json.load(f)["par_instance"]
    for c in camps:
        sous = os.path.join("complements", "f02", CAMPAGNES[c])
        _garde_interdite_hors_complements(sous)
        t0 = time.time()
        df = run_campaign(sous, INSTANCES[c](), ["GA-FREQ-P", "GA-FREQ-G"], SEEDS, CFG,
                          {"GA-FREQ-P": {"freqs": ph}, "GA-FREQ-G": {"freqs": gl}}, log=log)
        finir(sous, c, df, methodes=["GA-FREQ-P", "GA-FREQ-G"], source_frequences="entrainement",
              duree_s=round(time.time() - t0, 1))
        if c == "e1":                        # sensibilité : laisser-une-instance-dehors
            sous2 = sous + "_loo"
            t0 = time.time()
            df2 = run_campaign(sous2, INSTANCES[c](), ["GA-FREQ-P"], SEEDS, CFG,
                               {"GA-FREQ-P": {"freq_by_instance": loo}}, log=log)
            finir(sous2, c, df2, methodes=["GA-FREQ-P"], source_frequences="E1 laisser-une-instance-dehors",
                  duree_s=round(time.time() - t0, 1))


if __name__ == "__main__":
    args = sys.argv[1:]
    execute = "--execute" in args
    args = [a for a in args if a != "--execute"]
    etape = args[0] if args else "garde"
    camps = [a for a in args[1:] if a in CAMPAGNES] or (["e1", "e2", "e3"] if etape == "f01" else ["e1", "e2"])
    if etape == "garde":
        sys.exit(0 if etape_garde() else 1)
    if not execute:
        sys.exit(f"Étape « {etape} » : calcul de campagne, refusé sans l'option --execute.")
    {"f01": lambda: etape_f01(camps), "f02-freq": etape_f02_freq, "f02": lambda: etape_f02(camps)}[etape]()
