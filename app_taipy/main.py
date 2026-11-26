# SPDX-License-Identifier: MIT
# Copyright (c) 2026 RALAIVAO Niaiko Michaël
"""
Application web « RL-in-GA : apprentissage par renforcement dans l'algorithme génétique
pour le problème du sac à dos » (bibliothèque Taipy, non mentionnée dans l'interface).

Lancement local :   ./app_taipy/run_app.sh          (http://127.0.0.1:5000)
Déploiement     :   voir DEPLOIEMENT.md (image Docker sur Render ; page vitrine statique sur Hugging Face)

Pages (version 1.1.0) : Présentation · Essai libre · Expériences reproductibles ; À propos (lien du pied de page).
Les scénarios des expériences sont préparés par l'auteur (scenarios_figes.py) : le visiteur peut les lire et les
reproduire en version réduite dans sa session, jamais en créer, modifier ou supprimer.
"""
from __future__ import annotations

import os
import sys

APP = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, APP)
os.environ.setdefault("TZ", "Indian/Antananarivo")

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import plotly.graph_objects as go  # noqa: E402
import taipy as tp  # noqa: E402
from taipy import Config  # noqa: E402
from taipy.gui import Gui, Html, Markdown, download, get_state_id, invoke_long_callback, notify  # noqa: E402

import backend as B  # noqa: E402
import ressources as RS  # noqa: E402
from contenus import CLASSES_TXT  # noqa: E402
import presentation as PRES  # noqa: E402
import scenarios_figes as SF  # noqa: E402

Config.load(os.path.join(APP, "config", "config.toml"))
SCENARIO_CFG = Config.scenarios["comparaison_rlga"]

ROOT = os.path.dirname(APP)
FIG_DIR = os.path.join(B.RESULTS, "figures")
DOCS = os.path.join(ROOT, "docs")
GITHUB_URL = os.environ.get("RLGA_GITHUB_URL", "https://github.com/Recherche-Niaiko/rlga-knapsack")
_vf = os.path.join(ROOT, "VERSION")
VERSION = "dev"
if os.path.exists(_vf):
    with open(_vf) as _f:
        VERSION = _f.read().strip()
# Lignes contenant le lien cliquable vers le code (texte en mode Markdown, en un seul paragraphe)
PIED_TXT = (f"RALAIVAO Niaiko Michaël · École Nationale d'Informatique · Université de Fianarantsoa · Laboratoire LIMAD, "
            f"équipe GLoRIA · version {VERSION} · code source : [{GITHUB_URL}]({GITHUB_URL})")
CODE_TXT = f"Code, données et résultats : [{GITHUB_URL}]({GITHUB_URL}) · version déployée : {VERSION}."

COLORS = {"GA-QL-T": "#2a78d6", "GA-RAND": "#eb6834", "GA-QL": "#1baf7a", "GA-UCB": "#eda100",
          "GA": "#e34948", "GREEDY": "#008300", "DP": "#6b6a66", "MILP": "#8a8984"}
LABEL2KEY = {v: k for k, v in B.METHODS.items()}
GRID = "rgba(128,128,128,0.22)"
FONT = "Montserrat, sans-serif"


def fr(x: float, nd: int = 4) -> str:
    """Nombre au format français (virgule décimale, espace des milliers)."""
    if x is None or pd.isna(x):
        return "n.d."
    return f"{x:,.{nd}f}".replace(",", " ").replace(".", ",")


def neutral_layout(fig: go.Figure, height: int = 420, **kw) -> go.Figure:
    """Mise en forme lisible en thème clair comme en thème sombre (fonds transparents, gris neutres)."""
    base = dict(height=height, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                font=dict(color="#8c8b87", size=14, family=FONT), margin=dict(l=60, r=20, t=30, b=50),
                separators=", ")
    base.update(kw)
    fig.update_layout(**base)
    fig.update_xaxes(gridcolor=GRID, zerolinecolor=GRID)
    fig.update_yaxes(gridcolor=GRID, zerolinecolor=GRID)
    return fig


# ════════════════════════════════════════════════════════════════════════════
#  Navigation (barre horizontale ; tiroir sur mobile)
# ════════════════════════════════════════════════════════════════════════════
# ════════════════════════════════════════════════════════════════════════════
#  Navigation (trois onglets ; la page « À propos » est un lien du pied de page)
# ════════════════════════════════════════════════════════════════════════════
PAGES = [("presentation", "Présentation"), ("essai", "Essai libre"), ("experiences", "Expériences reproductibles")]
nav_lov = [(f"/{pid}", label) for pid, label in PAGES]


# ════════════════════════════════════════════════════════════════════════════
#  Surlignage de la meilleure valeur (tableaux)
# ════════════════════════════════════════════════════════════════════════════
# Colonnes numériques : sens de l'optimisation (« max » : plus grand = meilleur) et nombre de décimales.
# Les tableaux sont affichés au format français (chaînes) ; la meilleure valeur est comparée après arrondi,
# si bien que les ex æquo sont tous surlignés.
BEST_SENSE = {"valeur moyenne": ("max", 2), "meilleure valeur": ("max", 2), "écart moyen (%)": ("min", 4),
              "temps moyen (s)": ("min", 3), "écart (%)": ("min", 4), "meilleur écart (%)": ("min", 4)}
EXTRA_NUM = {"écart-type (%)": 4, "écart cible (%)": 4, "écart autre (%)": 4, "p (Wilcoxon, unilatéral)": 4,
             "temps PLNE (s)": 3, "temps AG (s)": 3}


def format_table(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Formate les colonnes numériques en français et renvoie la meilleure valeur (formatée) par colonne."""
    out, best = df.copy(), {}
    for col, (sense, nd) in BEST_SENSE.items():
        if col not in out.columns:
            continue
        s = pd.to_numeric(out[col], errors="coerce")
        if s.notna().any():
            best[col] = fr(float(s.max() if sense == "max" else s.min()), nd)
        out[col] = s.map(lambda v, nd=nd: fr(v, nd))
    for col, nd in EXTRA_NUM.items():
        if col in out.columns:
            out[col] = pd.to_numeric(out[col], errors="coerce").map(lambda v, nd=nd: fr(v, nd))
    if "exécutions" in out.columns:
        out["exécutions"] = out["exécutions"].astype(str)
    return out, best


def _to_float(v):
    try:
        return float(str(v).replace("\u202f", "").replace(" ", "").replace(",", "."))
    except ValueError:
        return None


def _is_best(value, ref) -> bool:
    return ref is not None and value == ref


def cell_best_res(state, value, index, row, column_name):
    return "cell-best" if _is_best(value, state.res_best.get(column_name)) else ""


def _props(fn, cols) -> dict:
    return {f"cell_class_name[{c}]": fn for c in cols}


RES_NUM = ["valeur moyenne", "meilleure valeur", "écart moyen (%)", "temps moyen (s)"]
res_props = _props(cell_best_res, RES_NUM)


# ════════════════════════════════════════════════════════════════════════════
#  État initial
# ════════════════════════════════════════════════════════════════════════════
source = B.SOURCES[0]
sources = B.SOURCES
classe = "SC"
classes = B.CLASSES
classe_txt = CLASSES_TXT[classe]
n_items = int(os.environ.get("RLGA_N_DEFAUT", 500))      # réglages initiaux (plus légers sur un petit hébergeur)
seed = 0
fichiers = B.list_files("Benchmark instances_01_KP")
fichier = fichiers[0] if fichiers else ""

inst = B.build_instance({"source": source, "classe": classe, "n": n_items, "seed": seed})
inst_desc = B.describe(inst)
inst_items = B.items_frame(inst)
inst_n, inst_m = inst.n, inst.m
inst_corr = float(np.corrcoef(inst.values, inst.weights.sum(axis=0))[0, 1])
inst_corr_txt = fr(inst_corr, 3)
inst_title = inst.name
scatter_marker = {"size": 7, "opacity": 0.6, "color": "#2a78d6"}
scatter_layout = {"xaxis": {"title": "poids"}, "yaxis": {"title": "profit"}, "margin": {"t": 20},
                  "font": {"family": FONT}}

method_lov = [v for k, v in B.METHODS.items() if k not in B.METHODES_COMPLEMENTS]
methods_sel = [B.METHODS[k] for k in ["GREEDY", "DP", "GA", "GA-RAND", "GA-QL", "GA-QL-T"]]
runs = int(os.environ.get("RLGA_EXECUTIONS_DEFAUT", 3))
generations = int(os.environ.get("RLGA_GENERATIONS_DEFAUT", 200))
milp_time = 30
busy = False
estim = 0.0
n_max_ui, runs_max_ui, gens_max_ui = RS.LIMITES.n_max, RS.LIMITES.executions_max, RS.LIMITES.generations_max
status_msg = "Choisissez les méthodes puis cliquez sur « Lancer la comparaison »."
RES_COLS = ["code", "méthode", "valeur moyenne", "meilleure valeur", "écart moyen (%)", "temps moyen (s)",
            "exécutions", "statut"]
res_table = pd.DataFrame(columns=RES_COLS)
res_best = {}
has_results = False
# Solution retenue (source « Cas d'usage réel » uniquement)
CASE_ITEM_COLS = ["id", "libellé", "valeur", "consommation"]
case_done = False
case_n_sel = 0
case_value_txt = ""
case_summary = ""
case_selection = pd.DataFrame(columns=CASE_ITEM_COLS)
best_method = "n.d."
best_gap_txt = "n.d."
ref_value_txt = "n.d."
vue = "Convergence"
vues = ["Convergence", "Opérateurs choisis", "Tableau détaillé"]
conv_fig = neutral_layout(go.Figure())
action_fig = neutral_layout(go.Figure())
action_method = "GA-QL-T"
_last_actions = {}
_last_res = pd.DataFrame()

doc_resultats = os.path.join(DOCS, "analyse_resultats.pdf")
doc_discussion = os.path.join(DOCS, "discussion.pdf")
logo_eni = os.path.join(APP, "assets", "logos", "logo_eni.png")
logo_limad = os.path.join(APP, "assets", "logos", "logo_limad.png")
logo_gloria = os.path.join(APP, "assets", "logos", "logo_gloria.jpeg")
logo_univ = os.path.join(APP, "assets", "logos", "logo_univ.png")


# ════════════════════════════════════════════════════════════════════════════
#  Figures Plotly (thème neutre, sans WebGL)
# ════════════════════════════════════════════════════════════════════════════

def convergence_fig(conv: pd.DataFrame) -> go.Figure:
    fig = go.Figure()
    for col in conv.columns[1:]:
        k = LABEL2KEY.get(col, "")
        fig.add_trace(go.Scatter(x=conv["génération"], y=conv[col].clip(lower=1e-5), mode="lines", name=col,
                                 line=dict(width=3, color=COLORS.get(k))))
    return neutral_layout(fig, 460, xaxis_title="génération", yaxis_title="écart du meilleur individu (%)",
                          yaxis=dict(type="log", dtick=1, exponentformat="power"), hovermode="x unified",
                          legend=dict(orientation="h", y=-0.25))


def actions_fig(actions) -> go.Figure:
    tl = B.action_timeline(actions)
    fig = go.Figure()
    palette = ["#e34948", "#f08a6c", "#eda100", "#c3c2b7", "#a3a29c", "#6b6a66", "#1baf7a", "#2a78d6", "#4a3aa7"]
    for i, lab in enumerate(tl.columns[1:]):
        fig.add_trace(go.Scatter(x=tl["génération"], y=tl[lab], mode="lines", stackgroup="one", name=lab,
                                 line=dict(width=0.5, color=palette[i])))
    return neutral_layout(fig, 460, xaxis_title="génération", yaxis_title="part des choix (%)", hovermode="x unified")


# ════════════════════════════════════════════════════════════════════════════
#  Callbacks : instance et comparaison
# ════════════════════════════════════════════════════════════════════════════

def _params(state) -> dict:
    return {"source": state.source, "classe": state.classe, "n": int(state.n_items), "seed": int(state.seed),
            "fichier": state.fichier}


def refresh_instance(state):
    try:
        new = B.build_instance(_params(state))
    except Exception as e:  # noqa: BLE001
        notify(state, "error", f"Instance impossible à construire : {e}")
        return
    state.inst = new
    state.inst_desc = B.describe(new)
    state.inst_items = B.items_frame(new)
    state.inst_n, state.inst_m = new.n, new.m
    state.inst_corr = float(np.corrcoef(new.values, new.weights.sum(axis=0))[0, 1])
    state.inst_corr_txt = fr(state.inst_corr, 3)
    state.inst_title = new.name
    state.classe_txt = CLASSES_TXT.get(state.classe, "")
    state.has_results = False
    state.case_done = False


def on_source(state):
    if state.source != B.SOURCES[0]:
        state.fichiers = B.list_files(state.source)
        state.fichier = state.fichiers[0] if state.fichiers else ""
    refresh_instance(state)


def _jeton(state) -> str:
    """Identifiant de la session du visiteur (pour arrêter son propre calcul)."""
    try:
        return str(get_state_id(state))
    except Exception:  # noqa: BLE001
        return "local"


def _compare_thread(instance, keys, runs_, gens, mt, jeton):
    return RS.protege("compare", instance, keys, runs=runs_, generations=gens, milp_time=mt, jeton=jeton)


def _en_cours(debut: str, secondes, estimation: float) -> str:
    return f"{debut} ({secondes} s écoulées ; durée estimée ≈ {RS.duree_lisible(estimation)})"


def _echec(state, result, champ: str) -> bool:
    """Affiche le motif d'un calcul refusé, interrompu ou en erreur ; renvoie True en cas d'échec."""
    if isinstance(result, RS.Echec) or result is None:
        msg = result.message if isinstance(result, RS.Echec) else "Le calcul a échoué."
        state.assign(champ, msg)
        notify(state, "warning" if "arrêté à votre demande" in msg else "error", msg)
        return True
    return False


def _refuser(state, estimation: float, champ: str) -> bool:
    """Refuse un calcul dont la durée estimée dépasse le budget ; renvoie True si refusé."""
    try:
        RS.verifier_budget(estimation)
    except RS.CalculRefuse as e:
        state.assign(champ, str(e))
        notify(state, "error", str(e))
        return True
    return False


def stop_calc(state):
    if RS.arreter(_jeton(state)):
        notify(state, "warning", "Arrêt du calcul demandé.")


def _solution_retenue(state, res):
    """Pour un cas d'usage : objets retenus par la meilleure solution et consommation de chaque ressource."""
    state.case_done = False
    if state.source != "Cas d'usage réel" or "_solution" not in res.columns:
        return
    try:
        _, raw, meta = B.load_use_case(state.fichier)
        top = res["meilleure valeur"].max()
        gagnantes = res[np.isclose(res["meilleure valeur"], top, rtol=1e-9)]
        exact = gagnantes[gagnantes["code"].isin(["MILP", "DP"])]
        best = (exact if len(exact) else gagnantes).iloc[0]
        mask = np.asarray(best["_solution"]).astype(bool)
        sel = raw[mask]
        state.case_selection = B.generic_items(raw, meta)[mask]
        state.case_n_sel = int(mask.sum())
        state.case_value_txt = fr(float(sel[meta["value_column"]].sum()), 1)
        used = [f"{fr(sel[c].sum(), 1)} sur {fr(cap, 0)} {u} ({fr(100 * sel[c].sum() / cap, 1)} %)"
                for c, cap, u in zip(meta["weight_columns"], meta["capacities"], meta["unites"])]
        noms = ", ".join(gagnantes["méthode"])
        state.case_summary = (f"Meilleure valeur atteinte par : **{noms}**. Solution affichée : {best['méthode']}. "
                              f"Ressources utilisées : {' ; '.join(used)}.")
        state.case_done = True
    except Exception as e:  # noqa: BLE001
        notify(state, "warning", f"Détail de la solution indisponible : {e}")


def _compare_status(state, status, result=None):
    if not isinstance(status, bool):
        state.status_msg = _en_cours("Calcul en cours…", status, state.estim)
        return
    state.busy = False
    if not status or _echec(state, result, "status_msg"):
        if not status:
            state.status_msg = "Le calcul a échoué."
            notify(state, "error", "Le calcul a échoué.")
        return
    res, conv, actions = result
    out, best = format_table(res[RES_COLS])
    state.res_best = best
    state.res_table = out
    state.conv_fig = convergence_fig(conv) if len(conv.columns) > 1 else neutral_layout(go.Figure())
    state._last_actions = actions
    state._last_res = res.drop(columns=["_solution"], errors="ignore")
    key = state.action_method if state.action_method in actions else (list(actions)[0] if actions else None)
    state.action_fig = actions_fig(actions[key]) if key else neutral_layout(go.Figure())
    best = res.sort_values("écart moyen (%)").iloc[0]
    state.best_method = best["méthode"]
    state.best_gap_txt = fr(float(best["écart moyen (%)"])) + " %"
    state.ref_value_txt = fr(float(res["référence"].iloc[0]), 0)
    _solution_retenue(state, res)
    state.has_results = True
    state.status_msg = "Comparaison terminée."
    notify(state, "success", "Comparaison terminée.")


def run_compare(state):
    if state.busy:
        return
    keys = [LABEL2KEY[m] for m in state.methods_sel]
    if not keys:
        notify(state, "warning", "Choisissez au moins une méthode.")
        return
    runs_, gens, mt = int(state.runs), int(state.generations), float(state.milp_time)
    estimation = RS.estimer_comparaison(state.inst, keys, runs_, gens, mt)
    if _refuser(state, estimation, "status_msg"):
        return
    state.estim = estimation
    state.busy = True
    state.status_msg = f"Calcul lancé (durée estimée ≈ {RS.duree_lisible(estimation)})…"
    invoke_long_callback(state, _compare_thread, [state.inst, keys, runs_, gens, mt, _jeton(state)],
                         _compare_status, [], period=1000)


def export_csv(state):
    """Télécharge les résultats de l'essai (aucun enregistrement sur le serveur)."""
    import tempfile
    if len(state._last_res) == 0:
        notify(state, "warning", "Lancez d'abord une comparaison.")
        return
    d = tempfile.mkdtemp(prefix="essai_")
    chemin = os.path.join(d, "resultats_essai.csv")
    state._last_res.to_csv(chemin, index=False, sep=";", decimal=",", encoding="utf-8-sig")
    download(state, content=chemin, name="resultats_essai.csv")


def on_action_method(state):
    if state.action_method in state._last_actions:
        state.action_fig = actions_fig(state._last_actions[state.action_method])


# ════════════════════════════════════════════════════════════════════════════
#  Expériences reproductibles : scénarios figés (lecture seule) et reproduction dans la session
# ════════════════════════════════════════════════════════════════════════════
FICHIERS_OR = B.list_files("PSDMd OR-Library")
_FIGES_PRETS = False


def assurer_scenarios_figes():
    """Crée une seule fois, de façon idempotente, les scénarios préparés (étiquette « figé »).

    Ils décrivent le graphe des tâches (paramètres, construction de l'instance, résolution) et portent les
    paramètres figés ; l'interface ne les écrit jamais et ne les exécute pas : la reproduction se fait dans la
    session du visiteur, sans écriture partagée."""
    global _FIGES_PRETS
    if _FIGES_PRETS:
        return
    try:
        existants = {sc.name for sc in tp.get_scenarios()}
        for sc_def in SF.SCENARIOS:
            nom = f"[figé] {SF.etiquette(sc_def)}"
            if sc_def["type"] != "compare" or nom in existants:
                continue
            sc = tp.create_scenario(SCENARIO_CFG, name=nom)
            sc.parametres.write(SF.parametres_effectifs(sc_def, FICHIERS_OR))
            sc.add_tag("figé")
    except Exception:  # noqa: BLE001  (les fiches restent consultables sans l'enregistrement Taipy)
        pass
    _FIGES_PRETS = True


def on_init(state):
    assurer_scenarios_figes()
    on_sf(state)


sf_lov = [SF.etiquette(x) for x in SF.SCENARIOS]
sf_map = {SF.etiquette(x): x["id"] for x in SF.SCENARIOS}
sf_sel = sf_lov[0]
SF_RES_COLS = ["méthode", "référence du mémoire (écart %)", "reproduction (écart %)", "valeur moyenne obtenue", "temps moyen (s)"]
sf_titre = sf_question = sf_protocole = sf_attendu = sf_ref_txt = sf_campagne = ""
sf_type = "compare"
sf_params = pd.DataFrame(columns=["paramètre", "valeur"])
sf_ref = pd.DataFrame(columns=["méthode", "écart moyen (%)"])
sf_res = pd.DataFrame(columns=SF_RES_COLS)
SF_HIST_COLS = ["épisode", "valeur obtenue", "exploration ε", "part de UX + BF3 (%)"]
sf_hist = pd.DataFrame(columns=SF_HIST_COLS)
sf_ref_n = 0
sf_conv_fig = neutral_layout(go.Figure())
sf_done = False
sf_msg = "Choisissez une expérience puis cliquez sur « Lancer la reproduction »."
sf_lecture = ""
sf_run_id = ""


def _sf_courant() -> dict:
    return SF.PAR_ID[sf_map[sf_sel]]


def on_sf(state):
    sc = SF.PAR_ID[state.sf_map[state.sf_sel]]
    p = SF.parametres_effectifs(sc, FICHIERS_OR)
    state.sf_titre, state.sf_question, state.sf_protocole = sc["titre"], sc["question"], sc["protocole"]
    state.sf_attendu, state.sf_campagne, state.sf_type = sc["attendu"], sc["campagne"], sc["type"]
    state.sf_params = SF.table_parametres(p)
    ref = SF.reference_de(sc["id"])
    if len(ref):
        state.sf_ref = pd.DataFrame({"méthode": ref["méthode"], "écart moyen (%)": ref["écart moyen (%)"].map(fr)})
        state.sf_ref_txt = f"Résultat de référence (campagne complète) : {ref['périmètre'].iloc[0]}."
    else:
        state.sf_ref = pd.DataFrame(columns=["méthode", "écart moyen (%)"])
        state.sf_ref_txt = sc.get("reference_texte", "")
    state.sf_ref_n = len(ref)
    state.sf_res = pd.DataFrame(columns=SF_RES_COLS)
    state.sf_hist = pd.DataFrame(columns=SF_HIST_COLS)
    state.sf_conv_fig = neutral_layout(go.Figure())
    state.sf_done = False
    state.sf_lecture = ""
    state.sf_msg = "Cliquez sur « Lancer la reproduction » pour refaire cette étape en version réduite."


def _sf_thread(sid, jeton):
    sc = SF.PAR_ID[sid]
    p = SF.parametres_effectifs(sc, FICHIERS_OR)
    if sc["type"] == "pretrain":
        return RS.protege("pretrain_demo", episodes=p["episodes"], classe=p["classe"], n=p["n"], seed=p["seed"],
                          generations=p["generations"], jeton=jeton)
    inst_ = B.build_instance(p)
    return RS.protege("compare", inst_, p["methodes"], runs=p["runs"], generations=p["generations"],
                      milp_time=p["milp_time"], jeton=jeton)


def _sf_status(state, status, result=None):
    if not isinstance(status, bool):
        state.sf_msg = _en_cours("Reproduction en cours…", status, state.estim)
        return
    state.busy = False
    if not status or _echec(state, result, "sf_msg"):
        if not status:
            state.sf_msg = "La reproduction a échoué."
            notify(state, "error", "La reproduction a échoué.")
        return
    sc = SF.PAR_ID[state.sf_run_id]
    if sc["type"] == "pretrain":
        h, info = result
        state.sf_hist = pd.DataFrame({"épisode": h["épisode"], "valeur obtenue": h["valeur obtenue"].map(lambda v: fr(v, 0)),
                                     "exploration ε": h["exploration ε"].map(lambda v: fr(v, 3)),
                                     "part de UX + BF3 (%)": h["part de UX + BF3 (%)"].map(lambda v: fr(v, 1))})
        fig = go.Figure(go.Scatter(x=h["épisode"], y=h["exploration ε"], mode="lines+markers", name="exploration ε",
                                   line=dict(width=3, color="#2a78d6")))
        fig.add_trace(go.Scatter(x=h["épisode"], y=h["part de UX + BF3 (%)"] / 100, mode="lines+markers",
                                 name="part de UX + BF3", line=dict(width=3, color="#1baf7a")))
        state.sf_conv_fig = neutral_layout(fig, 380, xaxis_title="épisode", yaxis_title="proportion",
                                           legend=dict(orientation="h", y=-0.3))
        state.sf_lecture = (f"{info['états visités']} états sur {info['états au total']} ont été visités pendant cette "
                            f"reproduction (le mémoire en compte 15 sur 27 avec 48 épisodes).")
    else:
        res, conv, _ = result
        ref = SF.reference_de(sc["id"]).set_index("code")["écart moyen (%)"]
        out = pd.DataFrame({"méthode": res["méthode"],
                            "référence du mémoire (écart %)": [fr(ref[c]) if c in ref.index else "n.d." for c in res["code"]],
                            "reproduction (écart %)": res["écart moyen (%)"].map(fr),
                            "valeur moyenne obtenue": res["valeur moyenne"].map(lambda v: fr(v, 1)),
                            "temps moyen (s)": res["temps moyen (s)"].map(lambda v: fr(v, 2))})
        state.sf_res = out
        state.sf_conv_fig = convergence_fig(conv) if len(conv.columns) > 1 else neutral_layout(go.Figure())
        egalites = int((res["écart moyen (%)"].abs() < 5e-5).sum())
        mesure = ("Ici l'écart est mesuré à la meilleure valeur obtenue parmi les méthodes lancées, sur une seule "
                  "instance et peu de graines : les décimales ne sont donc pas celles de la campagne complète "
                  "(mesurées à la meilleure valeur connue sur 90 exécutions par méthode).")
        if egalites == len(res):
            state.sf_lecture = (f"Les {egalites} méthodes atteignent ici la même valeur : cette reproduction réduite ne "
                                f"permet pas de les départager sur la valeur finale ; seule la courbe de convergence "
                                f"montre une différence de rapidité. {mesure} Le classement de la campagne complète "
                                f"vient des 90 exécutions par méthode.")
        else:
            meilleur = res.sort_values("écart moyen (%)").iloc[0]["méthode"]
            state.sf_lecture = f"Meilleure méthode sur cette reproduction : {meilleur}. {mesure} C'est l'ordre des méthodes qui se compare."
            if egalites > 1:
                state.sf_lecture += f" {egalites} méthodes atteignent la même meilleure valeur et ne se départagent pas."
    state.sf_done = True
    state.sf_msg = "Reproduction terminée."
    notify(state, "success", "Reproduction terminée.")


def run_sf(state):
    if state.busy:
        return
    sc = SF.PAR_ID[state.sf_map[state.sf_sel]]
    p = SF.parametres_effectifs(sc, FICHIERS_OR)
    try:
        if sc["type"] == "pretrain":
            estimation = 6.0 * p["episodes"] * RS.LIMITES.facteur_machine
        else:
            estimation = RS.estimer_comparaison(B.build_instance(p), p["methodes"], p["runs"], p["generations"],
                                                p["milp_time"])
    except Exception as e:  # noqa: BLE001
        notify(state, "error", f"Paramètres du scénario illisibles : {e}")
        return
    if _refuser(state, estimation, "sf_msg"):
        return
    state.estim = estimation
    state.sf_run_id = sc["id"]
    state.busy = True
    state.sf_msg = f"Reproduction lancée (durée estimée ≈ {RS.duree_lisible(estimation)})…"
    invoke_long_callback(state, _sf_thread, [sc["id"], _jeton(state)], _sf_status, [], period=1000)


# ════════════════════════════════════════════════════════════════════════════
#  Pages
# ════════════════════════════════════════════════════════════════════════════
root_md = """
<|part|class_name=app-header|
<|layout|columns=1 auto|columns[mobile]=1 auto|class_name=app-brand|
<|part|
<|RL-in-GA · Problème du sac à dos|text|class_name=app-title|>

<|Apprentissage par renforcement dans l'algorithme génétique · Master Recherche en Informatique · ENI · LIMAD · GLoRIA|text|class_name=app-subtitle|>
|>
<|part|class_name=theme-switch|
<|toggle|theme|>
|>
|>

<|navbar|lov={nav_lov}|class_name=app-nav|>
|>
"""

_ESSAI_INSTANCE = """
# Essai libre

<|Réglez une instance du sac à dos, choisissez les méthodes puis lancez une comparaison bornée : rien n'est enregistré sur le serveur, les résultats restent dans votre session (un export CSV est proposé). Une instance est un ensemble d'objets (poids, profit) et une capacité ; sa difficulté dépend surtout de la corrélation entre profits et poids.|text|class_name=lead|>

<|Étape 1 · Instance|text|class_name=step|>

<|Une instance du sac à dos est un ensemble d'objets (poids, profit) et une capacité. Sa difficulté dépend surtout de la corrélation entre profits et poids : plus elle est forte, plus les objets se ressemblent et plus le choix est délicat.|text|class_name=lead|>

<|layout|columns=1 2|columns[mobile]=1|
<|part|class_name=card|
### Paramètres

<|Source des données|text|class_name=field-label|>

<|{source}|selector|lov={sources}|dropdown|on_change=on_source|class_name=fullwidth|>

<|part|render={source == "Pisinger (générée)"}|
<|Classe d'instance (Pisinger, 2005)|text|class_name=field-label|>

<|{classe}|toggle|lov={classes}|on_change=refresh_instance|>

<|{classe_txt}|text|class_name=caption|>

<|Nombre d'objets : {n_items}|text|class_name=field-label|>

<|{n_items}|slider|min=50|max={n_max_ui}|step=50|on_change=refresh_instance|continuous=False|class_name=fullwidth|>

<|Graine aléatoire|text|class_name=field-label|>

<|{seed}|number|on_change=refresh_instance|>
|>
<|part|render={source != "Pisinger (générée)"}|
<|Instance|text|class_name=field-label|>

<|{fichier}|selector|lov={fichiers}|dropdown|on_change=refresh_instance|class_name=fullwidth|>
|>
|>

<|part|
<|layout|columns=1 1 1|columns[mobile]=1 1 1|class_name=kpi-row|
<|part|class_name=kpi-card|
<|Objets|text|class_name=kpi-label|>
<|{inst_n}|text|class_name=kpi-value|>
|>
<|part|class_name=kpi-card|
<|Contraintes|text|class_name=kpi-label|>
<|{inst_m}|text|class_name=kpi-value|>
|>
<|part|class_name=kpi-card|
<|Corrélation profit–poids|text|class_name=kpi-label|>
<|{inst_corr_txt}|text|class_name=kpi-value|>
|>
|>

<|part|class_name=card mt2|
### Nuage des objets

<|{inst_items}|chart|type=scatter|mode=markers|x=poids|y=profit|marker={scatter_marker}|layout={scatter_layout}|height=400px|>

<|Chaque point est un objet. Un nuage aligné (classes SC, ASC, SS) signifie que tous les objets ont une efficacité voisine : l'heuristique gloutonne ne sait plus les départager.|text|class_name=caption|>
|>
|>
|>

<|Caractéristiques détaillées de l'instance|expandable|expanded=False|class_name=mt2|
<|{inst_desc}|table|show_all|width=100%|>
|>
"""



_ESSAI_COMPARAISON = """
<|Étape 2 · Méthodes et lancement|text|class_name=step mt2|>

<|Toutes les méthodes résolvent la même instance. Les variantes d'algorithme génétique disposent du même budget (100 individus × G générations) ; seule la façon de choisir les opérateurs change.|text|class_name=lead|>

<|layout|columns=1 2|columns[mobile]=1|
<|part|class_name=card|
<|Instance : {inst_title} · {inst_n} objets, {inst_m} contrainte(s)|text|class_name=strong|>

<|Méthodes|text|class_name=step mt2|>

<|{methods_sel}|selector|lov={method_lov}|multiple|mode=check|>

<|Paramètres avancés|expandable|expanded=False|
<|Exécutions par variante d'AG : {runs}|text|class_name=field-label|>

<|{runs}|slider|min=1|max={runs_max_ui}|class_name=fullwidth|>

<|Générations : {generations}|text|class_name=field-label|>

<|{generations}|slider|min=50|max={gens_max_ui}|step=50|class_name=fullwidth|>

<|Limite de temps de la PLNE (s)|text|class_name=field-label|>

<|{milp_time}|number|>
|>

<|Lancer|text|class_name=step mt2|>

<|Lancer la comparaison|button|on_action=run_compare|active={not busy}|class_name=fullwidth plain|>

<|part|render={busy}|
<|progress|>

<|Arrêter le calcul|button|on_action=stop_calc|class_name=fullwidth mt1|>
|>

<|Télécharger les résultats (CSV)|button|on_action=export_csv|active={has_results}|class_name=fullwidth mt1|>

<|{status_msg}|text|class_name=caption|>
|>

<|part|
<|part|render={not has_results}|class_name=card empty-state|
### Résultats

Les résultats apparaîtront ici : tableau comparatif, courbes de convergence et opérateurs choisis par l'agent au fil des générations. Un calcul prend de quelques secondes à une minute selon la taille de l'instance.
|>

<|part|render={has_results}|
<|layout|columns=1 1 1|columns[mobile]=1|class_name=kpi-row|
<|part|class_name=kpi-card kpi-highlight|
<|Meilleure méthode|text|class_name=kpi-label|>
<|{best_method}|text|class_name=kpi-value kpi-value-text|>
|>
<|part|class_name=kpi-card|
<|Meilleur écart moyen|text|class_name=kpi-label|>
<|{best_gap_txt}|text|class_name=kpi-value|>
|>
<|part|class_name=kpi-card|
<|Valeur de référence|text|class_name=kpi-label|>
<|{ref_value_txt}|text|class_name=kpi-value|>
|>
|>

<|part|render={case_done}|class_name=card mt2|
### Solution retenue pour ce cas d'usage

<|layout|columns=1 1|columns[mobile]=1 1|class_name=kpi-row|
<|part|class_name=kpi-card|
<|Objets retenus|text|class_name=kpi-label|>
<|{case_n_sel}|text|class_name=kpi-value|>
|>
<|part|class_name=kpi-card|
<|Valeur totale|text|class_name=kpi-label|>
<|{case_value_txt}|text|class_name=kpi-value|>
|>
|>

<|part|class_name=callout callout-success mt1|
<|{case_summary}|text|mode=markdown|>
|>

<|Liste des objets retenus|expandable|expanded=False|
<|{case_selection}|table|width=100%|show_all|height=480px|>
|>
|>

<|{vue}|toggle|lov={vues}|class_name=mt2 view-switch|>

<|part|render={vue == "Convergence"}|class_name=card mt1|
<|chart|figure={conv_fig}|>

<|Écart du meilleur individu à la référence (échelle logarithmique), moyenne des exécutions. Plus la courbe descend vite et bas, meilleure est la méthode.|text|class_name=caption|>
|>

<|part|render={vue == "Opérateurs choisis"}|class_name=card mt1|
<|{action_method}|toggle|lov=GA-QL-T;GA-QL;GA-UCB;GA-RAND|on_change=on_action_method|>

<|chart|figure={action_fig}|>

<|Part de chaque couple (croisement + mutation) choisi au fil des générations. L'agent pré-entraîné (GA-QL-T) privilégie le croisement uniforme ; l'agent en ligne (GA-QL) choisit presque au hasard.|text|class_name=caption|>
|>

<|part|render={vue == "Tableau détaillé"}|class_name=card mt1|
<|{res_table}|table|width=100%|properties=res_props|show_all|>

<|La meilleure valeur de chaque colonne est surlignée en vert : la plus grande pour les valeurs, la plus faible pour l'écart et le temps.|text|class_name=caption|>
|>
|>
|>
|>
"""

page_essai = Markdown(_ESSAI_INSTANCE + _ESSAI_COMPARAISON)



page_experiences = Markdown("""
# Expériences reproductibles

<|Chaque fiche est une étape clé d'une expérience du mémoire, préparée par l'auteur : question, protocole, paramètres et résultat de référence sont figés. Vous pouvez lancer la reproduction en version réduite pour voir comment nous avons procédé ; vous ne pouvez ni créer, ni modifier, ni supprimer d'expérience, et rien n'est enregistré sur le serveur.|text|class_name=lead|>

<|layout|columns=1 2|columns[mobile]=1|
<|part|class_name=card|
### Choisir une expérience

<|{sf_sel}|selector|lov={sf_lov}|on_change=on_sf|class_name=fullwidth scen-list|height=360px|>

<|Lancer la reproduction|button|on_action=run_sf|active={not busy}|class_name=fullwidth plain mt2|>

<|part|render={busy}|
<|progress|>

<|Arrêter le calcul|button|on_action=stop_calc|class_name=fullwidth mt1|>
|>

<|{sf_msg}|text|class_name=caption|>
|>

<|part|class_name=card|
<|{sf_campagne}|text|class_name=step|>

<|{sf_titre}|text|class_name=strong sf-titre|>

<|**Question.** {sf_question}|text|mode=markdown|>

<|**Protocole.** {sf_protocole}|text|mode=markdown|>

<|part|render={sf_type != "pretrain"}|class_name=pipeline|
<|Paramètres|text|class_name=pipe-node pipe-data|>
<|→|text|class_name=pipe-arrow|>
<|Construire l'instance|text|class_name=pipe-node pipe-task|>
<|→|text|class_name=pipe-arrow|>
<|Instance|text|class_name=pipe-node pipe-data|>
<|→|text|class_name=pipe-arrow|>
<|Résoudre|text|class_name=pipe-node pipe-task|>
<|→|text|class_name=pipe-arrow|>
<|Résultats + convergence|text|class_name=pipe-node pipe-data|>
|>
<|part|render={sf_type == "pretrain"}|class_name=pipeline|
<|Paramètres|text|class_name=pipe-node pipe-data|>
<|→|text|class_name=pipe-arrow|>
<|Instance d'entraînement|text|class_name=pipe-node pipe-task|>
<|→|text|class_name=pipe-arrow|>
<|Épisodes de Q-learning|text|class_name=pipe-node pipe-task|>
<|→|text|class_name=pipe-arrow|>
<|Table Q apprise|text|class_name=pipe-node pipe-data|>
|>

<|Graphe des tâches : les données (en gris) alimentent les tâches (en bleu).|text|class_name=caption|>

#### Paramètres figés

<|{sf_params}|table|width=100%|show_all|>

#### Référence

<|{sf_ref_txt}|text|class_name=caption|>

<|part|render={sf_ref_n > 0}|
<|{sf_ref}|table|width=100%|show_all|>
|>

<|part|render={sf_done}|
#### Reproduction

<|part|render={sf_type != 'pretrain'}|
<|{sf_res}|table|width=100%|show_all|>
|>

<|part|render={sf_type == 'pretrain'}|
<|{sf_hist}|table|width=100%|show_all|>
|>

<|chart|figure={sf_conv_fig}|>

<|{sf_lecture}|text|class_name=caption|>
|>

<|part|class_name=interpretation|
<|**Ce qui doit être retrouvé.** {sf_attendu}|text|mode=markdown|>
|>
|>
|>
""")

page_about = Markdown("""
# À propos

<|layout|columns=1 1|columns[mobile]=1|
<|part|class_name=card|
### Le projet

**Intégration de l'apprentissage par renforcement dans l'algorithme génétique pour la résolution du problème de sac à dos complexe**, mémoire de Master Recherche en Informatique.

- **Auteur** : RALAIVAO Niaiko Michaël
- **Encadrement** : Pr MAHATODY Thomas ; Dr RABETAFIKA Louis Haja ; Dr RATOVONDRAHONA Alain Josué
- **Établissement** : École Nationale d'Informatique, Université de Fianarantsoa
- **Laboratoire** : LIMAD, équipe **GLoRIA** (Génie Logiciel et Recherche émergente en Intelligence Artificielle)

### Documents

<|{doc_resultats}|file_download|label=Analyse des résultats (PDF)|>

<|{doc_discussion}|file_download|label=Discussion (PDF)|>
|>
<|part|class_name=card|
### Architecture

<|part|class_name=figure figure-theme|
<|{img_archi}|image|width=100%|class_name=img-clair|>
<|{img_archi_sombre}|image|width=100%|class_name=img-sombre|>
|>

### Code source et reproductibilité

<|{CODE_TXT}|text|mode=markdown|>

Technologies : Python, NumPy, SciPy (solveur HiGHS), Pandas, Matplotlib et Plotly.
|>
|>
""")

page_presentation = Html(PRES.construire(GITHUB_URL, VERSION))
pages = {"/": root_md, "presentation": page_presentation, "essai": page_essai, "experiences": page_experiences,
         "a_propos": page_about,
         # anciennes adresses : redirigées vers les pages qui absorbent leur contenu
         "accueil": page_presentation, "comprendre": page_presentation, "politique": page_presentation,
         "resultats": page_presentation, "hypotheses": page_presentation, "instance": page_essai,
         "comparaison": page_essai, "cas_usage": page_experiences, "scenarios": page_experiences}

stylekit = {"color_primary": "#1C5CAB", "color_secondary": "#1baf7a", "border_radius": 10,
            "font_family": FONT}

# Thème sombre : bleu principal éclairci (le bleu #1C5CAB du thème clair n'atteint que 2:1 de contraste sur fond sombre)
DARK_THEME = {"palette": {"primary": {"main": "#8CB8FF"}}}

gui = Gui(pages=pages, css_file="assets/style.css")

if __name__ == "__main__":
    orchestrator = tp.Orchestrator()
    orchestrator.run()
    gui.run(title="RL-in-GA · Sac à dos", host=os.environ.get("HOST", "127.0.0.1"),
            port=int(os.environ.get("PORT", "5000")), dark_mode=os.environ.get("DARK_MODE", "0") == "1",
            stylekit=stylekit, dark_theme=DARK_THEME, use_reloader=False, favicon="assets/icons/resultats.svg", watermark="",
            run_browser=os.environ.get("NO_BROWSER") is None, debug=False)
