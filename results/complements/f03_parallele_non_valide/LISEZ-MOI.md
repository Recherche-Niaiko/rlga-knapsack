# Résultats parallèles de F-03 (E1) : NON VALIDÉS

Exécution du 25/11/2026 (13 h 35 à 15 h 04) : 4 processus fixés sur les cœurs physiques 0 à 3, budget de 4 s de temps processeur.
Le contrôle séquentiel exigé par le plan (différence relative moyenne du nombre de générations réalisées < 5 %) **échoue** :
24,0 % sur 216 exécutions (les exécutions seules réalisent en moyenne 1,38 fois plus de générations ; de 0,95 à 2,51 selon l'exécution, et de 1,28 à 1,45 selon la méthode).
Conformément au critère pré-enregistré, ces valeurs ne sont **pas retenues** pour conclure. Elles sont conservées à titre de trace.
Mesure complémentaire (test de contention, 2 s) : 2 processus simultanés réalisent déjà 26 % de générations en moins, 3 processus 44 %, 4 processus 72 % :
la contention (cache L3 partagé, fréquence turbo, gestion thermique du portable) n'est pas corrigée par le temps processeur.
E2 et E3 n'ont pas été lancées dans cette configuration. Suite : exécution séquentielle (option (a) du plan).
