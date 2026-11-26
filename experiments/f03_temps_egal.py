# SPDX-License-Identifier: MIT
# Copyright (c) 2026 RALAIVAO Niaiko Michaël
"""Campagne F-03 : comparaison des méthodes à temps de calcul égal (version 1.0.4).

Critères de lecture : docs/PLAN_CAMPAGNES_FUTURES.md (pré-enregistrés, commit dc28357), jamais modifiés ici.
Budgets de temps processeur : E1 4 s, E2 5 s, E3 2 s (décision D-12). Même population, mêmes opérateurs, mêmes
graines que les campagnes à générations égales ; seul le critère d'arrêt change.

Précautions de mesure :
  * 4 processus, chacun fixé sur un cœur physique (os.sched_setaffinity ; CPU 0 à 3 de cette machine, sans les
    jumeaux logiques 4 à 7) ; un thread BLAS par processus ;
  * le budget est du temps processeur (time.process_time), insensible aux préemptions du système ;
  * étalonnage : nombre de générations de l'AG standard dans le budget (2 exécutions par instance, graines 900
    et 901 hors campagne), transmis aux contrôleurs pour la décroissance de ε ;
  * contrôle séquentiel : 5 % des exécutions sont refaites seules sur la machine (un processus) ; la différence
    relative moyenne du nombre de générations réalisées doit rester < 5 % (sinon les valeurs ne sont pas retenues).

Usage (depuis 03_REALISATION_RL_GA_KP) :
  python experiments/f03_temps_egal.py --essai          # essai de 1 minute, résultats jetables
  python experiments/f03_temps_egal.py e1 e2 e3 --execute   # campagne réelle (nuit, machine sans autre charge)
Refuse de lancer la campagne réelle sans --execute.
"""
import json
import multiprocessing as mp
import os
import queue as _queue
import shutil
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed

import numpy as np
import pandas as pd

from common import RESULTS
import complements as C
from rlga_kp.controllers import make_controller
from rlga_kp.ga import GAConfig, GeneticAlgorithm, time_grid_curve

BUDGETS = {"e1": 4.0, "e2": 5.0, "e3": 2.0}
CORES = (0, 1, 2, 3)                      # cœurs physiques (un CPU logique par cœur) ; voir lscpu -p
METHODES = ["GA", "GA-RAND", "GA-UCB", "GA-QL", "GA-QL-T", "GA-FIX-UX+BF3", "GA-QL-F", "GA-FREQ-P"]
POP = 100
POINTS = 50
SEEDS = C.SEEDS
CALIB_SEEDS = (900, 901)
SEUIL_CONTROLE = 0.05                     # différence relative moyenne de générations réalisées
PART_CONTROLE = 0.05
CTX = mp.get_context("spawn")
_COEUR = None


def _init(q):
    """Fixe le processus sur le cœur reçu et limite les bibliothèques numériques à un thread."""
    global _COEUR
    os.environ["OMP_NUM_THREADS"] = os.environ["OPENBLAS_NUM_THREADS"] = "1"
    _COEUR = q.get()
    if _COEUR is not None and hasattr(os, "sched_setaffinity"):
        os.sched_setaffinity(0, {_COEUR})


def _controleur_kw(key, qt, freqs):
    if key in ("GA-QL-T", "GA-QL-F"):
        return {"qtable": qt}
    if key == "GA-FREQ-P":
        return {"freqs": freqs}
    return {}


def _executer(tache):
    inst, key, seed, budget, est, kw = tache
    cfg = GAConfig(pop_size=POP, budget="temps", time_budget=budget, est_generations=est)
    ga = GeneticAlgorithm(inst, cfg, make_controller(key, **dict(kw)), seed=seed)
    r = ga.run()
    return ({"instance": inst.name, "class": inst.klass, "method": key, "seed": seed, "value": r.value,
             "generations": r.generations, "cpu_s": r.elapsed[-1], "evaluations": r.evaluations,
             "feasible": r.feasible, "est_generations": est, "coeur": _COEUR},
            time_grid_curve(r, budget, POINTS))


def _calibrer(tache):
    inst, seed, budget = tache
    cfg = GAConfig(pop_size=POP, budget="temps", time_budget=budget)
    r = GeneticAlgorithm(inst, cfg, make_controller("GA"), seed=seed).run()
    return inst.name, r.generations


def _pool(cores):
    q = CTX.Queue()
    for c in cores:
        q.put(c)
    return ProcessPoolExecutor(len(cores), mp_context=CTX, initializer=_init, initargs=(q,))


def etape_f03(camps, dossier_racine, instances_max=None, methodes=METHODES, seeds=SEEDS, budgets=BUDGETS):
    with open(os.path.join(C.OUT, "f02", "frequences_entrainement.json")) as f:
        freqs = np.array(json.load(f)["frequences_par_phase"])
    for c in camps:
        sous = os.path.join(dossier_racine, C.CAMPAGNES[c])
        os.makedirs(os.path.join(RESULTS, sous), exist_ok=True)
        insts = C.INSTANCES[c]()
        if instances_max:
            insts = insts[:instances_max]
        budget, t0 = budgets[c], time.time()
        C.log("f03", c, f"budget {budget} s, {len(insts)} instances, {len(methodes)} méthodes, {len(seeds)} graines")
        with _pool(CORES) as ex:                                        # 1. étalonnage
            cal = {}
            for nom, g in ex.map(_calibrer, [(i, s, budget) for i in insts for s in CALIB_SEEDS]):
                cal.setdefault(nom, []).append(g)
        est = {n: int(round(np.mean(v))) for n, v in cal.items()}
        pd.DataFrame({"instance": list(est), "generations_ag_standard": list(est.values())}).to_csv(
            os.path.join(RESULTS, sous, "calibration.csv"), index=False)
        taches = [(i, k, s, budget, est[i.name], tuple(_controleur_kw(k, C.QT, freqs).items()))
                  for i in insts for k in methodes for s in seeds]
        rows, courbes = [], {}
        with _pool(CORES) as ex:                                        # 2. campagne parallèle
            futs = [ex.submit(_executer, t) for t in taches]
            for n, f in enumerate(as_completed(futs), 1):
                row, cv = f.result()
                rows.append(row)
                courbes.setdefault((row["instance"], row["method"]), []).append(cv)
                if n % max(1, len(taches) // 40) == 0:
                    C.log(f"  [f03 {c}] {n}/{len(taches)} exécutions ({time.time() - t0:.0f} s)")
        df = pd.DataFrame(rows).sort_values(["instance", "method", "seed"])
        df.to_csv(os.path.join(RESULTS, sous, "runs.csv"), index=False)
        np.savez_compressed(os.path.join(RESULTS, sous, "curves_temps.npz"),
                            keys=np.array([f"{a}||{b}" for a, b in courbes]),
                            best_mean=np.array([np.mean(v, axis=0) for v in courbes.values()]),
                            grille_s=budget * np.arange(1, POINTS + 1) / POINTS)
        # 3. contrôle séquentiel (un seul processus, machine libre)
        rng = np.random.default_rng(12345)
        n_ctrl = max(1, int(round(PART_CONTROLE * len(taches))))
        choix = [taches[i] for i in rng.choice(len(taches), n_ctrl, replace=False)]
        ctrl_rows = []
        with _pool([CORES[0]]) as ex:
            for t, (row, _) in zip(choix, ex.map(_executer, choix)):
                avant = df[(df.instance == row["instance"]) & (df.method == row["method"]) & (df.seed == row["seed"])]
                g_par = int(avant.generations.iloc[0])
                ctrl_rows.append({"instance": row["instance"], "method": row["method"], "seed": row["seed"],
                                  "generations_parallele": g_par, "generations_sequentiel": row["generations"],
                                  "difference_relative": abs(g_par - row["generations"]) / max(1, row["generations"])})
        dc = pd.DataFrame(ctrl_rows)
        dc.to_csv(os.path.join(RESULTS, sous, "controle_sequentiel.csv"), index=False)
        ecart = float(dc.difference_relative.mean())
        verdict = "VALIDE" if ecart < SEUIL_CONTROLE else "NON VALIDE (valeurs à ne pas retenir)"
        C.log("f03", c, f"contrôle séquentiel : différence relative moyenne {100 * ecart:.2f} % sur {len(dc)} "
              f"exécutions (seuil {100 * SEUIL_CONTROLE:.0f} %) → {verdict}")
        if dossier_racine == os.path.join("complements", "f03"):
            C.finir(sous, c, df.rename(columns={"generations": "generations_realisees"}).drop(columns=["class"]), budget_s=budget,
                    methodes=methodes, controle_sequentiel={"difference_relative_moyenne": ecart,
                                                            "verdict": verdict, "n": len(dc)},
                    coeurs=list(CORES), duree_s=round(time.time() - t0, 1))
        C.log("f03", c, f"terminé en {time.time() - t0:.0f} s")


CPU_SEQ = 2                               # cœur physique du mode séquentiel


def etape_f03_seq(camps, dossier_racine, instances_max=None, methodes=METHODES, seeds=SEEDS, budgets=BUDGETS):
    """Mode séquentiel (option (a) du plan) : un seul processus calcule, fixé sur un cœur ; les autres cœurs restent
    libres. Raison : le contrôle de cohérence de l'exécution parallèle a échoué (24 % > 5 %), la contention
    (cache partagé, fréquence turbo, thermique) n'étant pas corrigée par le temps processeur.
    Précautions : ordre instance → graine → méthode (les méthodes sont entrelacées dans le temps, une dérive éventuelle
    de la machine touche donc toutes les méthodes de la même façon) ; reprise possible après interruption
    (fichier runs_partiel.jsonl) ; contrôle de dérive : 5 % des exécutions refaites à la fin, même condition,
    différence relative moyenne du nombre de générations < 5 % exigée."""
    with open(os.path.join(C.OUT, "f02", "frequences_entrainement.json")) as f:
        freqs = np.array(json.load(f)["frequences_par_phase"])
    for c in camps:
        sous = os.path.join(dossier_racine, C.CAMPAGNES[c])
        rep = os.path.join(RESULTS, sous)
        os.makedirs(rep, exist_ok=True)
        insts = C.INSTANCES[c]()
        if instances_max:
            insts = insts[:instances_max]
        budget, t0 = budgets[c], time.time()
        C.log("f03-seq", c, f"budget {budget} s, {len(insts)} instances, {len(methodes)} méthodes, {len(seeds)} graines")
        chemin_cal = os.path.join(rep, "calibration.csv")
        if os.path.exists(chemin_cal):
            cal = pd.read_csv(chemin_cal)
            est = dict(zip(cal.instance, cal.generations_ag_standard))
        else:
            with _pool([CPU_SEQ]) as ex:
                cal = {}
                for nom, g in ex.map(_calibrer, [(i, s_, budget) for i in insts for s_ in CALIB_SEEDS]):
                    cal.setdefault(nom, []).append(g)
            est = {n: int(round(np.mean(v))) for n, v in cal.items()}
            pd.DataFrame({"instance": list(est), "generations_ag_standard": list(est.values())}).to_csv(chemin_cal, index=False)
        taches = [(i, k, s_, budget, est[i.name], tuple(_controleur_kw(k, C.QT, freqs).items()))
                  for i in insts for s_ in seeds for k in methodes]
        partiel = os.path.join(rep, "runs_partiel.jsonl")
        faits = {}
        if os.path.exists(partiel):
            for ligne in open(partiel, encoding="utf-8"):
                d = json.loads(ligne)
                faits[(d["row"]["instance"], d["row"]["method"], d["row"]["seed"])] = d
        reste = [t for t in taches if (t[0].name, t[1], t[2]) not in faits]
        C.log("f03-seq", c, f"{len(faits)} exécutions déjà faites, {len(reste)} à faire")
        with _pool([CPU_SEQ]) as ex, open(partiel, "a", encoding="utf-8") as fp:
            for n, (row, cv) in enumerate(ex.map(_executer, reste), 1):
                d = {"row": row, "curve": [float(x) for x in cv]}
                fp.write(json.dumps(d) + "\n"); fp.flush()
                faits[(row["instance"], row["method"], row["seed"])] = d
                if n % max(1, len(reste) // 100) == 0:
                    C.log(f"  [f03-seq {c}] {n}/{len(reste)} exécutions ({time.time() - t0:.0f} s)")
        df = pd.DataFrame([d["row"] for d in faits.values()]).sort_values(["instance", "method", "seed"])
        df.to_csv(os.path.join(rep, "runs.csv"), index=False)
        courbes = {}
        for d in faits.values():
            courbes.setdefault((d["row"]["instance"], d["row"]["method"]), []).append(np.array(d["curve"]))
        np.savez_compressed(os.path.join(rep, "curves_temps.npz"), keys=np.array([f"{a}||{b}" for a, b in courbes]),
                            best_mean=np.array([np.mean(v, axis=0) for v in courbes.values()]),
                            grille_s=budget * np.arange(1, POINTS + 1) / POINTS)
        rng = np.random.default_rng(12345)                                # contrôle de dérive
        n_ctrl = max(1, int(round(PART_CONTROLE * len(taches))))
        choix = [taches[i] for i in rng.choice(len(taches), n_ctrl, replace=False)]
        lignes = []
        with _pool([CPU_SEQ]) as ex:
            for t, (row, _) in zip(choix, ex.map(_executer, choix)):
                g1 = faits[(t[0].name, t[1], t[2])]["row"]["generations"]
                lignes.append({"instance": row["instance"], "method": row["method"], "seed": row["seed"],
                               "generations_premiere": g1, "generations_repetition": row["generations"],
                               "difference_relative": abs(g1 - row["generations"]) / max(1, row["generations"])})
        dc = pd.DataFrame(lignes)
        dc.to_csv(os.path.join(rep, "controle_derive.csv"), index=False)
        ecart = float(dc.difference_relative.mean())
        verdict = "VALIDE" if ecart < SEUIL_CONTROLE else "NON VALIDE (valeurs à ne pas retenir)"
        C.log("f03-seq", c, f"contrôle de dérive : différence relative moyenne {100 * ecart:.2f} % sur {len(dc)} "
              f"exécutions (seuil {100 * SEUIL_CONTROLE:.0f} %) → {verdict}")
        if dossier_racine == os.path.join("complements", "f03"):
            C.finir(sous, c, df.rename(columns={"generations": "generations_realisees"}).drop(columns=["class"]),
                    budget_s=budget, methodes=methodes, mode="séquentiel, un processus, cœur %d" % CPU_SEQ,
                    controle_derive={"difference_relative_moyenne": ecart, "verdict": verdict, "n": len(dc)},
                    duree_s=round(time.time() - t0, 1))
        C.log("f03-seq", c, f"terminé en {time.time() - t0:.0f} s")


if __name__ == "__main__":
    args = sys.argv[1:]
    if "--essai-seq" in args:                # essai séquentiel jetable : 2 instances, 2 graines, budget 0,4 s
        racine = os.path.join("complements", "f03_essai")
        etape_f03_seq(["e1"], racine, instances_max=2, seeds=range(2), budgets={"e1": 0.4},
                      methodes=["GA", "GA-QL-T", "GA-FREQ-P"])
        d = pd.read_csv(os.path.join(RESULTS, racine, C.CAMPAGNES["e1"], "runs.csv"))
        print(d.groupby("method")[["value", "generations"]].mean().round(1))
        shutil.rmtree(os.path.join(RESULTS, racine))
        sys.exit(0)
    if "--essai" in args:                    # essai jetable : 3 instances, 2 graines, budget 0,5 s
        racine = os.path.join("complements", "f03_essai")
        etape_f03(["e1"], racine, instances_max=3, seeds=range(2), budgets={"e1": 0.5},
                  methodes=["GA", "GA-QL-T", "GA-FREQ-P"])
        d = pd.read_csv(os.path.join(RESULTS, racine, C.CAMPAGNES["e1"], "runs.csv"))
        print(d.groupby("method")[["value", "generations"]].mean().round(1))
        shutil.rmtree(os.path.join(RESULTS, racine))
        sys.exit(0)
    if "--execute" not in args:
        sys.exit("Campagne F-03 : calcul long, refusé sans --execute (lancer de nuit, machine sans autre charge, "
                 "hors tests de l'application).")
    camps = [a for a in args if a in BUDGETS] or list(BUDGETS)
    (etape_f03_seq if "--sequentiel" in args else etape_f03)(camps, os.path.join("complements", "f03"))
