# Plan détaillé des campagnes complémentaires F-01, F-02 et F-03 (version 1.0.4)

**Statut : plan seulement. Rien n'est implémenté ni exécuté** tant que l'auteur ne l'a pas demandé explicitement.

Historique de la décision :
- 23/11/2026 (D-07, D-08, D-09) : les limites relevées par M. Josué sont consignées en perspectives ; campagnes planifiées « après la soutenance ».
- 25/11/2026 : l'auteur juge F-02 aussi importante que F-01 et demande un plan détaillé de F-01, F-02 et F-03 **pour anticiper la version 1.0.4**. Le moment d'exécution (avant ou après la soutenance) reste à fixer : voir `PLANNING_VERSION_1.0.4.md` à la racine.

Règles d'honnêteté (CLAUDE.md) : les résultats existants ne changent pas ; les nouveaux résultats s'ajoutent, favorables ou non ; les critères de lecture ci-dessous sont **fixés avant l'exécution** et ne doivent pas être modifiés après avoir vu les résultats.

Correspondance avec les points de M. Josué : F-01 ↔ J1 (protocole de transfert), F-02 ↔ J2 (origine du gain), F-03 ↔ J4 (temps égal). Réponses argumentées : `04_MANUSCRIT/corrections_v1.0.3/REPONSES_POINTS_JOSUE.md`.

---

## 0. Socle commun aux trois campagnes

### 0.1 Ce qui existe déjà dans le code (vérifié le 25/11/2026)

| Élément | Fichier | Utilité pour F-01 à F-03 |
|---|---|---|
| `QLearningController(learn=...)` | `rlga_kp/controllers.py` | F-01 : `learn=False` fige la table sans autre modification |
| `make_controller(key, **kw)` | `rlga_kp/controllers.py` | point d'entrée unique des nouvelles clés de méthode |
| `GA-QL-T` = table Q_OOD chargée, `eps_start = eps_end = 0,05`, `learn=True` | idem | méthode de référence de F-01 et F-02 |
| `RunResult.actions` (action de chaque génération) | `rlga_kp/ga.py` | F-02 : fréquences des actions |
| `phase_freq` (fréquences par tiers de recherche, moyenne par instance et méthode) dans `curves.npz` | `experiments/common.py` | F-02 : source secondaire des fréquences |
| `GAConfig.time_limit` (arrêt anticipé seulement) | `rlga_kp/ga.py` | F-03 : insuffisant tel quel (voir § 3.3) |
| `run_campaign(name, instances, keys, seeds, cfg, ctrl_kw)` | `experiments/common.py` | exécution parallèle ; écrit `runs.csv` et `curves.npz` dans `results/<name>/` |
| `finish()` recalcule les références (PLNE 30 à 60 s par instance) | `experiments/run_all.py` | **à ne pas rappeler** : réutiliser les `references.csv` existants |

### 0.2 Principes d'organisation

- **Nouveau script unique** `experiments/complements.py` (étapes `f01`, `f02-freq`, `f02`, `f03`, `analyse`), sur le modèle de `run_all.py`, appelé par `launch.sh` ou directement. Aucun fichier de résultats existant n'est réécrit.
- **Dossiers de sortie séparés** : `results/complements/f01/<campagne>/`, `results/complements/f02/<campagne>/`, `results/complements/f03/<campagne>/`. Chaque dossier contient `runs.csv`, `curves.npz`, `runs_gap.csv` (écart calculé avec le `references.csv` **existant** de la campagne d'origine, par `attach_reference`) et un `MANIFESTE.json` (date, commit, version de Python et de NumPy, graines, paramètres, durée).
- **Appariement** : mêmes instances, mêmes graines (`range(10)`), même configuration (`n_generations = 200`, `pop_size = 100`) que E1, E2 et E3. Les tests statistiques comparent les nouvelles méthodes aux méthodes existantes **par instance** (moyenne sur les 10 graines), comme au chapitre 7.
- **Garde-fou de reproductibilité** (avant toute campagne) : relancer `GA-QL-T` sur 3 instances × 2 graines de E1 et vérifier que les valeurs obtenues sont identiques à celles de `runs.csv`. Si elles diffèrent (version de NumPy, ordre des graines), l'appariement doit se faire contre une **réexécution** de `GA-QL-T` dans le même lot, et non contre les anciens résultats.
- **Analyse** : fonctions ajoutées à `experiments/analysis.py` (option `complements`), libellés, couleurs et ordre des nouvelles méthodes dans `LABELS`, `COLORS`, `ORDER`. Tests : Wilcoxon apparié, correction de Holm sur la famille de comparaisons de chaque campagne, taille d'effet A₁₂ de Vargha-Delaney, bilan victoires/égalités/défaites.
- **Environnement** : `export TZ=Indian/Antananarivo OPENBLAS_NUM_THREADS=1`, contexte `spawn`.

### 0.3 Coûts mesurés servant aux estimations

Temps processeur cumulé de `GA-QL-T` dans les campagnes existantes : E1 ≈ 2 470 s (540 exécutions), E2 ≈ 1 860 s (310), E3 ≈ 1 100 s (580), soit ≈ 5 430 s par méthode pour les trois campagnes. Avec 7 processus (8 cœurs logiques), une méthode supplémentaire sur E1 + E2 + E3 prend **environ 13 à 15 minutes**.

---

## F-01 · Table Q figée pendant le test (réponse à J1)

### Question

Le gain de `GA-QL-T` vient-il de la **politique apprise hors ligne** ou de son **ajustement pendant chaque exécution** (α = 0,1, au plus 200 mises à jour) ?

### Variantes

| Clé | Table | Apprentissage pendant le test | Exploration | Rôle |
|---|---|---|---|---|
| `GA-QL-T` (existante) | Q_OOD copiée | oui (α = 0,1) | ε = 0,05 | référence |
| `GA-QL-F` (nouvelle, **principale**) | Q_OOD copiée | **non** (`learn=False`) | ε = 0,05 | isole l'effet de l'ajustement, toutes choses égales par ailleurs |
| `GA-QL-F0` (nouvelle, secondaire) | Q_OOD copiée | non | **ε = 0** | politique purement gloutonne : ce que « vaut » la table seule |

Choix proposé : `GA-QL-F` est la comparaison principale (une seule différence avec `GA-QL-T`) ; `GA-QL-F0` est descriptive. **Décision de l'auteur à confirmer** (avec M. Josué si possible).

Remarque technique : avec ε = 0 et une table dont 12 états sur 27 n'ont jamais été visités pendant le pré-entraînement (lignes nulles), le choix dans ces états est un tirage uniforme entre actions à égalité (`rng.choice` sur les maxima) ; ce comportement est à documenter.

### Modifications de code prévues

1. `rlga_kp/controllers.py`, dans `make_controller` :
   ```python
   if key == "GA-QL-F":
       return QLearningController.load(kw.pop("qtable"), eps_start=0.05, eps_end=0.05, learn=False,
                                       name="AG + Q-learning (table figée)", **kw)
   if key == "GA-QL-F0":
       return QLearningController.load(kw.pop("qtable"), eps_start=0.0, eps_end=0.0, learn=False,
                                       name="AG + Q-learning (table figée, glouton)", **kw)
   ```
   Ces deux clés doivent être testées **avant** la branche générique `key.startswith("GA-QL-")` (sinon elles seraient prises pour des variantes d'hyperparamètres de l'expérience 0).
   Point à vérifier : avec `eps_start = eps_end = 0`, le calcul de `decay` (`eps_start > eps_end` faux → `decay = 1`) ne divise pas par zéro.
2. `METHOD_LABELS` (contrôleurs) et `LABELS`, `COLORS`, `ORDER` (`analysis.py`).
3. Application : aucune modification obligatoire ; ajout éventuel de la méthode dans la page de comparaison seulement si l'auteur le demande.

### Tests unitaires prévus (`tests/test_unitaires.py`)

- `GA-QL-F` : après une exécution complète, `ctrl.Q` est **identique** à la table chargée (`np.array_equal`), alors que pour `GA-QL-T` elle diffère.
- `GA-QL-F0` : sur un état dont la ligne a un maximum unique, l'action choisie est toujours ce maximum.
- La table du fichier `Q_OOD.json` n'est jamais modifiée (somme de contrôle avant et après).

### Campagnes et coût

E1 (540 exécutions), E2 (310), E3 (580) pour `GA-QL-F` : ≈ 15 min ; avec `GA-QL-F0` : ≈ 30 min. Références : `references.csv` existants (aucun appel à la PLNE).

### Analyse prévue

- Tableau : écart moyen par campagne et par sous-ensemble (classes de E1, familles de E2, sous-ensembles de E3) pour `GA-RAND`, `GA-QL-T`, `GA-QL-F`, `GA-QL-F0`, oracle.
- Tests (Holm sur 3 comparaisons par campagne) : `GA-QL-F` contre `GA-QL-T` ; `GA-QL-F` contre `GA-RAND` ; `GA-QL-F0` contre `GA-QL-F`.
- Figure : fréquences des actions par phase de `GA-QL-F` à côté de celles de `GA-QL-T` (même format que la figure de la politique apprise).

### Critères de lecture fixés à l'avance

| Résultat E1 | Lecture |
|---|---|
| `GA-QL-F` non significativement différent de `GA-QL-T` (p Holm ≥ 0,05) **et** `GA-QL-F` meilleur que `GA-RAND` (p Holm < 0,05) | le gain vient de la politique apprise hors ligne ; l'ajustement est négligeable. H2 confirmée sous sa forme forte |
| `GA-QL-F` significativement moins bon que `GA-QL-T` | l'ajustement en cours d'exécution contribue ; H2 se reformule (« initialisation par la table + ajustement ») |
| `GA-QL-F` non meilleur que `GA-RAND` | la table seule n'apporte pas de gain mesurable : résultat négatif important, à conserver et à discuter |

E2 et E3 : lecture descriptive et tests, sans changement des verdicts existants de E3 (transfert en échec).

### Effets sur le mémoire et l'application (si exécutée)

Nouvelle sous-section « Table Q figée pendant le test » dans un nouvel ensemble « Analyses complémentaires » du chapitre 7 (tableau + figure) ; § 8.2 (origine du gain), § 8.5 (la limite correspondante est retirée du tableau des limites ou requalifiée) ; synthèse du § 7.8 ; éventuellement résumé et abstract (une phrase). Application : `contenus.py` seulement si une interprétation de figure change. Mise à jour de `HISTORIQUE.md`, du journal, de `TACHES_CORRECTIONS.md` (E-01, C7-05, C8-04).

---

## F-02 · Témoin « fréquences de la politique » (réponse à J2)

### Question

Le gain de `GA-QL-T` sur l'aléatoire tient-il à une **préférence globale** pour certains couples d'opérateurs (le croisement uniforme), ou à l'**usage de l'état** (diversité, stagnation) ?

### Principe du témoin

Un contrôleur sans état qui reproduit **les mêmes proportions d'actions** que `GA-QL-T` dans chaque phase de la recherche (début, milieu, fin), mais qui tire chaque action **au hasard selon ces proportions**, sans lire la diversité ni la stagnation. S'il fait aussi bien que `GA-QL-T`, l'état n'apporte rien de plus que la préférence globale.

| Clé | Information utilisée | Rôle |
|---|---|---|
| `GA-FREQ-P` (nouvelle, **principale**) | phase de la recherche (3 niveaux, mêmes seuils 1/3 et 2/3 que l'état de l'agent) | témoin demandé par M. Josué |
| `GA-FREQ-G` (nouvelle, secondaire) | aucune (une seule distribution sur toute la recherche) | mesure l'apport de la seule phase |

### Source des fréquences (point méthodologique décisif)

Calculer les fréquences sur les **mêmes** exécutions E1 que celles où le témoin est évalué introduirait une fuite d'information (le témoin « connaîtrait » le comportement de l'agent sur ces instances). Deux sources sont prévues :

1. **Source principale : instances d'entraînement de Q_OOD.** Exécuter `GA-QL-T` sur les 12 instances d'entraînement (UC, WC, SS ; n ∈ {100, 200} ; graines de génération 500 et 501), 10 graines, en enregistrant chaque action et la phase exacte (`progress` de l'observation, mêmes seuils que l'agent). Aucune instance de test n'est utilisée : aucune fuite. Coût : ≈ 120 exécutions courtes, moins de 2 minutes. Sortie : `results/complements/f02/frequences_entrainement.json` (matrice 3 × 9 pour `GA-FREQ-P`, vecteur de 9 pour `GA-FREQ-G`, effectifs).
2. **Source de sensibilité : E1 en « laisser-une-instance-dehors ».** Pour chaque instance de test, fréquences moyennes de `GA-QL-T` sur les 53 **autres** instances de E1, à partir de `phase_freq` déjà enregistré dans `results/e1_kp01_generes/curves.npz` (aucune exécution nouvelle). Attention : `phase_freq` découpe la recherche en tiers de générations (`G // 3`), alors que l'agent utilise `progress < 1/3` et `< 2/3` ; l'écart (une génération à chaque frontière) est négligeable mais doit être signalé.

Différence possible entre les deux sources : la distribution des états n'est pas la même sur instances faciles (entraînement) et difficiles (test). Si les fréquences diffèrent fortement, la source 2 est plus fidèle au comportement réel de `GA-QL-T` sur E1 ; les deux résultats sont rapportés.

### Modifications de code prévues

1. `rlga_kp/controllers.py` : nouvelle classe (≈ 30 lignes)
   ```python
   class PolicyFrequencyController(Controller):
       """Témoin : tire l'action selon des fréquences fixées par phase, sans observer l'état."""
       def __init__(self, freqs, name=None):          # freqs : tableau (3, 9) ou (9,)
           f = np.atleast_2d(np.asarray(freqs, float))
           self.freqs = f / f.sum(axis=1, keepdims=True)
           self.name = name or "AG + fréquences de la politique"
       def select(self, obs):
           ph = _bin(obs["progress"], PROG_THRESHOLDS) if len(self.freqs) == 3 else 0
           return int(self.rng.choice(N_ACTIONS, p=self.freqs[ph]))
   ```
   et, dans `make_controller`, les clés `GA-FREQ-P` et `GA-FREQ-G` (paramètre `freqs` ou chemin `freq_file`).
   Pour la source 2 (une distribution par instance), passer les fréquences par instance dans `ctrl_kw` n'est pas possible avec `run_campaign` tel quel (paramètres identiques pour toutes les instances) : prévoir un paramètre `freq_by_instance` (dictionnaire nom d'instance → matrice) lu dans `reset(inst, …)`.
2. `experiments/complements.py` : étape `f02-freq` (calcul des fréquences, source 1 et source 2), étape `f02` (campagnes).
3. `analysis.py` : libellés, couleurs, ordre ; figure de comparaison des fréquences (agent contre témoin) pour vérifier que le témoin reproduit bien les proportions.

### Tests unitaires prévus

- Les fréquences de chaque phase somment à 1 ; une fréquence nulle n'est jamais tirée.
- **Indépendance vis-à-vis de l'état** : avec la même graine, deux observations de même `progress` mais de diversité et stagnation différentes donnent la même suite d'actions.
- Sur 30 000 tirages, les proportions observées sont à moins de 1 point des fréquences demandées.
- Contrôle a posteriori dans la campagne : les fréquences réalisées par `GA-FREQ-P` sont proches de celles de `GA-QL-T` (sinon le témoin est mal calibré et l'analyse n'est pas interprétable).

### Campagnes et coût

E1 (prioritaire), puis E2 : `GA-FREQ-P` et `GA-FREQ-G` avec la source 1, puis `GA-FREQ-P` avec la source 2 : ≈ 3 × 8 min sur E1 et ≈ 3 × 5 min sur E2, soit **environ 40 min**. E3 : facultatif (le transfert y échoue déjà ; utile seulement si F-01 change la lecture de E3).

### Analyse prévue

- Comparaisons (Holm sur 3 par campagne) : `GA-QL-T` contre `GA-FREQ-P` (**comparaison principale**) ; `GA-FREQ-P` contre `GA-RAND` ; `GA-FREQ-P` contre `GA-FREQ-G`.
- Analyse par classe de E1 (UC, WC, SC, ISC, ASC, SS) : l'usage de l'état pourrait n'être utile que sur les classes corrélées, où la diversité s'effondre vite (§ 7.3).
- Si F-01 est faite : tableau commun `GA-RAND` / `GA-FREQ-G` / `GA-FREQ-P` / `GA-QL-F` / `GA-QL-T` / oracle, qui décompose le gain en « préférence globale », « phase », « état », « ajustement ».

### Critères de lecture fixés à l'avance

| Résultat E1 | Lecture |
|---|---|
| `GA-QL-T` significativement meilleur que `GA-FREQ-P` | l'observation de la diversité et de la stagnation a une utilité propre : argument central de la contribution renforcé |
| pas de différence significative (p Holm ≥ 0,05) et A₁₂ entre 0,44 et 0,56 | le gain s'explique par la préférence globale par phase ; la contribution se requalifie en « découverte automatique d'une configuration efficace » (déjà la lecture de QR5) ; H2 « gain propre de l'apprentissage » reste vraie, mais pas « gain propre de l'état » |
| `GA-FREQ-P` meilleur que `GA-QL-T` | l'état nuit (décisions bruitées dans des états peu visités) : résultat négatif à conserver et à relier aux 12 états jamais visités |
| `GA-FREQ-P` non meilleur que `GA-RAND` | la préférence globale seule n'explique pas le gain |

### Effets sur le mémoire et l'application (si exécutée)

§ 5.6 (tableau des méthodes comparées : nouvelle ligne), nouvelle sous-section du chapitre 7 « Origine du gain : préférence globale ou usage de l'état », § 8.2 (paragraphe sur l'origine du gain, déjà rédigé au conditionnel), § 8.5 (limite retirée ou requalifiée), éventuellement l'hypothèse H2 dans la synthèse du § 7.8 et la réponse à QR2 et QR5. Nomenclature (`nomenclature.xlsx`) : sigle du témoin si un sigle est introduit. Application : figure de la politique apprise éventuellement complétée par le témoin, `contenus.py` à synchroniser. Tâches : E-02, C5-06, C7-06, C8-04.

---

## F-03 · Comparaison à budget de temps égal (réponse à J4)

### Question

À **temps de calcul égal** (et non plus à nombre de générations égal), le classement des variantes génétiques change-t-il ? Le pilotage par un agent reste-t-il intéressant une fois son surcoût (11 à 15 % par rapport à l'AG standard) pris en compte ?

### Déjà fait (sans campagne, § 7.8 du mémoire)

Tableau des temps moyens par exécution (E1, E2, E3) et coût du pré-entraînement (Q_OOD : 36 s ; Q_ALL_phi : environ 70 s ; ≈ 0,07 s par exécution de E1). Limite : temps mesurés pendant des campagnes parallèles. La PLNE à budget égal (2 s) existe déjà pour E3 (E3-bis).

### Difficulté technique à résoudre avant toute campagne

L'état de l'agent contient la **progression** `progress = gen / n_generations`, et la décroissance de ε du QL en ligne dépend aussi de `n_generations`. Avec un arrêt au temps, le nombre de générations n'est pas connu à l'avance : il faut redéfinir ces deux quantités, sinon l'agent croirait rester « en début de recherche » ou s'arrêterait au milieu de sa politique.

Modification proposée de `rlga_kp/ga.py` (rétrocompatible, comportement inchangé par défaut) :

- `GAConfig.budget = "generations"` (défaut, comportement actuel) ou `"temps"` ;
- `GAConfig.time_budget` (secondes) et `GAConfig.max_generations` (plafond de sécurité, par exemple 5 000) ;
- en mode `"temps"` : `progress = min(1, temps processeur écoulé / time_budget)` dans `observation` ; boucle arrêtée dès que le temps écoulé dépasse le budget ; `reset` du contrôleur reçoit un nombre de générations **estimé** (étalonnage : nombre moyen de générations réalisées par l'AG standard dans le budget sur l'instance, mesuré sur 2 exécutions préalables) pour la décroissance de ε du QL en ligne ;
- mesure en **temps processeur du processus** (`time.process_time()`), moins sensible que le temps réel à la charge de la machine ;
- `curves.npz` : les courbes n'ont plus toutes la même longueur ; les enregistrer sur une **grille de temps** commune (par exemple 50 points entre 0 et le budget) au lieu de la grille des générations, dans un fichier distinct.

Le mode par défaut ne change pas : les 36 tests existants doivent passer à l'identique, et un test vérifie que `budget="generations"` donne exactement les mêmes valeurs qu'avant la modification.

### Budgets proposés

Budget = temps moyen de l'**AG standard** pour 200 générations dans la campagne d'origine, arrondi : **E1 : 4 s ; E2 : 5 s ; E3 : 2 s** (comparable à E3-bis). Variante de sensibilité facultative : budget double sur E1 (8 s).

### Méthodes

`GA`, `GA-RAND`, `GA-UCB`, `GA-QL`, `GA-QL-T`, oracle `GA-FIX-UX+BF3` (et `GA-QL-F`, `GA-FREQ-P` si F-01 et F-02 ont été exécutées avant). Le coût du pré-entraînement est **indiqué séparément** (non déduit du budget), avec son amortissement sur le nombre d'exécutions.

### Exécution et coût

Le temps réel ne peut plus être mesuré de façon fiable avec 7 processus concurrents. Deux options :

| Option | Principe | Durée estimée (6 méthodes) |
|---|---|---|
| (a) séquentielle | un seul processus de calcul, machine sans autre charge | E1 ≈ 3,6 h, E2 ≈ 2,6 h, E3 ≈ 2 h : **environ 8 à 9 h** (une nuit) |
| (b) parallèle limitée (**proposée**) | 4 processus fixés chacun sur un cœur physique (`taskset`), temps processeur ; contrôle de cohérence : 5 % des exécutions refaites en séquentiel, écart de nombre de générations réalisées < 5 % exigé | **environ 2 h 30** |

### Analyse prévue

Écart moyen à temps égal par campagne, tests appariés (Holm), A₁₂ ; nombre moyen de générations réalisées par méthode dans le budget ; comparaison du classement avec celui à générations égales (corrélation de rangs de Spearman). E3 : mise en regard avec E3-bis (PLNE à 2 s).

### Critères de lecture fixés à l'avance

| Résultat | Lecture |
|---|---|
| classement des variantes inchangé, `GA-QL-T` toujours meilleur que `GA` et `GA-RAND` en E1 | le surcoût du pilotage ne remet pas en cause le gain ; conclusion pratique renforcée |
| `GA` rattrape ou dépasse les variantes adaptatives à temps égal | le gain disparaît une fois le temps pris en compte : conclusion pratique à nuancer dans le résumé, la conclusion et le § 8.2 (résultat négatif conservé) |
| E3 : PLNE à 2 s toujours meilleure | confirmation de E3-bis, aucune modification des conclusions |

### Effets sur le mémoire (si exécutée)

Section « Temps de calcul et coût du pré-entraînement » (§ 7.8) complétée par le tableau à temps égal ; § 8.2 et § 8.5 ; éventuellement résumé, abstract et conclusion (réponse 4). Tâches : E-03 (complément), C7-07.

---

## Ordre conseillé et dépendances

1. **Garde-fou de reproductibilité** (§ 0.2), 5 minutes.
2. **F-01** (≈ 15 à 30 min de calcul, code minimal) : répond directement à J1.
3. **F-02** (≈ 1 h de travail de code et de tests, ≈ 40 min de calcul) : répond à J2 ; son interprétation est plus nette si F-01 est faite avant (décomposition complète du gain).
4. **F-03** (modification de `ga.py`, ≈ 2 h 30 de calcul en option b) : la plus coûteuse et la seule qui touche au cœur de l'algorithme ; à lancer en dernier, avec F-01 et F-02 incluses dans les méthodes si elles sont faites.
5. Après chaque campagne : `analysis.py complements`, mise à jour du mémoire (nouveaux tableaux et paragraphes seulement), de `contenus.py` si une interprétation de figure change, `HISTORIQUE.md`, journal, `TACHES_CORRECTIONS.md`, 36 tests (+ nouveaux tests), compilation (`./build.sh`, 0 Overfull, 0 renvoi non résolu).

## Décisions à prendre par l'auteur avant l'exécution

| Réf. | Question | Proposition |
|---|---|---|
| P-01 | Moment d'exécution : avant la soutenance (résultats dans la 1.0.4 du mémoire) ou après (perspectives, comme décidé le 23/11) ? | avant, si la date de soutenance le permet : F-01 et F-02 tiennent en une demi-journée |
| P-02 | F-01 : ε = 0,05 (`GA-QL-F`, principale) et ε = 0 (`GA-QL-F0`, descriptive) ? | oui, les deux |
| P-03 | F-02 : source principale des fréquences = instances d'entraînement ; sensibilité en laisser-une-instance-dehors ? | oui |
| P-04 | F-03 : option (b) parallèle limitée avec contrôle séquentiel, budgets 4 s / 5 s / 2 s ? | oui |
| P-05 | Présenter le plan à M. Josué avant exécution, pour fixer avec lui les critères de lecture ? | oui (renforce la validité des critères fixés à l'avance) |
