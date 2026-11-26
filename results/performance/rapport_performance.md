# Rapport de performance — 26/11/2026 22:00

Instances Pisinger SC, 1 exécution par variante d'AG, 100 générations, PLNE limitée à 10 s ; chaque méthode dans le processus encadré (mémoire ≤ 2048 Mo, un fil, nice 10).

|    n | méthode       |   durée réelle (s) |   durée estimée (s) |   mémoire max. (Mo) |
|-----:|:--------------|-------------------:|--------------------:|--------------------:|
|  200 | GREEDY        |               0.42 |                2    |                 193 |
|  200 | DP            |               0.45 |                2.04 |                 193 |
|  200 | MILP          |               0.77 |               12    |                 193 |
|  200 | GA            |               0.77 |                2.22 |                 193 |
|  200 | GA-RAND       |               0.75 |                2.22 |                 193 |
|  200 | GA-UCB        |               0.77 |                2.22 |                 193 |
|  200 | GA-QL         |               0.76 |                2.22 |                 193 |
|  200 | GA-QL-T       |               0.77 |                2.22 |                 193 |
|  200 | GA-FIX-UX+BF3 |               0.8  |                2.22 |                 193 |
|  200 | GA-QL-F       |               0.78 |                2.22 |                 193 |
|  200 | GA-FREQ-P     |               0.75 |                2.22 |                 193 |
| 1000 | GREEDY        |               0.48 |                2    |                 193 |
| 1000 | DP            |               1.36 |                3.02 |                 193 |
| 1000 | MILP          |              10.76 |               12    |                 205 |
| 1000 | GA            |               1.44 |                3.1  |                 205 |
| 1000 | GA-RAND       |               1.65 |                3.1  |                 205 |
| 1000 | GA-UCB        |               1.61 |                3.1  |                 205 |
| 1000 | GA-QL         |               1.64 |                3.1  |                 205 |
| 1000 | GA-QL-T       |               1.7  |                3.1  |                 205 |
| 1000 | GA-FIX-UX+BF3 |               1.67 |                3.1  |                 205 |
| 1000 | GA-QL-F       |               1.66 |                3.1  |                 205 |
| 1000 | GA-FREQ-P     |               1.7  |                3.1  |                 205 |
| 2000 | GREEDY        |               0.42 |                2    |                 205 |
| 2000 | DP            |               4.37 |                6.06 |                 234 |
| 2000 | MILP          |              10.72 |               12    |                 234 |
| 2000 | GA            |               2.28 |                4.2  |                 234 |
| 2000 | GA-RAND       |               2.46 |                4.2  |                 234 |
| 2000 | GA-UCB        |               3.16 |                4.2  |                 234 |
| 2000 | GA-QL         |               2.48 |                4.2  |                 234 |
| 2000 | GA-QL-T       |               2.64 |                4.2  |                 234 |
| 2000 | GA-FIX-UX+BF3 |               2.63 |                4.2  |                 234 |
| 2000 | GA-QL-F       |               2.63 |                4.2  |                 234 |
| 2000 | GA-FREQ-P     |               2.79 |                4.2  |                 234 |

La mémoire est le maximum observé sur l'ensemble des processus de calcul déjà terminés.
