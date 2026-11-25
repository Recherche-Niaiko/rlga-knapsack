# Rapport de performance — 19/11/2026 11:40

Instances Pisinger SC, 1 exécution par variante d'AG, 100 générations, PLNE limitée à 10 s ; chaque méthode dans le processus encadré (mémoire ≤ 2048 Mo, un fil, nice 10).

|    n | méthode       |   durée réelle (s) |   durée estimée (s) |   mémoire max. (Mo) |
|-----:|:--------------|-------------------:|--------------------:|--------------------:|
|  200 | GREEDY        |               0.43 |                2    |                 198 |
|  200 | DP            |               0.47 |                2.04 |                 198 |
|  200 | MILP          |               0.8  |               12    |                 198 |
|  200 | GA            |               0.71 |                2.22 |                 198 |
|  200 | GA-RAND       |               0.77 |                2.22 |                 198 |
|  200 | GA-UCB        |               0.78 |                2.22 |                 198 |
|  200 | GA-QL         |               0.86 |                2.22 |                 198 |
|  200 | GA-QL-T       |               0.79 |                2.22 |                 198 |
|  200 | GA-FIX-UX+BF3 |               0.81 |                2.22 |                 198 |
| 1000 | GREEDY        |               0.43 |                2    |                 198 |
| 1000 | DP            |               1.18 |                3.02 |                 198 |
| 1000 | MILP          |              10.74 |               12    |                 200 |
| 1000 | GA            |               1.46 |                3.1  |                 200 |
| 1000 | GA-RAND       |               1.7  |                3.1  |                 200 |
| 1000 | GA-UCB        |               1.67 |                3.1  |                 200 |
| 1000 | GA-QL         |               1.67 |                3.1  |                 200 |
| 1000 | GA-QL-T       |               1.78 |                3.1  |                 200 |
| 1000 | GA-FIX-UX+BF3 |               1.81 |                3.1  |                 200 |
| 2000 | GREEDY        |               0.43 |                2    |                 200 |
| 2000 | DP            |               4.44 |                6.06 |                 234 |
| 2000 | MILP          |              10.84 |               12    |                 234 |
| 2000 | GA            |               2.49 |                4.2  |                 234 |
| 2000 | GA-RAND       |               2.53 |                4.2  |                 234 |
| 2000 | GA-UCB        |               2.61 |                4.2  |                 234 |
| 2000 | GA-QL         |               2.43 |                4.2  |                 234 |
| 2000 | GA-QL-T       |               2.76 |                4.2  |                 234 |
| 2000 | GA-FIX-UX+BF3 |               2.8  |                4.2  |                 234 |

La mémoire est le maximum observé sur l'ensemble des processus de calcul déjà terminés.
