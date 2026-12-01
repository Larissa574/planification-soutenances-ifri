# Livrable Membre 5 — Résultats, analyse et conclusion (Lots L12, L13, L14)

Ce document contient la partie du rapport rédigée par le **membre 5** (environ 2 pages), puis les éléments
d'appui : deux plannings commentés, la notice pour régénérer les tableaux et les figures, et les outils utilisés.

Tous les chiffres viennent de la campagne officielle (`analyses_membre4/resultats_valides.csv`, 180 exécutions)
et sont recalculés par `analyse_resultats_membre5.py`. Les tableaux complets se trouvent dans
`analyses_membre5/synthese.md`.

---

## 1. Résultats

### 1.1 Validité : 180 exécutions valides sur 180

| Méthode | Exécutions | Valides | Arrêt normal | Arrêt TIMEOUT |
|:--|--:|--:|--:|--:|
| Glouton « le plus contraint d'abord » (déterministe) | 30 | 30 (100 %) | 30 | 0 |
| Recuit simulé (graines 0 à 4) | 150 | 150 (100 %) | 144 | 6 |

Les deux méthodes produisent une solution valide sur les 30 instances, y compris sur `large_03` et `large_09`,
que le document de cadrage jugeait risquées. La comparaison porte donc sur **30 instances sur 30**. Le glouton
est très rapide : environ 10 ms sur les grandes instances (temps mesurés en relançant le glouton, qui redonne
exactement les mêmes plannings que dans la campagne). Le recuit utilise tout son budget de 60 s, puisqu'il
s'arrête à 59,5 s pour garder une marge.

Les 6 exécutions en TIMEOUT ont tout de même rendu un planning **valide**. Le statut TIMEOUT veut seulement dire
que le temps mural total a dépassé 60 s (voir 2.3).

### 1.2 Valeurs des critères par taille

Pour le recuit, on résume d'abord les 5 graines d'une instance par leur médiane, puis on prend la médiane sur
les 10 instances de chaque taille. Les valeurs entre crochets sont le minimum et le maximum sur ces 10 instances.

| Taille | Méthode | f1 jours | f2 attente | f3 écart charge | f4 ruptures | f5 duos |
|:--|:--|:--|:--|:--|:--|:--|
| Petite | Glouton | 54 [43 ; 67] | 9 [0 ; 22] | 4,5 [3 ; 8] | 12,5 [7 ; 18] | 15,5 [10 ; 20] |
| Petite | Recuit | **40** [36 ; 53] | **0** [0 ; 2] | 4,5 [2 ; 8] | **3,5** [0 ; 9] | **6,5** [5 ; 10] |
| Moyenne | Glouton | 146 [116 ; 169] | 41,5 [16 ; 79] | 5 [3 ; 9] | 44 [34 ; 54] | 42,5 [34 ; 52] |
| Moyenne | Recuit | **112** [91 ; 144] | **0** [0 ; 2] | 5 [2 ; 10] | **13,5** [9 ; 24] | **16** [11 ; 25] |
| Grande | Glouton | 330 [284 ; 383] | 108,5 [48 ; 168] | 8 [6 ; 14] | 111 [92 ; 135] | 103,5 [91 ; 127] |
| Grande | Recuit | **270** [233 ; 312] | **0,5** [0 ; 5] | 8 [5 ; 14] | **46,5** [37 ; 64] | **38** [31 ; 48] |

### 1.3 Comparaison critère par critère avec la référence

| Critère | Recuit meilleur | Égalité | Recuit moins bon | Gain médian | Gain [min ; max] |
|:--|--:|--:|--:|--:|:--|
| f1 jours de présence | 30 | 0 | 0 | +20 % | [+5 % ; +33 %] |
| f2 créneaux d'attente | 29 | 1 | 0 | +100 % | [0 % ; +100 %] |
| f3 écart de charge | 8 | 14 | 8 | 0 % | [−50 % ; +60 %] |
| f4 ruptures encadrant | 30 | 0 | 0 | +66 % | [+50 % ; +100 %] |
| f5 duos de jury | 30 | 0 | 0 | +62 % | [+42 % ; +74 %] |

*Lecture : nombre d'instances (sur 30) où la médiane du recuit est inférieure, égale ou supérieure au glouton ;
gain = (glouton − recuit) / max(glouton, 1). L'égalité sur f2 correspond à `small_04`, où le glouton obtient
déjà 0.*

Si l'on regarde les exécutions une par une, **102 des 150 exécutions du recuit dominent le glouton au sens de
Pareto** : aucun critère n'est pire et au moins un est meilleur. **Aucune n'est dominée par lui.** Les 48 autres
sont des compromis, presque toujours parce que f3 est un peu plus élevé.

![Gain médian par critère et par taille](../analyses_membre5/fig1_gain_par_critere_et_taille.png)

![Recuit rapporté au glouton, 150 exécutions](../analyses_membre5/fig2_ratio_recuit_sur_glouton.png)

---

## 2. Analyse

### 2.1 Ce que le recuit améliore, et pourquoi

- **f2 (créneaux d'attente) disparaît presque complètement** : la médiane passe de 41,5 à 0. Le glouton place
  chaque séance au *premier* créneau compatible et ne regarde pas l'emploi du temps de la journée. Il laisse
  donc des trous chez les enseignants (jusqu'à 168 créneaux sur `large_07`). Les mouvements « déplacer » et
  « échanger » du recuit referment ces trous facilement.
- **f4 et f5 sont réduits d'environ deux tiers.** Le glouton choisit le premier duo compatible pour chaque
  étudiant, ce qui produit presque un duo différent par étudiant (f5 ≈ nombre d'étudiants). Le mouvement
  « changer de jury » permet au recuit de réutiliser un même duo et de regrouper les étudiants d'un même
  encadrant.
- **f1 baisse moins (−20 %).** Le nombre de jours de venue est limité par les disponibilités des enseignants
  (58 % à 79 % du temps) et par les plafonds journaliers. On ne peut pas concentrer toutes les séances d'un
  enseignant sur un seul jour.

### 2.2 Le compromis attendu sur f3

f3 (l'écart de charge entre enseignants) est le seul critère que le recuit n'améliore pas en médiane : il est
meilleur 8 fois, égal 14 fois et moins bon 8 fois. Sur les 150 exécutions, 46 ont un f3 plus élevé que le
glouton (jusqu'à +50 % sur une petite instance, soit quelques séances d'écart). C'est le conflit annoncé
dans le document de cadrage (section 4.4) : réutiliser les mêmes duos (f5) et regrouper les séances (f1, f2)
concentre le travail sur moins d'enseignants. Les données le confirment, puisque le rapport « recuit / glouton »
de f3 est corrélé négativement à celui de f5 (r = −0,34). **Plus le recuit réduit le nombre de duos, plus
l'écart de charge augmente.** Sur `large_01`, par exemple, le duo T052/T011 fait 8 pré-soutenances (voir
section 3). Les poids égaux (0,2 chacun) laissent donc f3 se dégrader un peu au profit des autres critères. Si
l'équité de charge est prioritaire, il faudrait augmenter son poids, et l'étude de Pareto (membre 4) montre les
compromis possibles.

### 2.3 Effet de la taille

En valeur absolue, tous les critères augmentent avec la taille de l'instance, et l'écart entre les méthodes
aussi (figure 3). En valeur relative, le gain se maintient : f5 progresse même (+52 % sur les petites, +63 %
sur les grandes), tandis que f1 et f4 reculent un peu (f1 : +22 % → +18 % ; f4 : +74 % → +57 %). Deux
explications sont possibles :

1. **Le budget fixe de 60 s** donne moins d'itérations par séance sur une instance de 250 séances que sur une
   de 25.
2. **Les petites instances laissent plus de liberté.** C'est sur elles que la dispersion entre graines est la
   plus forte (figure 4, par exemple S05 : f1 entre 0,55 et 0,89 fois la valeur du glouton). Sur les grandes,
   les 5 graines donnent des résultats très proches, sauf en cas de TIMEOUT.

![Effet de la taille](../analyses_membre5/fig3_effet_de_la_taille.png)

### 2.4 Échecs et anomalies : les 6 TIMEOUT

Aucune exécution n'a échoué. Les 6 TIMEOUT méritent pourtant une analyse, car **ce sont presque toujours les
moins bonnes graines de leur instance** :

- 4 sur 6 sont la pire des 5 graines (selon la moyenne des rapports f/glouton) ;
- 2 des 3 seules exécutions moins bonnes que le glouton sur f1 sont des TIMEOUT ;
- le cas le plus net est `large_10` avec la graine 0 : (392, 40, 6, 133, 101), à peine mieux que le glouton
  (383, 122, 6, 131, 127) et même moins bon sur f1 et f4.

Le recuit vérifie l'horloge toutes les 25 itérations et vise un arrêt à 59,5 s. Un dépassement de 60 s veut
donc dire que l'horloge murale a avancé alors que le programme ne calculait presque pas (machine chargée, mise
en veille, autre programme en parallèle). **Vérification : nous avons relancé `large_10` avec la graine 0 sur
une autre machine.** Le recuit s'arrête normalement à 59,5 s et obtient (265, 0, 5, 40, 43), en ligne avec les
graines 2 à 4 de la campagne. L'anomalie vient donc des conditions d'exécution et non de l'algorithme. Nous
conservons ces 6 exécutions dans les résultats, comme l'exige le protocole, mais elles sous-estiment
probablement la méthode.

![Stabilité entre graines](../analyses_membre5/fig4_stabilite_entre_graines.png)

### 2.5 Limites

- **« Amélioré » ne veut pas dire « optimal ».** Aucune des deux méthodes ne prouve l'optimalité. Les
  bornes inférieures sont inconnues, et seul CP-SAT (non lancé) aurait pu en fournir.
- **La reproductibilité du recuit est limitée à une machine donnée.** La graine fixe la suite des tirages,
  mais le nombre d'itérations dépend de la vitesse du processeur pendant les 60 s. Sur notre machine de
  vérification, `small_01` avec la graine 0 donne (36, 0, 2, 0, 7) au lieu de (46, 0, 2, 4, 7) dans la
  campagne. Il faudrait enregistrer le nombre d'itérations (déjà calculé dans `stats["essais"]`) dans le
  journal, et déclarer la machine de la campagne.
- **Le score pondéré est normalisé par le planning de départ** (option A). Les poids égaux ne sont donc pas
  « neutres » : un critère déjà presque nul au départ (f2 sur `small_04`) pèse de façon différente.
- Le fichier de campagne déposé ne contient pas les colonnes de temps (`total_seconds`, etc.). Les temps du
  glouton cités ici viennent d'une relance.

## 3. Conclusion

Sur les 30 instances, les deux méthodes trouvent toujours un planning valide. Partant de la solution du
glouton, le recuit simulé améliore quatre critères sur cinq sur **toutes** les instances : −20 % de jours de
présence, temps d'attente presque nul, environ deux tiers de ruptures et de duos en moins. **102 exécutions sur
150 dominent strictement le glouton, et aucune n'est dominée par lui.** Le prix à payer est une équité de
charge (f3) parfois dégradée, ce qui est le compromis attendu entre regroupement et répartition du travail. Les
seuls résultats décevants (6 TIMEOUT) s'expliquent par les conditions d'exécution, pas par la méthode. Plusieurs
pistes sont possibles : rejouer la campagne sur une machine dédiée en enregistrant le nombre d'itérations,
ajuster le poids de f3 selon la priorité voulue, et lancer CP-SAT pour obtenir des bornes et mesurer l'écart à
l'optimum.

---

## Annexe A — Deux plannings commentés (Lot L14)

Comme `visualiseur.html` ne figure pas dans le zip, les vues sont produites par `vues_planning_membre5.py`.
Il y a une ligne par enseignant et une colonne par créneau. Les pré-soutenances sont en bleu, les finales en
vert d'eau, les créneaux d'attente (f2) en jaune et les indisponibilités en gris. Le nombre en bout de ligne
donne la charge de chaque enseignant (f3).

> Les plannings du recuit montrés ici viennent d'une relance (graine 0, 60 s) faite pour produire les fichiers
> JSON, que le dépôt ne contient pas (`results/` est ignoré par git). Ils sont validés par `validator.py`, mais
> leurs valeurs diffèrent un peu de la campagne pour la raison expliquée en 2.5. Les plannings du glouton sont
> identiques à ceux de la campagne.

### A.1 `small_01` (12 étudiants, 23 séances, 17 enseignants)

| | f1 | f2 | f3 | f4 | f5 |
|:--|--:|--:|--:|--:|--:|
| Glouton | 48 | 5 | 3 | 8 | 12 |
| Recuit (graine 0) | 36 | 0 | 2 | 0 | 7 |

![Vue enseignants small_01](../analyses_membre5/plannings/small_01_vue_enseignants.png)

**Commentaire.** Le glouton place 10 des 12 pré-soutenances le jour 0, dans les trois premiers créneaux
(premier créneau compatible). Il étale ensuite les finales sur les jours 5 à 8. T017 attend 3 créneaux entre deux
finales le jour 6, et T002 et T012 attendent chacun 1 créneau le jour 5. Le recuit garde les séances de chaque
enseignant en blocs contigus : aucune attente, 2,1 jours de présence par enseignant au lieu de 2,8. Les finales
d'un même encadrant passent à la suite dans la même salle (vue salles ci-dessous : T012 en R02 aux créneaux 0
à 2 du jour 5, T003 en R01 aux créneaux 5 à 7 du jour 8), d'où f4 = 0. Ici, f3 s'améliore aussi : la charge va
de 2 à 4 séances au lieu de 2 à 5.

![Vue salles small_01](../analyses_membre5/plannings/small_01_vue_salles.png)

### A.2 `large_01` (100 étudiants, 192 séances, 59 enseignants)

| | f1 | f2 | f3 | f4 | f5 |
|:--|--:|--:|--:|--:|--:|
| Glouton | 284 | 137 | 7 | 98 | 91 |
| Recuit (graine 0) | 211 | 0 | 8 | 27 | 24 |

![Vue enseignants large_01](../analyses_membre5/plannings/large_01_vue_enseignants.png)

**Commentaire.** À grande échelle, le défaut du glouton se voit nettement : 89 des 100 pré-soutenances sont
tassées le jour 0, avec de longues plages d'attente en jaune (137 créneaux au total), et les jours 1 à 3 restent
presque vides. Le recuit garde lui aussi la plupart des pré-soutenances le jour 0 (73), ce qui ne coûte rien
puisqu'elles sont en ligne et peuvent avoir lieu en parallèle. En revanche, il les range en blocs contigus pour
chaque enseignant, ce qui supprime toute attente, et il resserre les finales. Avec 24 duos au lieu de 91, il fait siéger les mêmes paires plusieurs fois (T052/T011 :
8 pré-soutenances). Ce planning illustre le compromis de la section 2.2 : la charge va de 4 à 12 séances
(f3 = 8) contre 4 à 11 pour le glouton (f3 = 7).

---

## Annexe B — Reproduire les tableaux et les figures

```bash
pip install pandas matplotlib tabulate
python analyse_resultats_membre5.py            # lit results/resultats.csv s'il existe, sinon analyses_membre4/resultats_valides.csv
python vues_planning_membre5.py data/small_01.json results/greedy/small_01_seed0.json results/sa/small_01_seed0.json \
       --noms "Glouton" "Recuit simulé (graine 0)" --sortie analyses_membre5/plannings/small_01
```

Plannings utilisés en annexe A et relance de `large_10` : `analyses_membre5/plannings/solutions/` ; temps du glouton : `analyses_membre5/relance_glouton_avec_temps.csv`.

Fichiers produits dans `analyses_membre5/` : `tableau_validite.csv`, `tableau_criteres_par_taille.csv`,
`tableau_par_instance.csv`, `tableau_victoires.csv`, `tableau_graines.csv`, `synthese.md`, `fig1` à `fig4` et
`plannings/`.

## Annexe C — Outils et aides utilisés (pour le bilan collectif)

Python 3.13, pandas 3.0, matplotlib 3.11, tabulate 0.10. Validation par `validator.py` (fourni).
Assistant d'intelligence artificielle utilisé : Claude (Anthropic), pour l'aide à l'écriture des scripts
d'analyse et de visualisation et à la rédaction. Les chiffres ont été recalculés et vérifiés par les scripts
du dépôt.
