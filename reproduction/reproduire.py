# SPDX-License-Identifier: MIT
# Copyright (c) 2026 RALAIVAO Niaiko Michaël
"""Reproduction des résultats, tableaux et figures du mémoire.

Source unique : etapes.csv (une ligne par étape : script, version, commande) et manifeste_resultats.csv
(quel tableau ou quelle figure du mémoire provient de quelle étape). Chaque exécution est consignée dans
results/PROVENANCE.csv (date, étape, script@version, version du dépôt, commit, durée, code de retour).

    python reproduction/reproduire.py liste                 # étapes et éléments du mémoire correspondants
    python reproduction/reproduire.py origine fig:e3-ecart  # quelle étape produit cet élément ?
    python reproduction/reproduire.py lancer e1 e2 --simulation   # affiche les commandes sans les exécuter
    python reproduction/reproduire.py lancer e3bis_budget e3_certifier --confirmer   # écrase results/ : confirmation exigée
    python reproduction/reproduire.py tout --simulation     # toutes les étapes, dans l'ordre des dépendances
"""
from __future__ import annotations

import csv
import os
import subprocess
import sys
import time

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ICI = os.path.dirname(os.path.abspath(__file__))
PROVENANCE = os.path.join(RACINE, "results", "PROVENANCE.csv")
# étapes qui exigent un contexte particulier et ne sont pas lancées par « tout »
HORS_TOUT = {"captures", "e3bis_longue"}


def lire(nom):
    with open(os.path.join(ICI, nom), encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def version_depot():
    with open(os.path.join(RACINE, "VERSION"), encoding="utf-8") as f:
        return f.read().strip()


def commit():
    try:
        h = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=RACINE, capture_output=True, text=True).stdout.strip()
        sale = subprocess.run(["git", "status", "--porcelain"], cwd=RACINE, capture_output=True, text=True).stdout.strip()
        return h + (" (modifications non commitées)" if sale else "")
    except OSError:
        return "inconnu"


def ordre(etapes, choisies):
    """Ajoute les dépendances de calcul (colonne depend_de) devant les étapes choisies, sans doublon."""
    par_nom = {e["etape"]: e for e in etapes}
    res = []

    def visiter(nom):
        if nom in res:
            return
        for d in par_nom[nom]["depend_de"].replace(",", " ").split():
            if d in par_nom and d not in HORS_TOUT:
                visiter(d)
        res.append(nom)
    for n in choisies:
        visiter(n)
    return res


def lancer(noms, simulation, avec_dependances):
    etapes = lire("etapes.csv")
    par_nom = {e["etape"]: e for e in etapes}
    inconnues = [n for n in noms if n not in par_nom]
    if inconnues:
        sys.exit(f"étape inconnue : {inconnues} ; étapes disponibles : {', '.join(par_nom)}")
    suite = ordre(etapes, noms) if avec_dependances else noms
    if not simulation and "--confirmer" not in sys.argv:
        sys.exit("Ces étapes réécrivent les résultats du dossier results/ : relancer avec --confirmer (ou --simulation pour voir les commandes).")
    env = dict(os.environ, TZ="Indian/Antananarivo", OPENBLAS_NUM_THREADS="1")
    for n in suite:
        e = par_nom[n]
        print(f"\n== {n} : {e['script']} @ {e['version_script']}\n   {e['commande']}\n   sorties : {e['sorties']}")
        if simulation:
            continue
        t0 = time.time()
        # « python » désigne l'interpréteur qui lance ce script (le venv du projet), même s'il n'est pas dans le PATH
        cmd = e["commande"].replace("python ", f'"{sys.executable}" ')
        code = subprocess.run(cmd, shell=True, cwd=RACINE, env=env).returncode
        os.makedirs(os.path.dirname(PROVENANCE), exist_ok=True)
        nouveau = not os.path.exists(PROVENANCE)
        with open(PROVENANCE, "a", encoding="utf-8", newline="") as f:
            w = csv.writer(f)
            if nouveau:
                w.writerow(["date", "etape", "script", "version_script", "version_depot", "commit", "duree_s", "code"])
            w.writerow([time.strftime("%Y-%m-%d %H:%M:%S"), n, e["script"], e["version_script"], version_depot(),
                        commit(), round(time.time() - t0), code])
        if code != 0:
            sys.exit(f"échec de l'étape {n} (code {code})")


def main():
    a = sys.argv[1:]
    if not a or a[0] in ("-h", "--help"):
        print(__doc__)
        return
    cmd, reste = a[0], a[1:]
    simulation = "--simulation" in reste
    reste = [x for x in reste if not x.startswith("--")]
    if cmd == "liste":
        print("Étapes (script@version) :")
        for e in lire("etapes.csv"):
            print(f"  {e['etape']:<16} {e['script']} @ {e['version_script']}  — {e['duree_estimee']}")
        print("\nÉléments du mémoire :")
        for m in lire("manifeste_resultats.csv"):
            print(f"  {m['element']:<8} {m['identifiant_manuscrit']}  ←  {m['etape']}")
    elif cmd == "origine":
        cle = reste[0] if reste else sys.exit("indiquer un identifiant, par exemple fig:e3-ecart")
        trouve = [m for m in lire("manifeste_resultats.csv") if cle in m["identifiant_manuscrit"]]
        etapes = {e["etape"]: e for e in lire("etapes.csv")}
        for m in trouve:
            e = etapes.get(m["etape"])
            print(f"{m['identifiant_manuscrit']} (chapitre {m['chapitre']}) ← étape « {m['etape']} »"
                  + (f", script {e['script']} @ {e['version_script']}\n   {e['commande']}" if e else ""))
        if not trouve:
            sys.exit("aucun élément correspondant")
    elif cmd == "lancer":
        lancer(reste, simulation, avec_dependances=False)
    elif cmd == "tout":
        noms = [e["etape"] for e in lire("etapes.csv") if e["etape"] not in HORS_TOUT]
        lancer(noms, simulation, avec_dependances=True)
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
