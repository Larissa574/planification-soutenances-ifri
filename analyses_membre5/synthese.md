# Synthèse automatique des résultats (membre 5)

Source : `analyses_membre4\resultats_valides.csv` — 180 exécutions, 180 valides.

## 1. Validité et statuts d'arrêt

| Méthode       | Taille   |   Exécutions |   Valides | Taux de validité   |   Arrêt FEASIBLE |   Arrêt TIMEOUT |   Autres statuts |
|:--------------|:---------|-------------:|----------:|:-------------------|-----------------:|----------------:|-----------------:|
| Glouton       | Petite   |           10 |        10 | 100 %              |               10 |               0 |                0 |
| Glouton       | Moyenne  |           10 |        10 | 100 %              |               10 |               0 |                0 |
| Glouton       | Grande   |           10 |        10 | 100 %              |               10 |               0 |                0 |
| Glouton       | Total    |           30 |        30 | 100 %              |               30 |               0 |                0 |
| Recuit simulé | Petite   |           50 |        50 | 100 %              |               49 |               1 |                0 |
| Recuit simulé | Moyenne  |           50 |        50 | 100 %              |               49 |               1 |                0 |
| Recuit simulé | Grande   |           50 |        50 | 100 %              |               46 |               4 |                0 |
| Recuit simulé | Total    |          150 |       150 | 100 %              |              144 |               6 |                0 |

## 2. Critères par taille (médiane [min ; max] sur les instances ; recuit = médiane des 5 graines)

| Taille   | Méthode       |   Instances | f1              | f2               | f3          | f4             | f5               |
|:---------|:--------------|------------:|:----------------|:-----------------|:------------|:---------------|:-----------------|
| Petite   | Glouton       |          10 | 54 [43 ; 67]    | 9 [0 ; 22]       | 4.5 [3 ; 8] | 12.5 [7 ; 18]  | 15.5 [10 ; 20]   |
| Petite   | Recuit simulé |          10 | 40 [36 ; 53]    | 0 [0 ; 2]        | 4.5 [2 ; 8] | 3.5 [0 ; 9]    | 6.5 [5 ; 10]     |
| Moyenne  | Glouton       |          10 | 146 [116 ; 169] | 41.5 [16 ; 79]   | 5 [3 ; 9]   | 44 [34 ; 54]   | 42.5 [34 ; 52]   |
| Moyenne  | Recuit simulé |          10 | 112 [91 ; 144]  | 0 [0 ; 2]        | 5 [2 ; 10]  | 13.5 [9 ; 24]  | 16 [11 ; 25]     |
| Grande   | Glouton       |          10 | 330 [284 ; 383] | 108.5 [48 ; 168] | 8 [6 ; 14]  | 111 [92 ; 135] | 103.5 [91 ; 127] |
| Grande   | Recuit simulé |          10 | 270 [233 ; 312] | 0.5 [0 ; 5]      | 8 [5 ; 14]  | 46.5 [37 ; 64] | 38 [31 ; 48]     |
| Toutes   | Glouton       |          30 | 146 [43 ; 383]  | 41.5 [0 ; 168]   | 6 [3 ; 14]  | 44 [7 ; 135]   | 42.5 [10 ; 127]  |
| Toutes   | Recuit simulé |          30 | 112 [36 ; 312]  | 0 [0 ; 5]        | 6 [2 ; 14]  | 13.5 [0 ; 64]  | 16 [5 ; 48]      |

## 3. Comparaison critère par critère avec la référence

Instances où les deux méthodes ont une solution valide : 30 / 30.

| Taille   | Critère               |   Instances comparées |   Recuit meilleur |   Égalité |   Recuit moins bon | Gain médian   | Gain min   | Gain max   |
|:---------|:----------------------|----------------------:|------------------:|----------:|-------------------:|:--------------|:-----------|:-----------|
| Petite   | f1 jours de présence  |                    10 |                10 |         0 |                  0 | +22 %         | +5 %       | +33 %      |
| Petite   | f2 créneaux d'attente |                    10 |                 9 |         1 |                  0 | +100 %        | +0 %       | +100 %     |
| Petite   | f3 écart de charge    |                    10 |                 3 |         5 |                  2 | +0 %          | -50 %      | +60 %      |
| Petite   | f4 ruptures encadrant |                    10 |                10 |         0 |                  0 | +74 %         | +50 %      | +100 %     |
| Petite   | f5 duos de jury       |                    10 |                10 |         0 |                  0 | +52 %         | +42 %      | +67 %      |
| Moyenne  | f1 jours de présence  |                    10 |                10 |         0 |                  0 | +22 %         | +11 %      | +31 %      |
| Moyenne  | f2 créneaux d'attente |                    10 |                10 |         0 |                  0 | +100 %        | +97 %      | +100 %     |
| Moyenne  | f3 écart de charge    |                    10 |                 3 |         4 |                  3 | +0 %          | -20 %      | +33 %      |
| Moyenne  | f4 ruptures encadrant |                    10 |                10 |         0 |                  0 | +69 %         | +56 %      | +75 %      |
| Moyenne  | f5 duos de jury       |                    10 |                10 |         0 |                  0 | +63 %         | +52 %      | +74 %      |
| Grande   | f1 jours de présence  |                    10 |                10 |         0 |                  0 | +18 %         | +12 %      | +21 %      |
| Grande   | f2 créneaux d'attente |                    10 |                10 |         0 |                  0 | +99 %         | +97 %      | +100 %     |
| Grande   | f3 écart de charge    |                    10 |                 2 |         5 |                  3 | +0 %          | -14 %      | +17 %      |
| Grande   | f4 ruptures encadrant |                    10 |                10 |         0 |                  0 | +57 %         | +51 %      | +60 %      |
| Grande   | f5 duos de jury       |                    10 |                10 |         0 |                  0 | +63 %         | +58 %      | +69 %      |
| Toutes   | f1 jours de présence  |                    30 |                30 |         0 |                  0 | +20 %         | +5 %       | +33 %      |
| Toutes   | f2 créneaux d'attente |                    30 |                29 |         1 |                  0 | +100 %        | +0 %       | +100 %     |
| Toutes   | f3 écart de charge    |                    30 |                 8 |        14 |                  8 | +0 %          | -50 %      | +60 %      |
| Toutes   | f4 ruptures encadrant |                    30 |                30 |         0 |                  0 | +66 %         | +50 %      | +100 %     |
| Toutes   | f5 duos de jury       |                    30 |                30 |         0 |                  0 | +62 %         | +42 %      | +74 %      |

Dominance de Pareto exécution par exécution : 102 des 150 exécutions du recuit dominent le glouton (aucun critère pire, au moins un meilleur) ; 0 sont dominées par lui.

## 4. Détail par instance (glouton → médiane du recuit)

| Instance   |   Séances | f1 glouton → recuit   | f2 glouton → recuit   | f3 glouton → recuit   | f4 glouton → recuit   | f5 glouton → recuit   |
|:-----------|----------:|:----------------------|:----------------------|:----------------------|:----------------------|:----------------------|
| small_01   |        23 | 48 → 42               | 5 → 0                 | 3 → 2                 | 8 → 2                 | 12 → 7                |
| small_02   |        25 | 47 → 38               | 3 → 0                 | 4 → 6                 | 7 → 0                 | 10 → 5                |
| small_03   |        26 | 43 → 36               | 10 → 0                | 5 → 5                 | 9 → 3                 | 13 → 5                |
| small_04   |        28 | 53 → 36               | 0 → 0                 | 4 → 4                 | 13 → 1                | 12 → 6                |
| small_05   |        29 | 55 → 37               | 4 → 0                 | 6 → 6                 | 8 → 0                 | 16 → 6                |
| small_06   |        33 | 49 → 41               | 8 → 0                 | 8 → 8                 | 12 → 4                | 15 → 5                |
| small_07   |        35 | 56 → 39               | 14 → 0                | 7 → 8                 | 15 → 4                | 18 → 7                |
| small_08   |        36 | 67 → 50               | 22 → 0                | 4 → 4                 | 16 → 4                | 18 → 9                |
| small_09   |        38 | 56 → 53               | 22 → 2                | 5 → 2                 | 18 → 9                | 18 → 10               |
| small_10   |        37 | 62 → 46               | 20 → 0                | 4 → 2                 | 17 → 5                | 20 → 9                |
| medium_01  |        77 | 116 → 91              | 34 → 0                | 5 → 5                 | 35 → 10               | 34 → 13               |
| medium_02  |        80 | 137 → 94              | 53 → 0                | 8 → 8                 | 36 → 9                | 41 → 13               |
| medium_03  |        82 | 129 → 97              | 30 → 0                | 9 → 10                | 41 → 12               | 42 → 11               |
| medium_04  |        85 | 134 → 103             | 25 → 0                | 4 → 4                 | 35 → 11               | 41 → 16               |
| medium_05  |        88 | 133 → 109             | 16 → 0                | 5 → 5                 | 34 → 9                | 43 → 16               |
| medium_06  |        98 | 156 → 115             | 35 → 0                | 6 → 7                 | 47 → 16               | 41 → 12               |
| medium_07  |       100 | 155 → 124             | 79 → 2                | 4 → 3                 | 49 → 20               | 47 → 21               |
| medium_08  |       103 | 169 → 120             | 53 → 0                | 5 → 6                 | 50 → 15               | 51 → 19               |
| medium_09  |       105 | 161 → 144             | 57 → 1                | 3 → 2                 | 54 → 24               | 52 → 25               |
| medium_10  |       107 | 165 → 131             | 48 → 0                | 5 → 4                 | 47 → 16               | 49 → 18               |
| large_01   |       192 | 284 → 242             | 137 → 2               | 7 → 8                 | 98 → 45               | 91 → 33               |
| large_02   |       198 | 296 → 233             | 95 → 1                | 11 → 12               | 92 → 40               | 94 → 35               |
| large_03   |       202 | 303 → 258             | 81 → 0                | 8 → 7                 | 101 → 42              | 99 → 31               |
| large_04   |       207 | 305 → 254             | 58 → 0                | 8 → 8                 | 98 → 39               | 98 → 41               |
| large_05   |       212 | 289 → 254             | 80 → 0                | 9 → 10                | 93 → 37               | 104 → 42              |
| large_06   |       234 | 369 → 300             | 48 → 0                | 8 → 8                 | 121 → 48              | 103 → 32              |
| large_07   |       239 | 355 → 282             | 168 → 5               | 14 → 14               | 135 → 64              | 111 → 37              |
| large_08   |       243 | 378 → 307             | 125 → 2               | 7 → 7                 | 132 → 61              | 113 → 48              |
| large_09   |       248 | 361 → 309             | 143 → 3               | 10 → 10               | 130 → 64              | 120 → 39              |
| large_10   |       252 | 383 → 312             | 122 → 0               | 6 → 5                 | 131 → 53              | 127 → 47              |

## 5. Dispersion entre les graines 0 à 4

| instance_id   |   timeouts |   f1_min |   f1_max |   f4_min |   f4_max |   f5_min |   f5_max |   domine_glouton |   domine_par_glouton |
|:--------------|-----------:|---------:|---------:|---------:|---------:|---------:|---------:|-----------------:|---------------------:|
| small_01      |          0 |       39 |       46 |        0 |        4 |        7 |        7 |                5 |                    0 |
| small_02      |          0 |       36 |       42 |        0 |        1 |        5 |        7 |                1 |                    0 |
| small_03      |          1 |       29 |       47 |        2 |        6 |        5 |        8 |                3 |                    0 |
| small_04      |          0 |       31 |       41 |        1 |        1 |        6 |        6 |                5 |                    0 |
| small_05      |          0 |       30 |       49 |        0 |        0 |        5 |        6 |                5 |                    0 |
| small_06      |          0 |       39 |       42 |        3 |        4 |        5 |        6 |                5 |                    0 |
| small_07      |          0 |       34 |       49 |        2 |        6 |        7 |        8 |                0 |                    0 |
| small_08      |          0 |       50 |       59 |        2 |        6 |        8 |        9 |                5 |                    0 |
| small_09      |          0 |       53 |       57 |        7 |       10 |        9 |       11 |                4 |                    0 |
| small_10      |          0 |       43 |       54 |        2 |        5 |        8 |       10 |                5 |                    0 |
| medium_01     |          0 |       88 |       96 |        6 |       12 |       11 |       15 |                5 |                    0 |
| medium_02     |          0 |       93 |       97 |        8 |       11 |       10 |       14 |                3 |                    0 |
| medium_03     |          0 |       90 |       99 |       11 |       12 |        9 |       12 |                0 |                    0 |
| medium_04     |          0 |       94 |      111 |       10 |       15 |       15 |       17 |                4 |                    0 |
| medium_05     |          0 |      100 |      120 |        6 |       13 |       15 |       18 |                5 |                    0 |
| medium_06     |          0 |      105 |      123 |       12 |       17 |       12 |       13 |                0 |                    0 |
| medium_07     |          0 |      117 |      135 |       16 |       24 |       17 |       22 |                5 |                    0 |
| medium_08     |          0 |      112 |      139 |       14 |       19 |       16 |       22 |                2 |                    0 |
| medium_09     |          0 |      138 |      150 |       24 |       25 |       24 |       31 |                5 |                    0 |
| medium_10     |          1 |      114 |      139 |       14 |       17 |       16 |       19 |                5 |                    0 |
| large_01      |          0 |      235 |      251 |       39 |       48 |       27 |       41 |                1 |                    0 |
| large_02      |          0 |      224 |      239 |       35 |       44 |       34 |       39 |                0 |                    0 |
| large_03      |          0 |      248 |      265 |       38 |       45 |       28 |       36 |                5 |                    0 |
| large_04      |          0 |      242 |      265 |       36 |       40 |       33 |       42 |                4 |                    0 |
| large_05      |          1 |      226 |      280 |       33 |       58 |       38 |       50 |                0 |                    0 |
| large_06      |          0 |      291 |      301 |       46 |       54 |       28 |       35 |                5 |                    0 |
| large_07      |          1 |      276 |      289 |       58 |       67 |       31 |       37 |                3 |                    0 |
| large_08      |          0 |      299 |      311 |       57 |       66 |       44 |       54 |                3 |                    0 |
| large_09      |          0 |      292 |      320 |       57 |       67 |       33 |       49 |                5 |                    0 |
| large_10      |          2 |      297 |      392 |       48 |      133 |       46 |      101 |                4 |                    0 |
