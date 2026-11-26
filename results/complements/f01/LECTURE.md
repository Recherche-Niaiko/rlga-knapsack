# Lecture de F-01 : table Q figée pendant le test

Critères appliqués : ceux du tableau « Critères de lecture » de `docs/PLAN_CAMPAGNES_FUTURES.md`, fixés le 25/11/2026 (commit `dc28357`) avant toute exécution. Chiffres : `ANALYSE.md`. Campagnes : 1 080 exécutions (E1), 620 (E2), 1 160 (E3), mêmes instances et graines que E1, E2, E3 ; `GA-QL-T` et `GA-RAND` sont les résultats existants (reproduction vérifiée : 6 exécutions identiques).

## E1 (campagne principale)

| Comparaison (54 instances, Wilcoxon apparié, Holm sur 3) | Écart moyen | p (Holm) | A₁₂ |
|---|---|---|---|
| `GA-QL-F` (table figée, ε = 0,05) contre `GA-QL-T` | 0,0072 % contre 0,0074 % | 0,46 | 0,499 |
| `GA-QL-F` contre `GA-RAND` | 0,0072 % contre 0,0111 % | 0,0001 | 0,541 |
| `GA-QL-F0` (glouton) contre `GA-QL-F` | 0,0069 % contre 0,0072 % | 0,24 | 0,494 |

**Lecture selon les critères** : ligne 1 du tableau des critères (`GA-QL-F` non différent de `GA-QL-T` et meilleur que `GA-RAND`) : **le gain vient de la politique apprise hors ligne ; l'ajustement pendant l'exécution est négligeable.** Le choix glouton (ε = 0) fait aussi bien que ε = 0,05 (différence non significative).

## E2 (lecture descriptive)

`GA-QL-F` 0,0160 % contre `GA-QL-T` 0,0174 % (p Holm 0,35, non significatif) ; contre `GA-RAND` 0,0245 % : différence non significative après correction (p Holm 0,23, A₁₂ 0,546). Cohérent avec l'avantage déjà jugé incertain sur E2.

## E3 (sans changement des verdicts)

`GA-QL-F` 0,2480 % contre `GA-QL-T` 0,2601 % (p Holm 0,024 : la table figée fait légèrement mieux que la table ajustée) ; contre `GA-RAND` 0,2521 % : non significatif (p Holm 0,086). `GA-QL-F0` 0,2318 %. Le transfert vers le sac à dos multidimensionnel reste **non établi** (aucun gain face au témoin aléatoire) ; l'oracle (0,2159 %) garde l'avantage.

## Portée et réserves

- Les écarts sont de l'ordre de 10⁻³ point de pourcentage sur E1 : ils confirment la portée limitée du gain déjà signalée.
- Le résultat répond à J1 : la table n'a pas besoin d'être ajustée pendant le test ; la limite « protocole de transfert » est requalifiée (le gain est celui d'une politique figée, appliquée telle quelle).
- Sur E3, l'ajustement en cours d'exécution est même légèrement défavorable : résultat à rapporter tel quel.
