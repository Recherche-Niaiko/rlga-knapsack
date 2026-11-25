**Tests statistiques — exp0_pilot**

| comparaison                             | méthode   |   écart moyen cible (%) |   écart moyen autre (%) |   p (Wilcoxon) |   A12 moyen | V/E/D   |   n instances |   p Holm | significatif (α=0,05)   |
|:----------------------------------------|:----------|------------------------:|------------------------:|---------------:|------------:|:--------|--------------:|---------:|:------------------------|
| AG + QL (en ligne) vs AG standard       | GA        |                 0.01135 |                 0.06468 |        0.03125 |      0.8958 | 4/2/0   |             6 |  0.09375 | non                     |
| AG + QL (en ligne) vs AG op. aléatoires | GA-RAND   |                 0.01135 |                 0.01577 |        0.3125  |      0.5764 | 0/6/0   |             6 |  0.5     | non                     |
| AG + QL (en ligne) vs AG + UCB1         | GA-UCB    |                 0.01135 |                 0.0137  |        0.25    |      0.5648 | 0/6/0   |             6 |  0.5     | non                     |
