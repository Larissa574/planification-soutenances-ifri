# Livrable Membre 2 — Formulation du modèle, Table de correspondance et Méthode de référence (Lots L4, L5, L6)

Ce document regroupe la partie du rapport final rédigée par le **Membre 2** (environ 2 pages) ainsi que la **table de correspondance complète (Lot L4)** reliant les règles métier du cahier des charges, la formulation mathématique, l'implémentation dans `src/greedy.py` / `src/evaluator.py` et les tests unitaires.

---

## 1. Formulation mathématique du problème (Lot L4)

### 1.1 Ensembles et paramètres de l'instance
Soit une instance définie sur un horizon de $D$ jours $\{0, \dots, D-1\}$ découpés chacun en $S$ créneaux $\{0, \dots, S-1\}$ :
- $\mathcal{E}$ : ensemble des étudiants. On partitionne $\mathcal{E} = \mathcal{E}_{\text{fin}} \cup \mathcal{E}_{\text{non}}$ selon le booléen fourni `eligible_final` ($\mathcal{E}_{\text{fin}}$ : admissibles en finale ; $\mathcal{E}_{\text{non}}$ : non-admissibles).
- $\mathcal{T}$ : ensemble des enseignants. Chaque enseignant $t \in \mathcal{T}$ possède :
  - un ensemble de domaines scientifiques couverts $\text{Dom}(t)$,
  - un ensemble de rôles habilités $\text{Roles}(t) \subseteq \{\text{president}, \text{examiner}\}$,
  - un plafond journalier de séances $C^{\text{ens}}_t \ge 1$,
  - un ensemble de couples $(\text{jour}, \text{créneau})$ disponibles $A^{\text{ens}}_t \subseteq \{0,\dots,D-1\} \times \{0,\dots,S-1\}$.
- $\mathcal{R}$ : ensemble des salles physiques (utilisées uniquement en finale). Chaque salle $r \in \mathcal{R}$ a un plafond journalier $C^{\text{salle}}_r \ge 1$ et un ensemble de créneaux disponibles $A^{\text{salle}}_r$.
- Pour chaque étudiant $i \in \mathcal{E}$, les données fixent :
  - son domaine scientifique $\delta_i$,
  - son encadrant $\sigma_i \in \mathcal{T}$ (qui agit obligatoirement comme rapporteur lors de la finale si $i \in \mathcal{E}_{\text{fin}}$),
  - ses créneaux de disponibilité $A^{\text{etu}}_i$.
- Deux périodes communes non vides et disjointes :
  - $D_{\text{pre}} \subset \{0,\dots,D-1\}$ : jours autorisés pour les pré-soutenances,
  - $D_{\text{fin}} \subset \{0,\dots,D-1\}$ : jours autorisés pour les finales, avec $\max(D_{\text{pre}}) < \min(D_{\text{fin}})$.

### 1.2 Variables de décision et réduction combinatoire
Au lieu de définir des variables binaires à 6 indices $x_{i,\phi,d,s,r,p,e}$ (ce qui engendrerait plus de $10^8$ combinaisons sur les grandes instances), nous représentons directement les décisions par étudiant $i \in \mathcal{E}$, en intégrant dès la structure des variables la **continuité du jury** entre les deux phases :
1. **Choix du binôme de jury commun aux deux phases** :
   - $p_i \in \mathcal{P}_i$ : président du jury de l'étudiant $i$,
   - $e_i \in \mathcal{X}_i$ : examinateur du jury de l'étudiant $i$.
2. **Calendrier de la pré-soutenance** (pour tout $i \in \mathcal{E}$, en ligne sans salle : $r^{\text{pre}}_i = \text{null}$) :
   - $(d^{\text{pre}}_i, s^{\text{pre}}_i) \in A^{\text{pre}}_i = \{(d, s) \in A^{\text{etu}}_i \mid d \in D_{\text{pre}}\}$.
3. **Calendrier et salle de la soutenance finale** (uniquement pour $i \in \mathcal{E}_{\text{fin}}$) :
   - $(d^{\text{fin}}_i, s^{\text{fin}}_i) \in A^{\text{fin}}_i = \{(d, s) \in A^{\text{etu}}_i \cap A^{\text{ens}}_{\sigma_i} \mid d \in D_{\text{fin}}\}$,
   - $r^{\text{fin}}_i \in \mathcal{R}$.

**Réduction a priori des domaines de jurys ($\mathcal{P}_i$ et $\mathcal{X}_i$)** :
- Pour un étudiant non-admissible ($i \in \mathcal{E}_{\text{non}}$) :
  $$\mathcal{P}_i = \{t \in \mathcal{T} \mid \text{president} \in \text{Roles}(t)\}, \qquad \mathcal{X}_i = \{t \in \mathcal{T} \mid \text{examiner} \in \text{Roles}(t) \land \delta_i \in \text{Dom}(t)\}$$
- Pour un étudiant admissible ($i \in \mathcal{E}_{\text{fin}}$), l'encadrant $\sigma_i$ siège en finale comme rapporteur. Par distinction des trois membres en finale et continuité du binôme entre les deux phases, $\sigma_i$ est exclu dès la pré-soutenance :
  $$\mathcal{P}_i = \{t \in \mathcal{T} \setminus \{\sigma_i\} \mid \text{president} \in \text{Roles}(t)\}, \qquad \mathcal{X}_i = \{t \in \mathcal{T} \setminus \{\sigma_i\} \mid \text{examiner} \in \text{Roles}(t) \land \delta_i \in \text{Dom}(t)\}$$

### 1.3 Contraintes impératives (Faisabilité)
Soit $M(i, \phi)$ l'ensemble des enseignants participant à la séance de l'étudiant $i$ à la phase $\phi$ :
$$M(i, \text{pre}) = \{p_i, e_i\}, \qquad M(i, \text{fin}) = \{p_i, e_i, \sigma_i\} \text{ pour } i \in \mathcal{E}_{\text{fin}}$$

1. **Couverture exacte** : chaque $i \in \mathcal{E}$ reçoit exactement un couple $(d^{\text{pre}}_i, s^{\text{pre}}_i)$ ; chaque $i \in \mathcal{E}_{\text{fin}}$ reçoit exactement un triplet $(d^{\text{fin}}_i, s^{\text{fin}}_i, r^{\text{fin}}_i)$ et aucun $i \in \mathcal{E}_{\text{non}}$ n'a de finale.
2. **Habilitations, domaine et distinction des membres** :
   $$\forall i \in \mathcal{E},\quad p_i \in \mathcal{P}_i,\quad e_i \in \mathcal{X}_i,\quad p_i \neq e_i$$
   (ce qui implique $|M(i,\text{pre})| = 2$ et, puisque $\sigma_i \notin \mathcal{P}_i \cup \mathcal{X}_i$ pour $i \in \mathcal{E}_{\text{fin}}$, $|M(i,\text{fin})| = 3$).
3. **Continuité inter-phases** : assurée par construction puisque le même couple $(p_i, e_i)$ est affecté aux deux phases de $i \in \mathcal{E}_{\text{fin}}$.
4. **Périodes et disponibilités individuelles** :
   - Pré-soutenance : $(d^{\text{pre}}_i, s^{\text{pre}}_i) \in A^{\text{pre}}_i \cap A^{\text{ens}}_{p_i} \cap A^{\text{ens}}_{e_i}$.
   - Finale ($i \in \mathcal{E}_{\text{fin}}$) : $(d^{\text{fin}}_i, s^{\text{fin}}_i) \in A^{\text{fin}}_i \cap A^{\text{ens}}_{p_i} \cap A^{\text{ens}}_{e_i} \cap A^{\text{salle}}_{r^{\text{fin}}_i}$.
5. **Non-chevauchement des enseignants et des salles** :
   - Aucun enseignant $t \in \mathcal{T}$ ne peut participer à plus d'une séance sur un même couple $(d, s)$ :
     $$\forall t \in \mathcal{T}, \forall (d, s),\quad \sum_{i \in \mathcal{E}} \mathbb{I}[t \in M(i,\text{pre}) \land (d^{\text{pre}}_i, s^{\text{pre}}_i)=(d,s)] + \sum_{i \in \mathcal{E}_{\text{fin}}} \mathbb{I}[t \in M(i,\text{fin}) \land (d^{\text{fin}}_i, s^{\text{fin}}_i)=(d,s)] \le 1$$
   - Aucune salle $r \in \mathcal{R}$ ne peut accueillir plus d'une finale sur un même couple $(d, s)$ :
     $$\forall r \in \mathcal{R}, \forall (d, s),\quad \sum_{i \in \mathcal{E}_{\text{fin}}} \mathbb{I}[(d^{\text{fin}}_i, s^{\text{fin}}_i, r^{\text{fin}}_i) = (d, s, r)] \le 1$$
6. **Plafonds journaliers** :
   - Pour tout enseignant $t \in \mathcal{T}$ et tout jour $d$ : le nombre total de séances (pré-soutenances + finales) où $t$ intervient le jour $d$ est inférieur ou égal à $C^{\text{ens}}_t$.
   - Pour toute salle $r \in \mathcal{R}$ et tout jour $d \in D_{\text{fin}}$ : le nombre de finales dans la salle $r$ le jour $d$ est inférieur ou égal à $C^{\text{salle}}_r$.

---

## 2. Table de correspondance Règles / Modèle / Code / Tests (Lot L4)

| Règle métier du sujet | Traduction dans le modèle | Garanties dans `src/greedy.py` & `validator.py` | Tests unitaires associés (`tests/test_membre4.py` & `tests/test_validator.py`) |
| :--- | :--- | :--- | :--- |
| **R1. Couverture des phases** (1 pré-soutenance par étudiant, 1 finale ssi `eligible_final`) | Partition $\mathcal{E} = \mathcal{E}_{\text{fin}} \cup \mathcal{E}_{\text{non}}$ ; 1 affectation par étudiant | Boucle sur `_ordered_students()` ; ajout de `final` ssi `asg.eligible_final` dans `build_solution()` | `test_missing_predefence`, `test_missing_final`, `test_ineligible_final_forbidden`, `test_duplicate_phase` |
| **R2. Rôles et domaine** (président habilité, examinateur habilité + couvre $\delta_i$) | Pré-filtrage statique des domaines $\mathcal{P}_i$ et $\mathcal{X}_i$ | `self.eligible_presidents[sid]` et `self.eligible_examiners[sid]` dans `GreedyPlanner.__init__` | `test_role_incompatible`, `test_domaine_examinateur_incorrect`, `test_role_eligibility`, `test_examiner_domain` |
| **R3. Jurys distincts** (2 personnes distinctes en pré, 3 en finale) | $p_i \neq e_i$ et $\sigma_i \notin \mathcal{P}_i \cup \mathcal{X}_i$ pour $i \in \mathcal{E}_{\text{fin}}$ | Exclusion de `sup_id` dans `__init__` si `eligible_final` + test `if pres_id == exam_id: continue` | `test_jury_membres_non_distincts`, `test_pre_jury_distinct`, `test_final_jury_distinct` |
| **R4. Continuité inter-phases** (même président et même examinateur aux 2 phases) | Variables $(p_i, e_i)$ uniques par étudiant dans `StudentAssignment` | Objet `StudentAssignment` unique partageant `president_id` et `examiner_id` entre `predefence` et `final` | `test_rupture_continuite_jury`, `test_continuity` |
| **R5. Périodes communes** ($d^{\text{pre}}_i \in D_{\text{pre}}$, $d^{\text{fin}}_i \in D_{\text{fin}}$) | Filtrage $d \in D_{\text{pre}}$ dans $A^{\text{pre}}_i$ et $d \in D_{\text{fin}}$ dans $A^{\text{fin}}_i$ | Filtrage de `student_pre_avail` par `pre_days_set` et `student_fin_avail` par `fin_days_set` | `test_jour_hors_periode`, `test_final_outside_common_period`, `test_day_of_other_phase_forbidden` |
| **R6. Pré-soutenance en ligne** (`room_id = null` en pré, salle valide en finale) | $r^{\text{pre}}_i = \text{null}$, $r^{\text{fin}}_i \in \mathcal{R}$ | Export `"room_id": None` pour `predefence` et `asg.fin_room_id` pour `final` | `test_salle_interdite_predefence`, `test_final_null_room_rejected` |
| **R7. Disponibilités** (étudiant, enseignants présents, salle en finale) | Appartenance du couple $(d, s)$ aux ensembles $A^{\text{etu}}_i, A^{\text{ens}}_t, A^{\text{salle}}_r$ | Intersection `student_fin_avail` avec `sup_avail` + méthodes `_teacher_free()` et `_room_free()` | `test_indisponibilite_enseignant`, `test_student_availability`, `test_teacher_availability`, `test_room_availability` |
| **R8. Non-chevauchement** (aucune collision sur $(d, s)$ pour personne ou salle) | Somme des présences sur $(t, d, s) \le 1$ et sur $(r, d, s) \le 1$ | Dictionnaires `self.teacher_busy[(tid, day, slot)]` et `self.room_busy[(rid, day, slot)]` mis à jour dans `_apply_assignment` | `test_chevauchement`, `test_overlapping_online_teacher`, `test_final_room_collision_still_rejected` |
| **R9. Plafonds journaliers** (`max_sessions_per_day` enseignant et salle) | Compteurs journaliers $\le C^{\text{ens}}_t$ et $\le C^{\text{salle}}_r$ | Compteurs `self.teacher_daily_count[(tid, day)]` et `self.room_daily_count[(rid, day)]` vérifiés avant affectation | `test_plafond_journalier_depasse`, `test_teacher_daily_cap`, `test_room_daily_cap` |

---

## 3. Critères de qualité et normalisation multi-objectif (Lot L6)

Dans `src/evaluator.py`, les cinq critères à minimiser sont évalués en temps linéaire $O(|\text{sessions}| \log |\text{sessions}|)$ et recoupés à 100 % avec `validator.py` (voir `tests/test_evaluator.py` et `tests/test_greedy.py`) :
1. $f_1(x)$ (`teacher_presence_days`) : nombre de couples distincts $(t, d)$ où l'enseignant $t$ assiste à au moins une séance.
2. $f_2(x)$ (`teacher_idle_slots`) : somme sur chaque couple $(t, d)$ actif de $(\max s - \min s + 1 - \text{nb\_séances}_{t,d})$.
3. $f_3(x)$ (`teacher_load_range`) : $\max_{t \in \mathcal{T}} \text{charge}(t) - \min_{t \in \mathcal{T}} \text{charge}(t)$ en incluant les enseignants à 0 séance.
4. $f_4(x)$ (`supervisor_group_breaks`) : somme sur chaque encadrant $\sigma$ et chaque phase $\phi$ de $\max(0, g_{\sigma,\phi} - 1)$, où $g_{\sigma,\text{pre}}$ est le nombre de suites maximales de créneaux *distincts* consécutifs par jour des étudiants de $\sigma$ en ligne, et $g_{\sigma,\text{fin}}$ est le nombre de séquences contiguës de finales d'étudiants de $\sigma$ par jour et salle.
5. $f_5(x)$ (`distinct_jury_pairs`) : cardinal de l'ensemble des couples ordonnés $\{(p_i, e_i) \mid i \in \mathcal{E}\}$.

**Fonction d'agrégation multi-objectif (Option A retenue)** :
$$\text{Score}(x) = \sum_{k=1}^{5} w_k \cdot \frac{f_k(x)}{\max(1, f_k(x_{\text{ref}}))}$$
où $x_{\text{ref}}$ est le planning valide construit par le glouton de référence sur la même instance. Ainsi, $\text{Score}(x_{\text{ref}}) = \sum_{k=1}^5 w_k$ (soit $5.0$ pour des poids unitaires), et toute variation relative d'un critère pèse de manière équilibrée indépendamment de son ordre de grandeur.

---

## 4. Méthode de référence : Glouton « le plus contraint d'abord » avec réparation limitée (Lot L5)

### 4.1 Principe algorithmique (`src/greedy.py`)
L'algorithme glouton (`GreedyPlanner`) construit un planning valide de manière **100 % déterministe** en quatre étapes :

1. **Ordre de traitement des étudiants (`_ordered_students`)** :
   - Les étudiants admissibles ($\mathcal{E}_{\text{fin}}$) sont traités avant les non-admissibles ($\mathcal{E}_{\text{non}}$) car leur placement couple deux séances (finale à 3 enseignants + 1 salle, et pré-soutenance à 2 enseignants avec le même duo).
   - Parmi les admissibles, on trie par nombre croissant de créneaux de finale compatibles $|A^{\text{fin}}_i|$ (où l'étudiant et son encadrant sont simultanément disponibles), puis par nombre croissant d'examinateurs compatibles $|\mathcal{X}_i|$, plafond journalier de l'encadrant, nombre de créneaux de pré-soutenance $|A^{\text{pre}}_i|$ et identifiant `student_id`.
2. **Guidage du choix glouton (`_find_placement_for_student`)** :
   - Pour éviter qu'un enseignant rare ou un encadrant très sollicité ne sature prématurément son plafond journalier, les candidats examinateurs et présidents sont parcourus par charge courante croissante (`teacher_total_load`), puis par indice de rareté (`teacher_scarcity`) et identifiant.
   - Pour un étudiant admissible, on choisit d'abord le créneau de finale $(d_{\text{fin}}, s_{\text{fin}})$ où l'encadrant est le moins chargé ce jour-là, une salle libre, puis le premier couple $(p_i, e_i)$ libre en finale qui possède également un créneau commun libre $(d_{\text{pre}}, s_{\text{pre}})$ avec l'étudiant en pré-soutenance.
3. **Réparation limitée par chaîne d'éjection bornée (`_repair_and_place`, profondeur $\le 2$)** :
   - Si un étudiant $i$ ne trouve aucun placement direct, on identifie la liste déterministe des étudiants déjà placés qui occupent ses ressources critiques (son encadrant en finale, ses examinateurs ou les salles sur ses créneaux disponibles).
   - On retire temporairement l'affectation d'un étudiant conflictuel $j$, on place $i$, et on cherche un autre placement valide pour $j$ (avec récursion bornée à la profondeur 2). En cas d'échec, l'état exact est restauré.

### 4.2 Résultats de la méthode de référence sur les 30 instances
L'exécution de `python src/runner.py --method greedy` résout **30 instances sur 30 (100 % de faisabilité)** en **0,0016 s à 0,0346 s par instance** (moins de 0,4 seconde de calcul cumulé pour l'ensemble des 30 instances), offrant un point de départ valide quasi instantané au Recuit Simulé :

| Taille | Instances valides | Temps moyen (s) | Temps max (s) | $f_1$ médian | $f_2$ médian | $f_3$ médian | $f_4$ médian | $f_5$ médian |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Petite (`small_01..10`)** | **10 / 10** | 0,0031 s | 0,0068 s | 54,0 | 9,0 | 4,5 | 12,5 | 15,5 |
| **Moyenne (`medium_01..10`)** | **10 / 10** | 0,0086 s | 0,0117 s | 146,0 | 41,5 | 5,0 | 44,0 | 42,5 |
| **Grande (`large_01..10`)** | **10 / 10** | 0,0272 s | 0,0346 s | 330,0 | 110,0 | 8,0 | 111,0 | 103,5 |
| **Total (30 instances)** | **30 / 30 (100 %)** | **0,0130 s** | **0,0346 s** | — | — | — | — | — |
