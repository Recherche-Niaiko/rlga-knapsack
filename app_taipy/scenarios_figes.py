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
     "parametres": {"classe": "UC", "n": 100, "seed": 500, "episodes": 8, "generations": 200},
     "reference_texte": "Table du mémoire : 48 épisodes (12 instances faciles × 4), environ 36 s de calcul ; "
                        "15 états sur 27 visités ; l'agent préfère le croisement uniforme.",
     "attendu": "L'exploration ε décroît jusqu'à 0,05 et 6 états sur 27 sont visités. Huit épisodes ne suffisent pas "
                "à faire émerger une préférence pour UX + BF3 ; le mémoire utilise 48 épisodes."},
    {"id": "SF-2", "titre": "E1 : algorithme génétique piloté contre algorithme standard", "campagne": "E1",
     "question": "Sur une classe difficile (instances fortement corrélées), le pilotage par l'agent réduit-il l'écart ?",
     "protocole": "Une instance de classe SC (200 objets), trois graines ; mêmes budget et opérateurs candidats pour "
                  "toutes les variantes ; l'écart est mesuré à la meilleure valeur connue.",
     "parametres": {"source": "Pisinger (générée)", "classe": "SC", "n": 200, "seed": 9,
                    "methodes": ["GA", "GA-RAND", "GA-QL-T", "GA-FIX-UX+BF3"], "runs": 3, "generations": 200,
                    "milp_time": 10},
     "attendu": "Le QL pré-entraîné et l'oracle atteignent la meilleure valeur, devant les opérateurs aléatoires puis "
                "l'AG standard. Sur l'ensemble de la campagne, l'oracle reste devant le QL pré-entraîné."},
    {"id": "SF-3", "titre": "E2 : instance difficile de Jooken contre la PLNE", "campagne": "E2",
     "question": "Un algorithme génétique piloté peut-il rivaliser avec un solveur exact à temps limité ?",
     "protocole": "Une instance de Jooken et al. (2022) de 400 objets et de capacité 10⁸ ; trois graines pour les variantes d'AG, "
                  "la PLNE est limitée à 10 s (60 s dans la campagne).",
     "parametres": {"source": "Jooken et al. (2022)", "fichier": "n_400_c_100000000_g_10_f_0.3_eps_0.01_s_100",
                    "methodes": ["GA", "GA-QL-T", "MILP"], "runs": 3, "generations": 200, "milp_time": 10},
     "attendu": "Le QL pré-entraîné a le plus petit écart, devant l'AG standard et la PLNE limitée à 10 s. La valeur "
                "obtenue par la PLNE dépend de la machine. À cette capacité (10⁸), la programmation dynamique est "
                "infaisable."},
    {"id": "SF-4", "titre": "E3 : transfert vers le sac à dos multidimensionnel (résultat négatif)",
     "campagne": "E3",
     "question": "La table apprise sur le sac à dos 0/1 se transfère-t-elle au sac à dos multidimensionnel ?",
     "protocole": "Une instance OR5x100 de l'OR-Library (5 contraintes) ; la table Q apprise sur le sac à dos 0/1 "
                  "est appliquée sans modification.",
     "parametres": {"source": "PSDMd OR-Library", "fichier": "OR5x100-0.25_4.dat", "methodes": ["GA", "GA-RAND", "GA-QL-T",
                                                                                "GA-FIX-UX+BF3"],
                    "runs": 3, "generations": 200, "milp_time": 10},
     "attendu": "L'AG standard est nettement le moins bon, mais le QL pré-entraîné ne dépasse pas les opérateurs "
                "aléatoires : le transfert n'est pas établi."},
    {"id": "SF-5", "titre": "E5 : passage à l'échelle", "campagne": "E5",
     "question": "À grande taille et à budget fixe, que deviennent les méthodes ?",
     "protocole": "Une instance UC de 2 000 objets, une graine.",
     "parametres": {"source": "Pisinger (générée)", "classe": "UC", "n": 2000, "seed": 0,
                    "methodes": ["GREEDY", "GA", "GA-QL-T"], "runs": 1, "generations": 200, "milp_time": 10},
     "attendu": "À 2 000 objets, le QL pré-entraîné devance le glouton et l'AG standard, avec des écarts très "
                "faibles. Dans la campagne, à partir de 5 000 objets, le glouton reprend l'avantage."},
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
     "attendu": "Sur cette instance, les quatre variantes atteignent la même valeur : la reproduction ne les "
                "départage pas. En campagne, la table figée fait aussi bien que la table ajustée, et l'avantage du QL "
                "sur le témoin sans état dépend de la source des fréquences (voir les analyses complémentaires du "
                "mémoire)."},
]
MENTION = " Instance choisie à titre d'illustration ; les conclusions reposent sur les campagnes complètes."
for _s in SCENARIOS:
    _s.setdefault("type", "compare")
    _s["attendu"] += MENTION
PAR_ID = {s["id"]: s for s in SCENARIOS}
NOMS_PARAM = {"source": "Source des données", "classe": "Classe (Pisinger)", "n": "Nombre d'objets",
              "seed": "Graine d'instance", "fichier": "Fichier d'instance", "methodes": "Méthodes (codes)",
              "runs": "Exécutions par variante", "generations": "Générations", "milp_time": "Limite PLNE (s)",
              "episodes": "Épisodes d'entraînement"}


def etiquette(s: dict) -> str:
    return f"{s['id']} · {s['titre']}"


def parametres_effectifs(s: dict, fichiers_osr: list[str] | None = None) -> dict:
    """Paramètres du scénario ; à défaut de fichier, SF-4 prend la première instance OR5x100."""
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
