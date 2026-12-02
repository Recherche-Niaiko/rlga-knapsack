# Rapport de performance — 27/11/2026 23:47

Instances Pisinger SC, 1 exécution par variante d'AG, 100 générations, PLNE limitée à 10 s ; chaque méthode dans le processus encadré (mémoire ≤ 2048 Mo, un fil, nice 10).

|    n | méthode       |   durée réelle (s) |   durée estimée (s) |   mémoire max. (Mo) |
|-----:|:--------------|-------------------:|--------------------:|--------------------:|
|  200 | GREEDY        |               0.46 |                2    |                 193 |
|  200 | DP            |               0.49 |                2.04 |                 193 |
|  200 | MILP          |               1.15 |               12    |                 193 |
|  200 | GA            |               0.71 |                2.22 |                 193 |
|  200 | GA-RAND       |               0.79 |                2.22 |                 193 |
|  200 | GA-UCB        |               0.8  |                2.22 |                 193 |
|  200 | GA-QL         |               0.8  |                2.22 |                 193 |
|  200 | GA-QL-T       |               0.84 |                2.22 |                 193 |
|  200 | GA-FIX-UX+BF3 |               0.87 |                2.22 |                 193 |
|  200 | GA-QL-F       |               0.81 |                2.22 |                 193 |
|  200 | GA-FREQ-P     |               0.89 |                2.22 |                 193 |
| 1000 | GREEDY        |               0.43 |                2    |                 193 |
| 1000 | DP            |               1.22 |                3.02 |                 193 |
| 1000 | MILP          |              10.73 |               12    |                 193 |
| 1000 | GA            |               1.53 |                3.1  |                 193 |
| 1000 | GA-RAND       |               1.75 |                3.1  |                 193 |
| 1000 | GA-UCB        |               1.65 |                3.1  |                 193 |
| 1000 | GA-QL         |               1.71 |                3.1  |                 193 |
| 1000 | GA-QL-T       |               1.89 |                3.1  |                 193 |
| 1000 | GA-FIX-UX+BF3 |               1.83 |                3.1  |                 193 |
| 1000 | GA-QL-F       |               1.9  |                3.1  |                 193 |
| 1000 | GA-FREQ-P     |               1.77 |                3.1  |                 193 |
| 2000 | GREEDY        |               0.46 |                2    |                 193 |
| 2000 | DP            |               4.44 |                6.06 |                 235 |
| 2000 | MILP          |              10.78 |               12    |                 235 |
| 2000 | GA            |               2.58 |                4.2  |                 235 |
| 2000 | GA-RAND       |               2.58 |                4.2  |                 235 |
| 2000 | GA-UCB        |               2.73 |                4.2  |                 235 |
| 2000 | GA-QL         |               2.56 |                4.2  |                 235 |
| 2000 | GA-QL-T       |               2.76 |                4.2  |                 235 |
| 2000 | GA-FIX-UX+BF3 |               2.91 |                4.2  |                 235 |
| 2000 | GA-QL-F       |               2.96 |                4.2  |                 235 |
| 2000 | GA-FREQ-P     |               2.71 |                4.2  |                 235 |

La mémoire est le maximum observé sur l'ensemble des processus de calcul déjà terminés.
