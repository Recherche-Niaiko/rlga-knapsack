# SPDX-License-Identifier: MIT
# Copyright (c) 2026 RALAIVAO Niaiko Michaël
"""Catalogue des expériences reproductibles (scénarios figés).

Chaque scénario est une étape clé d'une expérience du mémoire, décrite et paramétrée par l'auteur.
Ce fichier est la source unique : l'interface ne le modifie jamais, et le visiteur ne peut ni créer, ni modifier,
ni supprimer de scénario. La reproduction (version réduite) s'exécute dans la session du visiteur : elle
n'écrit rien dans les scénarios partagés. Les résultats de référence viennent de assets/references/
(script preparer_references.py), jamais d'un calcul au démarrage.
"""
from __future__ import annotations

import os

import pandas as pd

APP = os.path.dirname(os.path.abspath(__file__))
REFERENCES = os.path.join(APP, "assets", "references", "references_figees.csv")

PIPELINE = ["Paramètres", "Construire l'instance", "Instance", "Résoudre", "Résultats + convergence"]
PIPELINE_SF1 = ["Paramètres", "Choisir l'instance d'entraînement", "Entraîner l'agent (épisodes)",
                "Table Q apprise"]

SCENARIOS = [
    {"id": "SF-1", "titre": "Pré-entraînement de la table Q", "campagne": "Apprentissage hors ligne", "type": "pretrain",
     "question": "Comment la table Q se remplit-elle pendant l'apprentissage hors ligne ?",
     "protocole": "Un seul agent de Q-learning pilote successivement l'algorithme génétique sur une instance "
                  "d'entraînement facile ; l'exploration ε décroît d'un épisode à l'autre et la table Q est conservée.",
     "parametres": {"classe": "UC", "n": 100, "seed": 500, "episodes": 4, "generations": 200},
     "reference_texte": "Table du mémoire : 48 épisodes (12 instances faciles × 4), environ 36 s de calcul ; "
                        "15 états sur 27 visités ; l'agent préfère le croisement uniforme.",
     "attendu": "L'exploration ε diminue de 1 à 0,05 ; la part de UX + BF3 augmente avec les épisodes ; seuls "
                "quelques états sont visités avec 4 épisodes (le mémoire en utilise 48)."},
    {"id": "SF-2", "titre": "E1 : algorithme génétique piloté contre algorithme standard", "campagne": "E1",
     "question": "Sur une classe difficile (instances fortement corrélées), le pilotage par l'agent réduit-il l'écart ?",
     "protocole": "Une instance de classe SC (200 objets), trois graines ; mêmes budget et opérateurs candidats pour "
                  "toutes les variantes ; l'écart est mesuré à la meilleure valeur connue.",
     "parametres": {"source": "Pisinger (générée)", "classe": "SC", "n": 200, "seed": 0,
                    "methodes": ["GA", "GA-RAND", "GA-QL-T", "GA-FIX-UX+BF3"], "runs": 3, "generations": 200,
                    "milp_time": 10},
     "attendu": "Le classement, pas les décimales : l'AG standard reste le plus éloigné ; les variantes adaptatives "
                "se regroupent ; la meilleure configuration fixe (oracle) reste devant."},
    {"id": "SF-3", "titre": "E2 : instance difficile de Jooken contre la PLNE", "campagne": "E2",
     "question": "Un algorithme génétique piloté peut-il rivaliser avec un solveur exact à temps limité ?",
     "protocole": "Une instance de Jooken et al. (2022) de 400 objets ; trois graines pour les variantes d'AG, "
                  "la PLNE est limitée à 10 s (60 s dans la campagne).",
     "parametres": {"source": "Jooken et al. (2022)", "fichier": "n_400_c_1000000_g_2_f_0.3_eps_0.01_s_100",
                    "methodes": ["GA", "GA-QL-T", "MILP"], "runs": 3, "generations": 200, "milp_time": 10},
     "attendu": "Tous les écarts sont très faibles (moins de 0,01 %) ; sur les instances de capacité 10⁸ de la "
                "campagne, la programmation dynamique est infaisable et la PLNE à 60 s est dépassée par les AG."},
    {"id": "SF-4", "titre": "E3 : transfert vers le sac à dos multidimensionnel (résultat négatif)",
     "campagne": "E3",
     "question": "La table apprise sur le sac à dos 0/1 se transfère-t-elle au sac à dos multidimensionnel ?",
     "protocole": "Une instance OR5x100 de l'OR-Library (5 contraintes) ; la table Q apprise sur le sac à dos 0/1 "
                  "est appliquée sans modification.",
     "parametres": {"source": "PSDMd OR-Library", "fichier": "", "methodes": ["GA", "GA-RAND", "GA-QL-T",
                                                                                "GA-FIX-UX+BF3"],
                    "runs": 3, "generations": 200, "milp_time": 10},
     "attendu": "Les variantes adaptatives battent l'AG standard, mais le QL pré-entraîné n'est pas meilleur que "
                "l'aléatoire : le transfert n'est pas établi."},
    {"id": "SF-5", "titre": "E5 : passage à l'échelle", "campagne": "E5",
     "question": "À grande taille et à budget fixe, que deviennent les méthodes ?",
     "protocole": "Une instance UC de 1 000 objets (2 000 dans la campagne), une graine.",
     "parametres": {"source": "Pisinger (générée)", "classe": "UC", "n": 1000, "seed": 0,
                    "methodes": ["GREEDY", "GA", "GA-QL-T"], "runs": 1, "generations": 200, "milp_time": 10},
     "attendu": "Le glouton est instantané et très proche de l'optimum ; l'AG standard est le moins bon ; le QL "
                "pré-entraîné réduit l'écart de l'AG sans rattraper le glouton à très grande taille."},
    {"id": "SF-6", "titre": "Cas d'usage : admission de machines virtuelles (résultat défavorable conservé)",
     "campagne": "Cas d'usage",
     "question": "Sur un cas réel multidimensionnel, que valent les méthodes face à la PLNE ?",
     "protocole": "L'instance de 300 demandes de machines virtuelles (3 contraintes), une graine par variante.",
     "parametres": {"source": "Cas d'usage réel", "fichier": "placement_vm_cloud",
                    "methodes": ["GREEDY", "MILP", "GA", "GA-QL-T"], "runs": 1, "generations": 200, "milp_time": 10},
     "attendu": "La PLNE atteint l'optimum ; aucun algorithme génétique ne la rattrape : le cas est défavorable "
                "à l'approche, et reste présenté comme tel."},
    {"id": "SF-7", "titre": "Origine du gain : table figée et témoin des fréquences", "campagne": "Analyses complémentaires",
     "question": "Le gain vient-il de la politique apprise hors ligne, de son ajustement, ou d'une simple préférence "
                 "globale pour certains opérateurs ?",
     "protocole": "Une instance SC (200 objets), trois graines : aléatoire, témoin sans état reproduisant les "
                  "fréquences de la politique, table figée pendant le test, QL pré-entraîné ajusté en cours d'exécution.",
     "parametres": {"source": "Pisinger (générée)", "classe": "SC", "n": 200, "seed": 0,
                    "methodes": ["GA-RAND", "GA-FREQ-P", "GA-QL-F", "GA-QL-T"], "runs": 3, "generations": 200,
                    "milp_time": 10},
     "attendu": "La table figée fait aussi bien que la table ajustée ; l'avantage du QL sur le témoin sans état dépend "
                "de la source des fréquences (voir le chapitre des analyses complémentaires du mémoire)."},
]
for _s in SCENARIOS:
    _s.setdefault("type", "compare")
PAR_ID = {s["id"]: s for s in SCENARIOS}
NOMS_PARAM = {"source": "Source des données", "classe": "Classe (Pisinger)", "n": "Nombre d'objets",
              "seed": "Graine d'instance", "fichier": "Fichier d'instance", "methodes": "Méthodes (codes)",
              "runs": "Exécutions par variante", "generations": "Générations", "milp_time": "Limite PLNE (s)",
              "episodes": "Épisodes d'entraînement"}


def etiquette(s: dict) -> str:
    return f"{s['id']} · {s['titre']}"


def parametres_effectifs(s: dict, fichiers_osr: list[str] | None = None) -> dict:
    """Paramètres du scénario ; pour SF-4 le fichier est la première instance OR5x100 (choisie à l'exécution)."""
    p = dict(s["parametres"])
    if s["id"] == "SF-4" and not p.get("fichier"):
        p["fichier"] = (fichiers_osr or [""])[0]
    return p


def table_parametres(p: dict) -> pd.DataFrame:
    lignes = []
    for k, lab in NOMS_PARAM.items():
        if k in p and not (k == "fichier" and p.get("source") == "Pisinger (générée)"):
            if k in ("classe", "n", "seed") and p.get("source", "Pisinger (générée)") != "Pisinger (générée)" \
                    and "episodes" not in p:
                continue
            v = p[k]
            lignes.append((lab, ", ".join(v) if isinstance(v, list) else str(v)))
    return pd.DataFrame(lignes, columns=["paramètre", "valeur"])


def references() -> pd.DataFrame:
    try:
        return pd.read_csv(REFERENCES)
    except OSError:
        return pd.DataFrame(columns=["id", "code", "méthode", "écart moyen (%)", "instances", "périmètre"])


def reference_de(sid: str) -> pd.DataFrame:
    r = references()
    return r[r["id"] == sid].reset_index(drop=True)
