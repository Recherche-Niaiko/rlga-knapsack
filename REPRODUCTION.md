# Reproduction des résultats, tableaux et figures du mémoire

Ce document dit, pour chaque résultat du mémoire, **quel script l'a produit, dans quelle version, et comment le relancer**. Il évite de perdre la main sur les expériences : toute valeur citée dans le chapitre 7 renvoie à une étape ci-dessous.

Version du dépôt : 1.0.1. Les scripts inchangés depuis la version publique portent la version **1.0.0** ; ceux créés ou modifiés depuis portent **1.0.2-dev** (numéro provisoire, à confirmer par l'auteur au prochain versionnement).

## 1. Principe

- `reproduction/etapes.csv` : une ligne par étape (script, version, commande exacte, sorties, durée). C'est la source unique ; ne pas dupliquer les commandes ailleurs.
- `reproduction/manifeste_resultats.csv` : quel tableau ou quelle figure du mémoire provient de quelle étape.
- `reproduction/reproduire.py` : lance les étapes et consigne chaque exécution dans `results/PROVENANCE.csv` (date, étape, script, version du script, version du dépôt, commit, durée, code de retour).
- Les tableaux du mémoire sont **recopiés à la main** depuis `results/analyse/*/*.md` : après une relance, comparer ces fichiers aux tableaux du chapitre 7 avant toute modification (règle du projet : aucun chiffre n'est changé sans relancer la campagne).

## 2. Utilisation

```bash
export TZ=Indian/Antananarivo OPENBLAS_NUM_THREADS=1      # obligatoire
python reproduction/reproduire.py liste                    # étapes et éléments du mémoire
python reproduction/reproduire.py origine fig:e3-ecart     # d'où vient cet élément ?
python reproduction/reproduire.py lancer e1 --simulation   # affiche la commande sans l'exécuter
python reproduction/reproduire.py lancer e1 --confirmer    # exécute (réécrit results/)
python reproduction/reproduire.py tout --simulation        # toutes les étapes, dans l'ordre
```

- `--confirmer` est exigé pour toute exécution réelle, car les campagnes réécrivent `results/`.
- L'étape `tout` exclut `captures` (elle exige l'application lancée) et `e3bis_longue` (jusqu'à plusieurs heures) ; les lancer explicitement.
- Ordre des dépendances : `train` avant `e1`, `e2`, `e3`, `e5` ; `e3` avant `e3bis_budget` et `e3bis_longue` ; `e3bis_longue` avant `e3_certifier`.
- Environnement : `03_REALISATION_RL_GA_KP/.venv` (voir `requirements.txt`). HiGHS est toujours appelé avec `mip_rel_gap = 0`.

## 3. Étapes

| Étape | Script @ version | Commande | Sorties | Durée | Test |
|---|---|---|---|---|---|
| `e0_pilote` | `experiments/exp0_pilot.py` @ 1.0.0 | `python experiments/exp0_pilot.py && python experiments/analysis.py exp0_pilot` | results/exp0_pilot/*.csv ; results/analyse/exp0_pilot/ ; results/figures/fig00_pilote_* | non mesurée | reproductible (2 exécutions identiques, 252/252) ; données d'origine remplacées le 29/10/2026 (copie : results/exp0_pilot_v1.0.1/) |
| `e0_configs` | `experiments/exp0_configs_fixes.py` @ 1.0.2-dev | `python experiments/exp0_configs_fixes.py` | results/exp0_pilot_fixed/{runs,runs_gap,ecart_par_classe}.csv | non mesurée (6 instances × 9 configurations × 6 graines) | identique au tableau du mémoire (29/10/2026) |
| `e0_recompenses` | `experiments/exp0_recompenses.py` @ 1.0.2-dev | `python experiments/exp0_recompenses.py` | results/exp0_recompenses/{Q_R*.json,runs_gap.csv,ecart_par_classe.csv} | ≈ 3 min (mesuré) | identique à la relance (calcul déterministe) |
| `train` | `experiments/run_all.py (étape train)` @ 1.0.0 | `python experiments/run_all.py train && python experiments/analysis.py qtables` | results/qtables/ ; results/figures/fig05*, fig06* | voir e1 (Q_ALL_phi ≈ 69 s) | tables Q identiques (Q_OOD et Q_ALL_phi) |
| `e1` | `experiments/run_all.py (étape e1)` @ 1.0.0 | `python experiments/run_all.py e1 && python experiments/analysis.py e1_kp01_generes` | results/e1_kp01_generes/ ; results/analyse/e1_kp01_generes/ ; results/figures/fig01_*, fig04_* | non mesurée seule (≈ 2 h pour train, e1, e2, e3 et e5) | tableaux d'analyse identiques |
| `e2` | `experiments/run_all.py (étape e2)` @ 1.0.0 | `python experiments/run_all.py e2 && python experiments/analysis.py e2_kp01_benchmarks` | results/e2_kp01_benchmarks/ ; results/analyse/e2_kp01_benchmarks/ ; results/figures/fig02_* | voir e1 | tableaux d'analyse identiques |
| `e3` | `experiments/run_all.py (étape e3)` @ 1.0.0 | `python experiments/run_all.py e3` | results/e3_mkp/{runs,references,runs_gap}.csv | voir e1 | tableaux d'analyse identiques |
| `e3bis_budget` | `experiments/e3_bis.py` @ 1.0.2-dev | `python experiments/e3_bis.py budget` | results/e3_mkp/e3_bis_budget_egal.csv | non mesurée (≈ 2 s × 58 instances) | 3 instances sur 58 diffèrent (PLNE limitée à 2 s, dépend de la machine) : écart moyen 0,137 % contre 0,121 % |
| `e3bis_longue` | `experiments/e3_bis.py` @ 1.0.2-dev | `python experiments/e3_bis.py longue` | results/e3_mkp/e3_bis_longue.csv | 3 412 s au plus par instance (mesuré) ; plafond 1 h, reprise possible | exécuté le 29/10/2026 (campagne d'origine ; non relancé dans la copie) |
| `e3_certifier` | `experiments/e3_certifier.py` @ 1.0.2-dev | `python experiments/e3_certifier.py && python experiments/analysis.py e3_mkp` | results/e3_mkp/{references,runs_gap}.csv ; results/analyse/e3_mkp/ ; results/figures/fig03_* | < 1 min (mesuré) | identique |
| `e5` | `experiments/run_all.py (étape e5)` @ 1.0.0 | `python experiments/run_all.py e5 && python experiments/analysis.py e5` | results/e5_scalabilite/ ; results/figures/fig07_* | voir e1 | valeurs identiques (hors temps) |
| `cas_usage` | `experiments/cas_usage_eval.py` @ 1.0.0 | `python experiments/cas_usage_eval.py` | cas_usage/resultats_cas_usage.{csv,md} | non mesurée | valeurs identiques (hors temps) |
| `performance` | `tests/test_performance.py` @ 1.0.0 | `python -m unittest discover -s tests -p test_performance.py` | results/performance/rapport_performance.{csv,md} | non mesurée seule (≈ 2 min pour les 36 tests) | exécuté (durées propres à la machine) |
| `schema_boucle` | `experiments/schemas.py` @ 1.0.2-dev | `python experiments/schemas.py` | results/figures/fig08_boucle_rl_ag.png | non mesurée | figure identique octet à octet |
| `captures` | `app_taipy/captures.py` @ 1.0.0 | `(application lancée sur PORT) python app_taipy/captures.py` | results/figures/app_*.png | non mesurée | non testé (application requise) |
| `analyse_complete` | `experiments/analysis.py` @ 1.0.2-dev | `python experiments/analysis.py` | results/analyse/ ; results/figures/* | non mesurée | 15 fichiers sur 20 identiques ; les 5 différents concernent le pilote |

## 4. Correspondance avec le mémoire

| Élément | Identifiant dans le mémoire | Chapitre | Étape | Fichier ou source |
|---|---|---|---|---|
| Figure | fig:e0-ecart | 7.2 | `e0_pilote` | fig00_pilote_ecart_par_classe |
| Tableau | tbl:configs-fixes | 7.2 | `e0_configs` | results/exp0_pilot_fixed/ecart_par_classe.csv |
| Tableau | tbl:recompenses | 7.2 | `e0_recompenses` | results/exp0_recompenses/ecart_par_classe.csv |
| Figure | fig:entrainement | 7.2 | `train` | fig06_entrainement_Q_OOD |
| Figure | fig:qtable | 7.2 | `train` | fig05_qtable_Q_OOD |
| Figure | fig:qtable-phi | Annexe | `train` | fig05b_qtable_Q_ALL_phi |
| Tableau | tbl:e1 | 7.3 | `e1` | results/analyse/e1_kp01_generes/ecart_moyen.md |
| Tableau | tbl:e1-tests | 7.3 | `e1` | results/analyse/e1_kp01_generes/tests_statistiques.md |
| Figure | fig:e1-ecart, e1-boites, e1-rangs, e1-succes, e1-convergence, e1-diversite, e1-qualite | 7.3 | `e1` | fig01_e1_* |
| Figure | fig:politique | 7.3 | `e1` | fig04_politique_actions |
| Tableau | tbl:e2, tbl:jooken | 7.4 | `e2` | results/analyse/e2_kp01_benchmarks/ecart_moyen.md |
| Figure | fig:e2-ecart, e2-rangs, e2-succes, e2-qualite, e2-boites, e2-convergence | 7.4 et annexe | `e2` | fig02_e2_* |
| Tableau | tbl:e3 | 7.5 | `e3_certifier` | results/analyse/e3_mkp/ecart_moyen.md ; friedman_rangs.md |
| Tableau | tbl:e3bis | 7.5 | `e3bis_budget` | results/e3_mkp/e3_bis_budget_egal.csv ; e3_bis_longue.csv ; ecart_moyen.md |
| Figure | fig:e3-ecart, e3-rangs, e3-succes, e3-boites, e3-qualite | 7.5 et annexe | `e3_certifier` | fig03_e3_* |
| Tableau | tbl:e5 | 7.6 | `e5` | results/e5_scalabilite/ |
| Figure | fig:scalabilite | 7.6 | `e5` | fig07_scalabilite |
| Tableau | tbl:resultats-cas | 7.7 | `cas_usage` | cas_usage/resultats_cas_usage.md |
| Figure | fig:cas-usage | 7.7 | `cas_usage` | app_cas_usage (capture) |
| Figure | fig:boucle-rl-ag | 5 | `schema_boucle` | fig08_boucle_rl_ag |
| Figure | fig:app-accueil … fig:app-scenarios | 6 | `captures` | app_*.png |
| Tableau | tbl:validite (tests et ressources) | 6 | `performance` | results/performance/rapport_performance.md |
| Tableau | tbl:synthese-hypotheses, tbl:verdicts | 7.8 et 8 | `(synthèse manuelle)` | construit à la main à partir des étapes e1, e2, e3, e5 : aucun script |
| Figure | schémas Mermaid et Matplotlib des chapitres 1 à 5 (d01…d24, organigrammes) | 1 à 6 | `(dépôt du mémoire)` | 04_MANUSCRIT/schemas/render.sh et scripts *.py : voir P-FIG |

## 5. Points à connaître

- **Récompenses (R1 à R3)** : le script d'origine du tableau n'ayant pas été conservé, `exp0_recompenses.py` le reconstitue ; ses valeurs (relance du 29/10/2026) remplacent celles de la première campagne, qui différaient légèrement (classement identique). Voir `results/exp0_recompenses/`.
- **Configurations fixes** : `exp0_configs_fixes.py` (1.0.2-dev) a été écrit pour reproduire le tableau ; les données `results/exp0_pilot_fixed/runs.csv` datent de la campagne d'origine. Le script n'a pas encore été lancé : ses sorties ne sont pas comparées au tableau du mémoire.
- **E3 et optimums certifiés** : `e3_certifier.py` remplace la référence des 20 instances non prouvées en 60 s par l'optimum certifié (E3-bis « longue »), conserve les anciens fichiers (`*_v1.0.1.csv`) et ne relance aucune exécution de l'algorithme génétique.
- **Entraînement** : `experiments/train_qtables.py` est une version autonome de l'étape `train` de `run_all.py` ; l'équivalence exacte n'a pas été vérifiée.
- **Éléments sans script** : les tableaux de synthèse des hypothèses et des verdicts sont construits à la main ; les schémas des chapitres 1 à 6 relèvent du dépôt du mémoire (voir `06_DOSSIER_CHERCHEUR/P-FIG_lecture_des_figures.md`).
- **Tests de reproduction (29/10/2026)** : la reproduction complète a été lancée dans une copie isolée du dépôt (les résultats du mémoire n'ont pas été touchés) puis comparée à ces résultats avec `reproduction/comparer.py`. Les campagnes E1, E2 et E3, les tables Q, les configurations fixes, les récompenses, E5 et les cas d'usage redonnent **exactement** les mêmes valeurs ; l'AG est déterministe pour une graine donnée.
- **Pilote de calibration** : les données d'origine ne se reproduisaient pas avec le code actuel (UCB1 et Q-learning en ligne différaient ; les contrôleurs ont probablement été modifiés après le pilote, explication non vérifiée). Le pilote relancé avec le code actuel est **déterministe** (deux exécutions : 252 résultats identiques sur 252) ; sur décision de l'auteur (29/10/2026), ces résultats remplacent les anciens dans `results/exp0_pilot/`, `results/analyse/exp0_pilot/` et dans le mémoire (§7.2.1). Les données d'origine sont conservées dans `results/exp0_pilot_v1.0.1/` et `results/analyse/exp0_pilot_v1.0.1/`.
- **Limites de temps** : l'étape `e3bis_budget` (PLNE limitée à 2 s) dépend de la vitesse de la machine : 3 instances sur 58 ont donné une valeur différente. Les durées mesurées (E5, performance) sont propres à chaque machine.
- **Correction** : `exp0_pilot.py` et `rlga_kp/controllers.py` ont dû être corrigés pour que le pilote puisse tourner (garde `__main__` exigée par le contexte « spawn » ; variantes de contrôleur `GA-QL-a/b/c` rendues visibles des processus fils). Ces corrections ne changent pas les autres campagnes.
- **Étape non testée** : `captures` (exige l'application lancée).
