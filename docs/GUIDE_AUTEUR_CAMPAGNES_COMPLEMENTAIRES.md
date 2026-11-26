# Guide de l'auteur : campagnes complémentaires F-01, F-02 et F-03

**Document personnel, non destiné aux lecteurs ni aux visiteurs** : il sert à comprendre et maîtriser les trois campagnes, leurs chiffres et leurs limites. Les textes à publier (mémoire, application) sont regroupés dans la partie « À reporter dans le manuscrit » de chaque section.
Source des critères de lecture : `docs/PLAN_CAMPAGNES_FUTURES.md`, fixés avant toute exécution (commit `dc28357`) et jamais modifiés ensuite. Chiffres détaillés : `results/complements/f01/ANALYSE.md`, `f02/ANALYSE.md`, `f03/ANALYSE.md`. Notes de lecture : `LECTURE.md` dans chaque dossier.

## 0. Comment lire les chiffres

| Notion | Ce que cela veut dire |
|---|---|
| Écart moyen (%) | distance relative à la meilleure valeur connue (ou à l'optimum) ; plus petit = meilleur |
| Moyenne par instance | les 10 graines d'une instance sont d'abord moyennées : une instance = une observation (54 en E1, 31 en E2, 58 en E3) |
| Wilcoxon apparié | test sur ces 54 (31, 58) différences ; dit si la différence de rang est régulière |
| Correction de Holm | corrige les tests multiples : p « Holm » est la valeur à lire |
| A₁₂ | probabilité que la première méthode ait le plus petit écart ; 0,5 = aucune différence ; 0,545 est un effet **très faible** même si p est petit |
| Ordre de grandeur | sur E1 les écarts sont de l'ordre de 0,01 % : un « significatif » ne signifie pas « important » |

Règle d'honnêteté retenue : les critères de lecture sont ceux écrits avant les calculs ; on rapporte les résultats défavorables avec la même place que les favorables.

---

## 1. F-01 : la table Q est-elle utile ajustée en cours d'exécution ?

**Question (point J1 de M. Josué).** Le gain du « QL pré-entraîné » (`GA-QL-T`) vient-il de la table apprise hors ligne, ou de son ajustement pendant le test ?
**Protocole.** Même instances, mêmes 10 graines, mêmes budgets que E1, E2, E3. `GA-QL-F` : table de Q_OOD **figée** (aucune mise à jour), ε = 0,05 (principale). `GA-QL-F0` : même table figée, choix glouton (ε = 0, descriptive). Vérification préalable : 6 exécutions de `GA-QL-T` identiques aux anciens résultats (appariement possible) ; sommes de contrôle de tous les anciens résultats inchangées après les campagnes.
**Résultat clé (E1, 54 instances).**

| Méthode | Écart moyen | Lecture |
|---|---|---|
| AG standard | 0,0382 % | référence basse |
| opérateurs aléatoires | 0,0111 % | témoin sans état |
| `GA-QL-T` (table ajustée) | 0,0074 % | |
| `GA-QL-F` (table figée) | 0,0072 % | contre `GA-QL-T` : p Holm 0,46, A₁₂ 0,499 → **indiscernable** |
| `GA-QL-F0` (glouton) | 0,0069 % | contre `GA-QL-F` : p Holm 0,24 → indiscernable |

**Lecture.** Le gain vient de la politique apprise hors ligne ; l'ajustement en cours d'exécution est négligeable. `GA-QL-F` fait mieux que `GA-RAND` (p Holm 0,0001, mais A₁₂ 0,541 : effet faible).
**E2.** 0,0160 % (figée) contre 0,0174 % (ajustée), non significatif ; contre `GA-RAND` non significatif (p Holm 0,23).
**E3 (résultat négatif conservé).** 0,2480 % (figée) contre 0,2601 % (ajustée) : p Holm 0,024, la table figée fait **légèrement mieux** que l'ajustée (l'ajustement nuit un peu hors de la distribution d'entraînement) ; contre `GA-RAND` non significatif (p Holm 0,086) ; oracle 0,2159 %. **Le transfert vers le sac à dos multidimensionnel reste non établi.**
**Pièges de lecture.** Ne pas dire « la table figée est meilleure » sur E1 (indiscernable) ; ne pas conclure que le Q-learning en ligne est inutile ailleurs (la question porte sur ce protocole).

### À reporter dans le manuscrit (F-01)

| Où | Contenu |
|---|---|
| § 7 (résultats), nouvelle sous-section « Table figée pendant le test » après E1/E2/E3 ou dans § 7.8 | tableau E1 ci-dessus (3 comparaisons), phrases de lecture, E2 et E3 en deux phrases |
| § 8.2 (limites du transfert) | « le protocole de transfert est celui d'une politique figée appliquée telle quelle : l'ajustement n'apporte rien sur E1 et nuit légèrement sur E3 » |
| § 8.5 (limites) | requalifier la limite « protocole de transfert » (J1) |
| Résumé / abstract | une phrase : « le gain provient de la politique apprise hors ligne » |
| Annexes | tableaux complets (écarts par classe, 54 comparaisons) : `f01/ANALYSE.md` |
| Application | déjà : page Présentation (limites), scénario SF-7 |

---

## 2. F-02 : le gain vient-il de l'état observé ou d'une simple préférence d'opérateurs ?

**Question (point J2).** Un agent sans état qui reproduit les fréquences d'opérateurs de la politique apprise fait-il aussi bien ?
**Protocole.** `GA-FREQ-P` : tire les opérateurs selon les fréquences **par phase** de la politique (début, milieu, fin) sans observer l'état ; `GA-FREQ-G` : fréquences globales. **Deux sources de fréquences**, définies avant le calcul : (1) 12 instances d'entraînement de Q_OOD (aucune instance de test : pas de fuite) ; (2) sensibilité « laisser-une-instance-dehors » calquée sur E1.
**Résultat clé (E1).**

| Comparaison | Écart moyen | p Holm | A₁₂ |
|---|---|---|---|
| `GA-QL-T` contre `GA-FREQ-P` (source 1) | 0,0074 % contre 0,0104 % | 0,0034 | 0,545 |
| `GA-FREQ-P` (source 1) contre `GA-RAND` | 0,0104 % contre 0,0111 % | 0,15 | 0,502 |
| `GA-QL-T` contre `GA-FREQ-P-LOO` (source 2) | 0,0074 % contre 0,0076 % | 0,24 (non corrigé) | 0,505 |

**Lecture : les deux sources ne conduisent pas à la même conclusion.** Source 1 : l'observation de l'état a une utilité propre (le témoin ne bat pas le hasard). Source 2 : le gain s'explique par la préférence globale par phase. Les critères écrits à l'avance ne départagent pas les sources ; **aucune n'est choisie après coup** ; la calibration des fréquences (écart absolu moyen par cellule : 0,066 pour la source 1, 0,053 pour la source 2) n'avait pas de seuil numérique.
**Formulation prudente à retenir** : « l'avantage de l'observation de l'état sur la préférence globale par phase n'est établi que lorsque les fréquences du témoin proviennent des instances d'entraînement ; il disparaît lorsqu'elles sont calquées sur la distribution de test ».
**Décomposition du gain (E1).** AG standard 0,0382 % → hasard 0,0111 % (la plus grande partie, par la seule diversification des opérateurs) → politique 0,0074 % (le reste, dû à la préférence pour le croisement uniforme).
**E2.** aucune distinction (p Holm 0,98).
**À discuter avec M. Josué** : laquelle des deux sources est la plus défendable ; si une campagne E3 de F-02 (facultative, non lancée) est utile.

### À reporter dans le manuscrit (F-02)

| Où | Contenu |
|---|---|
| § 7 (résultats) | sous-section « Origine du gain » : tableau E1, les deux sources, décomposition du gain |
| § 8.5 (limites) | « l'origine du gain dépend de la source des fréquences : résultat à nuancer » |
| § 8.2 | une phrase sur la préférence par phase |
| Résumé / conclusion | ne pas affirmer que « l'état est indispensable » : dire que l'avantage du pilotage par l'état est conditionnel |
| Application | déjà : page Présentation (ligne « Origine du gain »), scénario SF-7 |

---

## 3. F-03 : le classement change-t-il à temps de calcul égal ?

**Question (point J4).** Le pilotage coûte 11 à 15 % de temps en plus : le gain subsiste-t-il quand toutes les méthodes ont le **même temps processeur** ?
**Protocole.** `rlga_kp/ga.py` : mode `budget="temps"` (arrêt au temps processeur ; progression observée = temps écoulé / budget ; décroissance de ε fondée sur un nombre de générations estimé par étalonnage sur 2 exécutions de l'AG standard). 8 méthodes (`GA`, `GA-RAND`, `GA-UCB`, `GA-QL`, `GA-QL-T`, oracle `GA-FIX-UX+BF3`, `GA-QL-F`, `GA-FREQ-P`), 10 graines, budgets E1 4 s, E2 5 s, E3 2 s.

**Ce qui s'est passé avant les résultats (à connaître) :**
1. *Exécution parallèle invalidée.* Quatre processus fixés sur quatre cœurs : le contrôle de cohérence échoue (24,0 % de différence sur le nombre de générations, seuil 5 % ; les exécutions seules font 1,38 fois plus de générations). Test de contention : 2 processus font −26 % de générations, 3 processus −44 %, 4 processus −72 % : cache L3 partagé, fréquence turbo et gestion thermique du portable que le temps processeur ne corrige pas. Valeurs non retenues, conservées dans `results/complements/f03_parallele_non_valide/`.
2. *Exécution séquentielle retenue* (option (a) du plan) : un seul processus sur un cœur, méthodes entrelacées dans le temps (la dérive éventuelle touche toutes les méthodes de la même façon), contrôle de dérive sur 5 % des exécutions refaites à la fin (seuil 5 %), durée environ 11 h.
3. *Le budget de 4 s n'est pas « 200 générations ».* À 4 s, l'AG standard réalise en moyenne 590 générations en E1 (205 à 1 332 selon l'instance), parce que le « 4 s » du plan venait d'une campagne sous 7 processus concurrents. F-03 est donc une comparaison à temps égal **à un budget environ trois fois plus grand** que E1. Les budgets pré-enregistrés n'ont pas été modifiés.

**Critères de lecture (écrits avant le calcul).**

| Résultat | Lecture |
|---|---|
| classement inchangé, `GA-QL-T` toujours meilleur que `GA` et `GA-RAND` en E1 | le surcoût du pilotage ne remet pas en cause le gain |
| `GA` rattrape ou dépasse les variantes adaptatives | le gain disparaît à temps égal : conclusion pratique à nuancer partout (résumé, conclusion, § 8.2, § 8.5) |
| E3 : PLNE à 2 s toujours meilleure | confirmation de E3-bis |

**Contrôle de validité (séquentiel).** Dérive entre première exécution et répétition de 5 % des exécutions : E1 1,81 %, E2 1,91 %, E3 2,17 % (seuil 5 %) : **valide**.

**Résultats clés (E1, 54 instances, temps égal 4 s).**

| Méthode | Écart à temps égal | Écart à générations égales | Générations réalisées |
|---|---|---|---|
| AG standard | 0,0375 % | 0,0382 % | 699 |
| opérateurs aléatoires | 0,0105 % | 0,0111 % | 606 |
| `GA-QL` (en ligne) | 0,0099 % | 0,0111 % | 605 |
| `GA-QL-T` | 0,0069 % | 0,0074 % | 598 |
| `GA-QL-F` | 0,0060 % | 0,0072 % | 589 |
| oracle | 0,0041 % | 0,0049 % | 553 |

- `GA-QL-T` contre `GA` : p Holm < 0,0001 (A₁₂ 0,659) ; contre `GA-RAND` : p Holm 0,0007 (A₁₂ 0,527, effet faible).
- Classement inchangé (Spearman ρ = 0,83) ; `GA` fait 17 % de générations de plus que `GA-QL-T` sans rattraper.
- **Lecture : ligne 1 des critères, le surcoût du pilotage ne remet pas en cause le gain** (conclusion pratique renforcée, à énoncer avec la réserve de la taille d'effet).
- F-01 et F-02 retrouvés à temps égal : `GA-QL-F` indiscernable de `GA-QL-T` (p Holm 0,18) ; `GA-FREQ-P` moins bon que `GA-QL-T` (p Holm 0,0066, source 1) sans différence avec le hasard.
- **E2** : aucune variante adaptative ne se distingue du hasard ; `GA-QL-T` contre `GA` : p Holm 0,056 (non significatif).
- **E3** : classement identique (ρ = 1,00) ; `GA-QL-T` contre `GA-RAND` p Holm 1,0 ; **la PLNE à 2 s (0,1207 %) reste meilleure** que `GA-QL-T` (39 instances sur 58) et que l'oracle (36) : ligne 3 des critères, E3-bis confirmé.
- **Surcoût** : `GA-QL-T` réalise 14 % (E1), 20 % (E2), 10 % (E3) de générations de moins que `GA`.
- **Réserve à ne pas oublier** : budget ≈ trois fois plus grand qu'à 200 générations (699 générations de l'AG standard en E1). Détail et tableaux : `f03/LECTURE.md` et `f03/ANALYSE.md`.
- Pièges de lecture : ne pas dire « le pilotage bat le hasard de beaucoup » (0,0036 point) ; ne pas comparer les écarts à temps égal et à générations égales comme si le budget était le même.

### À reporter dans le manuscrit (F-03) : plan

| Où | Contenu |
|---|---|
| § 7.8 « Temps de calcul et coût du pré-entraînement » (déjà présent dans le chapitre 7) | tableau « écart à temps égal / écart à générations égales / générations réalisées » par méthode ; mention du protocole séquentiel et du budget (590 générations en moyenne) |
| § 7.8 ou annexe | trace de l'exécution parallèle invalidée (contrôle 24 % > 5 %) : résultat méthodologique conservé |
| § 8.2, § 8.5 | lecture selon le tableau des critères ; limite « budget absolu plus grand que E1 » |
| Résumé, abstract, conclusion | seulement si la conclusion pratique change |
| Application | ligne « Temps de calcul égal » de la page Présentation (actuellement « perspective ») à remplacer par le verdict |

---

## 4. Index des fichiers

| Fichier | Contenu |
|---|---|
| `results/complements/f01/` | `runs.csv`, `runs_gap.csv`, `ANALYSE.md`, `LECTURE.md`, `comparaisons_*.csv` |
| `results/complements/f02/` | idem + `frequences_entrainement.json`, `frequences_e1_loo.json` |
| `results/complements/f03/` | `runs.csv`, `runs_gap.csv`, `calibration.csv`, `controle_derive.csv`, `curves_temps.npz`, `MANIFESTE.json`, `ANALYSE.md`, `LECTURE.md` (après exécution) |
| `results/complements/f03_parallele_non_valide/` | trace de l'exécution parallèle invalidée |
| `results/complements/SOMMES_INITIALES.txt` | sommes de contrôle des anciens résultats (vérification : `sha256sum -c`) |
| `experiments/complements.py`, `analyse_complements.py` | F-01 et F-02 |
| `experiments/f03_temps_egal.py`, `analyse_f03.py` | F-03 (`--sequentiel`, `--essai-seq`) |
| `tests/test_complements.py`, `test_budget_temps.py` | 12 + 8 tests |
