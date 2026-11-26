# Lecture de F-02 : témoin « fréquences de la politique »

Critères appliqués : ceux du plan (`docs/PLAN_CAMPAGNES_FUTURES.md`), fixés le 25/11/2026 (commit `dc28357`). Chiffres : `ANALYSE.md`. Source principale des fréquences : 12 instances d'entraînement de Q_OOD (aucune instance de test) ; sensibilité : E1 en laisser-une-instance-dehors.

## E1

| Comparaison (54 instances, Holm sur 3) | Écart moyen | p (Holm) | A₁₂ |
|---|---|---|---|
| `GA-QL-T` contre `GA-FREQ-P` (source : entraînement) | 0,0074 % contre 0,0104 % | 0,0034 | 0,545 |
| `GA-FREQ-P` contre `GA-RAND` | 0,0104 % contre 0,0111 % | 0,15 | 0,502 |
| `GA-FREQ-P` contre `GA-FREQ-G` | 0,0104 % contre 0,0100 % | 0,41 | 0,486 |
| Sensibilité : `GA-QL-T` contre `GA-FREQ-P-LOO` (source : E1, laisser-une-instance-dehors), p non corrigé | 0,0074 % contre 0,0076 % | 0,24 | 0,505 |

**Lecture selon les critères** :
- avec les fréquences de la source principale, `GA-QL-T` est significativement meilleur que le témoin (ligne 1 : l'observation de l'état a une utilité propre) ; le témoin n'est pas meilleur que le hasard (ligne 4 : la préférence globale seule n'explique pas le gain) ;
- avec les fréquences calquées sur E1 (laisser-une-instance-dehors), `GA-FREQ-P-LOO` n'est pas significativement différent de `GA-QL-T` et A₁₂ est dans l'intervalle 0,44 à 0,56 (ligne 2 : le gain s'explique par la préférence globale par phase).

**Les deux sources ne conduisent donc pas à la même conclusion.** Les critères pré-enregistrés ne départagent pas les sources ; je ne choisis pas a posteriori celle qui arrange. Éléments à discuter avec M. Josué :
- la source principale a été fixée pour éviter la fuite d'information, mais ses fréquences s'écartent de celles de `GA-QL-T` sur E1 (écart absolu moyen par cellule 0,066, maximum 0,118) : le témoin est moins bien calibré que la variante laisser-une-instance-dehors (0,053, maximum 0,083) ;
- le critère de calibration du plan n'a pas de seuil numérique ; aucun seuil n'est fixé après coup ;
- la variante laisser-une-instance-dehors utilise des fréquences d'autres instances de test (sans l'instance évaluée) : pas de fuite directe, mais la distribution est celle de E1.
Lecture prudente : l'avantage de l'usage de l'état sur la préférence globale par phase est **établi seulement lorsque les fréquences du témoin viennent d'instances faciles d'entraînement** ; il **disparaît** (non significatif) lorsque ces fréquences sont calquées sur la distribution de test.

## E2

`GA-QL-T` 0,0174 % contre `GA-FREQ-P` 0,0197 % : non significatif (p Holm 0,98) ; `GA-FREQ-P` contre `GA-RAND` : non significatif (p Holm 0,69) ; `GA-FREQ-G` 0,0173 % (égal à `GA-QL-T`). Aucune distinction possible sur E2.

## Décomposition du gain sur E1 (écart moyen)

AG standard 0,0382 % ; opérateurs aléatoires 0,0111 % ; fréquences globales 0,0100 % ; fréquences par phase 0,0104 % (0,0076 % avec les fréquences calquées sur E1) ; table figée 0,0072 % ; QL pré-entraîné 0,0074 % ; oracle 0,0049 %.
La plus grande partie du gain sur l'AG standard (0,0382 → 0,0111 %) vient de la seule diversification des opérateurs ; le reste (0,0111 → 0,0074 %) est obtenu par une politique préférant le croisement uniforme, dont l'origine (préférence globale ou état) dépend de la source des fréquences.
