# Lecture de F-03 : comparaison à temps de calcul égal

Critères appliqués : ceux du tableau « Critères de lecture » de `docs/PLAN_CAMPAGNES_FUTURES.md` (F-03), fixés avant toute exécution (commit `dc28357`), non modifiés. Chiffres : `ANALYSE.md`.
Protocole retenu : **exécution séquentielle**, un seul processus (cœur 2), temps processeur, 10 graines, 8 méthodes, mêmes instances que E1, E2, E3 ; budgets E1 4 s, E2 5 s, E3 2 s (pré-enregistrés). Les valeurs de l'exécution parallèle de E1 ont été **écartées** (contrôle de cohérence 24,0 % > 5 %, `../f03_parallele_non_valide/`). Contrôle de dérive de l'exécution séquentielle (5 % des exécutions refaites à la fin) : E1 1,81 %, E2 1,91 %, E3 2,17 % : **valide** (seuil 5 %).

## Réserve sur le budget

À ces budgets, l'AG standard réalise en moyenne 699 générations (E1), 920 (E2) et 691 (E3), contre 200 dans les campagnes d'origine : le « temps moyen » du plan (≈ 4 s) venait de campagnes lancées sous 7 processus concurrents. F-03 compare donc les méthodes à temps égal **avec un budget environ trois fois plus grand** que E1, E2 et E3 à générations égales. Les budgets pré-enregistrés n'ont pas été modifiés.

## E1 (campagne principale)

| Méthode | Écart à temps égal | Écart à générations égales | Générations réalisées |
|---|---|---|---|
| AG standard | 0,0375 % | 0,0382 % | 699 |
| opérateurs aléatoires | 0,0105 % | 0,0111 % | 606 |
| `GA-UCB` | 0,0106 % | 0,0109 % | 606 |
| `GA-QL` (en ligne) | 0,0099 % | 0,0111 % | 605 |
| `GA-QL-T` (pré-entraîné) | 0,0069 % | 0,0074 % | 598 |
| `GA-QL-F` (table figée) | 0,0060 % | 0,0072 % | 589 |
| `GA-FREQ-P` (témoin sans état) | 0,0097 % | 0,0104 % | 594 |
| oracle `GA-FIX-UX+BF3` | 0,0041 % | 0,0049 % | 553 |

| Comparaison (54 instances, Wilcoxon apparié, Holm sur 10) | p (Holm) | A₁₂ |
|---|---|---|
| `GA-QL-T` contre `GA` | < 0,0001 | 0,659 |
| `GA-QL-T` contre `GA-RAND` | 0,0007 | 0,527 |
| `GA-QL-T` contre `GA-UCB` | 0,0018 | 0,536 |
| `GA-QL-T` contre `GA-QL` | 0,0066 | 0,539 |
| `GA-QL-F` contre `GA-QL-T` | 0,18 | 0,494 |
| `GA-QL-F` contre `GA-RAND` | 0,0007 | 0,521 |
| `GA-FREQ-P` contre `GA-QL-T` | 0,0066 | 0,456 (le témoin est moins bon) |
| `GA-FREQ-P` contre `GA-RAND` | 0,18 | 0,487 |

**Lecture selon les critères** : ligne 1 du tableau des critères. Le classement des méthodes est inchangé (corrélation de Spearman avec le classement à générations égales ρ = 0,83 sur les six méthodes de base ; les seuls échanges concernent des méthodes presque à égalité : opérateurs aléatoires, UCB1, Q-learning en ligne), `GA-QL-T` reste meilleur que `GA` et que `GA-RAND`, et `GA` ne rattrape pas les variantes adaptatives bien qu'il réalise 17 % de générations de plus que `GA-QL-T`. **Le surcoût du pilotage ne remet pas en cause le gain.**
Réserves : l'écart avec `GA-RAND` reste faible en valeur (0,0036 point, A₁₂ 0,527) ; l'essentiel du gain sur l'AG standard est obtenu par la seule diversification des opérateurs. Les deux résultats précédents se retrouvent à temps égal : l'ajustement de la table n'apporte rien (F-01, 0,18) et le témoin sans état est moins bon que l'agent avec les fréquences de la source principale (F-02, 0,0066), ce qui ne tranche pas la question de la source des fréquences.

## E2 (lecture descriptive)

`GA-QL-F` 0,0130 %, `GA-FREQ-P` 0,0147 %, `GA-QL-T` 0,0158 %, `GA-QL` 0,0164 %, opérateurs aléatoires 0,0179 %, oracle 0,0196 %, `GA-UCB` 0,0207 %, `GA` 0,0314 %. `GA-QL-T` contre `GA` : p Holm 0,056 (non significatif, A₁₂ 0,593) ; contre `GA-RAND` : p Holm 0,98. Aucune variante adaptative ne se distingue du hasard : avantage déjà jugé incertain sur E2, **confirmé** ; seule l'avance sur l'AG standard demeure (opérateurs aléatoires contre `GA` : p Holm 0,029).

## E3 (sac à dos multidimensionnel)

Écart moyen à temps égal : oracle 0,1939 %, `GA-QL-F` 0,2275 %, `GA-RAND` 0,2299 %, `GA-UCB` 0,2335 %, `GA-QL-T` 0,2340 %, `GA-QL` 0,2383 %, `GA-FREQ-P` 0,2409 %, `GA` 0,3354 %. `GA-QL-T` contre `GA-RAND` : p Holm 1,0 (aucun gain propre du pré-entraînement) ; classement identique à celui à générations égales (ρ = 1,00).
**PLNE à 2 s (E3-bis), mêmes références** : écart moyen 0,1207 % ; elle est meilleure que `GA-QL-T` sur 39 instances sur 58 (la variante gagne sur 11, égalités 8) et meilleure que l'oracle sur 36. **Ligne 3 du tableau des critères : confirmation de E3-bis, aucune modification des conclusions** (le transfert reste non établi ; la PLNE reste meilleure).

## Surcoût du pilotage (nombre de générations réalisées dans le budget)

`GA-QL-T` réalise 14 % de générations de moins que `GA` en E1 (598 contre 699), 20 % en E2 (734 contre 920) et 10 % en E3 (619 contre 691) : ordre de grandeur de 11 à 15 % annoncé dans le § 7.8, plus élevé en E2. Le coût du pré-entraînement (Q_OOD : environ 36 s) est indiqué à part et non déduit du budget.

## Portée et réserves

- Budget absolu environ trois fois plus grand que dans E1 à E3 (voir plus haut) : la conclusion porte sur le temps égal **à ce budget**.
- Un seul processus, une seule machine ; temps processeur (la PLNE est mesurée en temps réel : comparaison approximative).
- Les écarts de E1 restent de l'ordre de 10⁻² % : effets de taille faible (A₁₂ proches de 0,5 pour les comparaisons entre variantes adaptatives).
