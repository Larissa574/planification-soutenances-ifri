"""
Lot L6 (Membre 2) : Evaluateur interne des cinq criteres de qualite
et fonctions d'agregation multi-objectif (somme ponderee normalisee et dominance de Pareto).

Ce module recalcule exactement les memes metriques que validator.compute_metrics()
afin de servir d'evaluateur rapide pour le glouton de reference (L5) et le recuit simule (L7/L8).
"""
from __future__ import annotations

from collections import Counter, defaultdict
from typing import Iterable

CRITERIA_KEYS: tuple[str, str, str, str, str] = (
    "teacher_presence_days",
    "teacher_idle_slots",
    "teacher_load_range",
    "supervisor_group_breaks",
    "distinct_jury_pairs",
)

DEFAULT_WEIGHTS: tuple[float, float, float, float, float] = (1.0, 1.0, 1.0, 1.0, 1.0)


def _session_participants(session: dict, students_by_id: dict[str, dict]) -> list[str]:
    """
    Retourne la liste des identifiants des enseignants mobilises sur une seance.
    - En pre-soutenance (predefence) : president + examinateur.
    - En finale (final) : president + examinateur + encadrant (rapporteur).
    """
    teachers = [session["president_id"], session["examiner_id"]]
    if session["phase"] == "final":
        student = students_by_id[session["student_id"]]
        teachers.append(student["supervisor_id"])
    return teachers


def evaluate_sessions(instance: dict, sessions: Iterable[dict]) -> dict:
    """
    Calcule les 5 criteres de qualite (f1 a f5) et le detail des charges par enseignant
    a partir d'une instance et d'une liste de seances supposées valides.

    Retourne un dictionnaire strictement compatible avec validator.compute_metrics(),
    enrichi de la cle 'vector' contenant le quintuplet (f1, f2, f3, f4, f5).
    """
    students_by_id: dict[str, dict] = {s["id"]: s for s in instance["students"]}

    # Initialisation de la charge de TOUS les enseignants de l'instance (y compris ceux a 0 seance)
    loads: dict[str, int] = {t["id"]: 0 for t in instance["teachers"]}

    # (teacher_id, day) -> liste des intervalles [slot, slot + 1)
    teacher_days: dict[tuple[str, int], list[tuple[int, int]]] = defaultdict(list)

    # Pour f4 en pre-soutenance : (supervisor_id, day) -> ensemble des creneaux distincts
    online_slots: dict[tuple[str, int], set[int]] = defaultdict(set)

    # Pour f4 en finale : (phase, day, room_id) -> liste des seances finales
    final_streams: dict[tuple[str, int, str], list[dict]] = defaultdict(list)

    # Pour f5 : ensemble des couples ordonnes (president_id, examiner_id) en pre-soutenance
    jury_pairs: set[tuple[str, str]] = set()

    for session in sessions:
        slot = session["slot"]
        day = session["day"]
        phase = session["phase"]
        student_id = session["student_id"]

        for teacher_id in _session_participants(session, students_by_id):
            loads[teacher_id] += 1
            teacher_days[(teacher_id, day)].append((slot, slot + 1))

        if phase == "predefence":
            jury_pairs.add((session["president_id"], session["examiner_id"]))
            supervisor_id = students_by_id[student_id]["supervisor_id"]
            online_slots[(supervisor_id, day)].add(slot)
        else:
            final_streams[(phase, day, session["room_id"])].append(session)

    # f1 : Nombre total de couples (enseignant, jour) ayant au moins une seance
    f1_presence_days = len(teacher_days)

    # f2 : Creneaux d'attente des enseignants sur chaque jour travaille
    # Formule : dernier_creneau_fin - premier_creneau_debut - somme_durees
    # Comme chaque seance dure 1 creneau [s, s+1) sans chevauchement,
    # max(fin) - min(debut) - nb_seances == last_slot - first_slot + 1 - nb_seances.
    f2_idle_slots = sum(
        max(end for _, end in intervals)
        - min(begin for begin, _ in intervals)
        - sum(end - begin for begin, end in intervals)
        for intervals in teacher_days.values()
    )

    # f3 : Ecart maximal de charge entre tous les enseignants (meme inutilises)
    f3_load_range = max(loads.values()) - min(loads.values()) if loads else 0

    # f4 : Ruptures de groupes par encadrant et par phase
    groups: Counter[tuple[str, str]] = Counter()

    # 4a. Groupes en pre-soutenance (creneaux distincts consecutifs par encadrant et jour)
    for (supervisor_id, _day), distinct_slots in online_slots.items():
        previous_slot: int | None = None
        for current_slot in sorted(distinct_slots):
            if previous_slot is None or current_slot != previous_slot + 1:
                groups[(supervisor_id, "predefence")] += 1
            previous_slot = current_slot

    # 4b. Groupes en finale (seances adjacentes du meme encadrant par jour et salle)
    for (phase, _day, _room_id), stream in final_streams.items():
        previous_state: tuple[str, int] | None = None
        for s in sorted(stream, key=lambda x: (x["slot"], x["student_id"])):
            supervisor_id = students_by_id[s["student_id"]]["supervisor_id"]
            if (
                previous_state is None
                or previous_state[0] != supervisor_id
                or previous_state[1] != s["slot"]
            ):
                groups[(supervisor_id, phase)] += 1
            previous_state = (supervisor_id, s["slot"] + 1)

    f4_group_breaks = sum(count - 1 for count in groups.values())

    # f5 : Nombre de binomes (president_id, examiner_id) distincts
    f5_distinct_pairs = len(jury_pairs)

    return {
        "teacher_presence_days": f1_presence_days,
        "teacher_idle_slots": f2_idle_slots,
        "teacher_load_range": f3_load_range,
        "supervisor_group_breaks": f4_group_breaks,
        "distinct_jury_pairs": f5_distinct_pairs,
        "teacher_session_counts": dict(sorted(loads.items())),
        "vector": (
            f1_presence_days,
            f2_idle_slots,
            f3_load_range,
            f4_group_breaks,
            f5_distinct_pairs,
        ),
    }


def evaluate_solution(instance: dict, solution: dict) -> dict:
    """Evalue un dictionnaire de solution complet contenant la cle 'sessions'."""
    return evaluate_sessions(instance, solution["sessions"])


def extract_vector(metrics: dict | tuple | list) -> tuple[int, int, int, int, int]:
    """Extrait le vecteur (f1, f2, f3, f4, f5) depuis un dict de metriques ou une sequence."""
    if isinstance(metrics, dict):
        if "vector" in metrics:
            vec = metrics["vector"]
            return (int(vec[0]), int(vec[1]), int(vec[2]), int(vec[3]), int(vec[4]))
        return tuple(int(metrics[k]) for k in CRITERIA_KEYS)  # type: ignore[return-value]
    if len(metrics) != 5:
        raise ValueError(f"Le vecteur de metriques doit contenir 5 elements, recu {len(metrics)}")
    return (int(metrics[0]), int(metrics[1]), int(metrics[2]), int(metrics[3]), int(metrics[4]))


def compute_normalized_score(
    metrics: dict | tuple | list,
    ref_metrics: dict | tuple | list | None = None,
    weights: tuple[float, float, float, float, float] = DEFAULT_WEIGHTS,
) -> float:
    """
    Calcule le score multi-objectif par somme ponderee normalisee (Option A du cadrage) :
        Score(x) = somme_{k=1..5} w_k * (f_k(x) / max(1, f_k(x_ref)))

    Si ref_metrics vaut None, l'echelle de chaque critere vaut 1.0.
    """
    vec = extract_vector(metrics)
    if ref_metrics is None:
        scales = (1.0, 1.0, 1.0, 1.0, 1.0)
    else:
        ref_vec = extract_vector(ref_metrics)
        scales = tuple(float(max(1, val)) for val in ref_vec)  # type: ignore[assignment]

    return sum(w * (val / scale) for w, val, scale in zip(weights, vec, scales))


def dominates(metrics_a: dict | tuple | list, metrics_b: dict | tuple | list) -> bool:
    """
    Retourne True si metrics_a domine au sens de Pareto metrics_b (minimisation) :
    metrics_a est inferieur ou egal sur les 5 criteres, et strictement inferieur sur au moins un.
    """
    vec_a = extract_vector(metrics_a)
    vec_b = extract_vector(metrics_b)
    not_worse = all(a <= b for a, b in zip(vec_a, vec_b))
    strictly_better = any(a < b for a, b in zip(vec_a, vec_b))
    return not_worse and strictly_better
