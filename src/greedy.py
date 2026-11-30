"""
Lot L5 (Membre 2) : Methode de reference gloutonne « le plus contraint d'abord »
avec reparation limitee (ejection / retour arriere borne).

Expose la fonction standardisee :
    solve(instance: dict, time_limit: float = 60.0, seed: int = 0) -> dict
attendue par src/runner.py (Membre 1) et reutilisable comme solution initiale
par le recuit simule (Membre 3).
"""
from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
import time

SCHEMA_VERSION = "4.0"


@dataclass
class StudentAssignment:
    student_id: str
    eligible_final: bool
    president_id: str
    examiner_id: str
    pre_day: int
    pre_slot: int
    fin_day: int | None = None
    fin_slot: int | None = None
    fin_room_id: str | None = None


class GreedyPlanner:
    """
    Constructeur glouton deterministe « le plus contraint d'abord »
    avec reparation limitee par reaffectation d'un etudiant en conflit.
    """

    def __init__(self, instance: dict, time_limit: float = 60.0) -> None:
        self.instance = instance
        self.time_limit = time_limit
        self.t_start = time.perf_counter()

        self.students: dict[str, dict] = {s["id"]: s for s in instance["students"]}
        self.teachers: dict[str, dict] = {t["id"]: t for t in instance["teachers"]}
        self.rooms: dict[str, dict] = {r["id"]: r for r in instance["rooms"]}

        self.pre_days: list[int] = sorted(instance["predefence_days"])
        self.fin_days: list[int] = sorted(instance["final_defence_days"])
        self.pre_days_set: set[int] = set(self.pre_days)
        self.fin_days_set: set[int] = set(self.fin_days)

        # Disponibilites sous forme d'ensembles de couples (day, slot)
        self.teacher_avail: dict[str, set[tuple[int, int]]] = {
            tid: {(b["day"], s) for b in t["availability"] for s in b["slots"]}
            for tid, t in self.teachers.items()
        }
        self.room_avail: dict[str, set[tuple[int, int]]] = {
            rid: {
                (b["day"], s)
                for b in r["availability"]
                if b["day"] in self.fin_days_set
                for s in b["slots"]
            }
            for rid, r in self.rooms.items()
        }
        self.student_pre_avail: dict[str, list[tuple[int, int]]] = {}
        self.student_fin_avail: dict[str, list[tuple[int, int]]] = {}

        for sid, stu in self.students.items():
            raw = {(b["day"], s) for b in stu["availability"] for s in b["slots"]}
            self.student_pre_avail[sid] = sorted(
                ds for ds in raw if ds[0] in self.pre_days_set
            )
            if stu["eligible_final"]:
                sup_id = stu["supervisor_id"]
                sup_avail = self.teacher_avail[sup_id]
                # En finale, l'etudiant ET son encadrant doivent etre disponibles simultanement
                self.student_fin_avail[sid] = sorted(
                    ds
                    for ds in raw
                    if ds[0] in self.fin_days_set and ds in sup_avail
                )
            else:
                self.student_fin_avail[sid] = []

        # Pre-filtrage des enseignants compatibles par role et domaine pour chaque etudiant
        all_presidents = sorted(
            tid
            for tid, t in self.teachers.items()
            if "president" in t["eligible_roles"]
        )
        examiners_by_domain: dict[str, list[str]] = defaultdict(list)
        for tid in sorted(self.teachers):
            t = self.teachers[tid]
            if "examiner" in t["eligible_roles"]:
                for dom in t["domains"]:
                    examiners_by_domain[dom].append(tid)

        self.eligible_presidents: dict[str, list[str]] = {}
        self.eligible_examiners: dict[str, list[str]] = {}
        for sid, stu in self.students.items():
            sup_id = stu["supervisor_id"]
            dom = stu["domain"]
            if stu["eligible_final"]:
                # Pour un admissible, l'encadrant est rapporteur en finale :
                # par continuite et distinction des 3 membres, il ne peut etre ni president ni examinateur.
                self.eligible_presidents[sid] = [
                    tid for tid in all_presidents if tid != sup_id
                ]
                self.eligible_examiners[sid] = [
                    tid for tid in examiners_by_domain[dom] if tid != sup_id
                ]
            else:
                self.eligible_presidents[sid] = list(all_presidents)
                self.eligible_examiners[sid] = list(examiners_by_domain[dom])

        # Rarete par domaine : combien d'etudiants sollicitent chaque enseignant comme examinateur ou encadrant
        self.teacher_scarcity: dict[str, int] = defaultdict(int)
        for sid, stu in self.students.items():
            if stu["eligible_final"]:
                self.teacher_scarcity[stu["supervisor_id"]] += 3
            for tid in self.eligible_examiners[sid]:
                self.teacher_scarcity[tid] += 1

        # Etat dynamique du planning en cours de construction
        self.assignments: dict[str, StudentAssignment] = {}
        # Occupations : (id, day, slot) -> student_id
        self.teacher_busy: dict[tuple[str, int, int], str] = {}
        self.room_busy: dict[tuple[str, int, int], str] = {}
        # Compteurs journaliers : (id, day) -> nb_seances
        self.teacher_daily_count: dict[tuple[str, int], int] = defaultdict(int)
        self.room_daily_count: dict[tuple[str, int], int] = defaultdict(int)
        # Charge totale par enseignant : teacher_id -> nb_seances
        self.teacher_total_load: dict[str, int] = defaultdict(int)

    def _time_exceeded(self) -> bool:
        return (time.perf_counter() - self.t_start) >= self.time_limit

    def _teacher_free(self, tid: str, day: int, slot: int) -> bool:
        if (day, slot) not in self.teacher_avail[tid]:
            return False
        if (tid, day, slot) in self.teacher_busy:
            return False
        if self.teacher_daily_count[(tid, day)] >= self.teachers[tid]["max_sessions_per_day"]:
            return False
        return True

    def _room_free(self, rid: str, day: int, slot: int) -> bool:
        if (day, slot) not in self.room_avail[rid]:
            return False
        if (rid, day, slot) in self.room_busy:
            return False
        if self.room_daily_count[(rid, day)] >= self.rooms[rid]["max_sessions_per_day"]:
            return False
        return True

    def _apply_assignment(self, asg: StudentAssignment) -> None:
        sid = asg.student_id
        self.assignments[sid] = asg

        # Pre-soutenance
        for tid in (asg.president_id, asg.examiner_id):
            self.teacher_busy[(tid, asg.pre_day, asg.pre_slot)] = sid
            self.teacher_daily_count[(tid, asg.pre_day)] += 1
            self.teacher_total_load[tid] += 1

        # Finale
        if asg.eligible_final:
            assert asg.fin_day is not None and asg.fin_slot is not None and asg.fin_room_id is not None
            sup_id = self.students[sid]["supervisor_id"]
            for tid in (asg.president_id, asg.examiner_id, sup_id):
                self.teacher_busy[(tid, asg.fin_day, asg.fin_slot)] = sid
                self.teacher_daily_count[(tid, asg.fin_day)] += 1
                self.teacher_total_load[tid] += 1
            self.room_busy[(asg.fin_room_id, asg.fin_day, asg.fin_slot)] = sid
            self.room_daily_count[(asg.fin_room_id, asg.fin_day)] += 1

    def _remove_assignment(self, sid: str) -> StudentAssignment:
        asg = self.assignments.pop(sid)

        for tid in (asg.president_id, asg.examiner_id):
            del self.teacher_busy[(tid, asg.pre_day, asg.pre_slot)]
            self.teacher_daily_count[(tid, asg.pre_day)] -= 1
            self.teacher_total_load[tid] -= 1

        if asg.eligible_final:
            assert asg.fin_day is not None and asg.fin_slot is not None and asg.fin_room_id is not None
            sup_id = self.students[sid]["supervisor_id"]
            for tid in (asg.president_id, asg.examiner_id, sup_id):
                del self.teacher_busy[(tid, asg.fin_day, asg.fin_slot)]
                self.teacher_daily_count[(tid, asg.fin_day)] -= 1
                self.teacher_total_load[tid] -= 1
            del self.room_busy[(asg.fin_room_id, asg.fin_day, asg.fin_slot)]
            self.room_daily_count[(asg.fin_room_id, asg.fin_day)] -= 1

        return asg

    def _ordered_students(self) -> list[str]:
        """
        Classe les etudiants du plus contraint au moins contraint :
        1. Les etudiants admissibles en finale (eligible_final = True) passent en premier.
        2. Parmi les admissibles : nombre croissant de creneaux communs (etudiant n encadrant) en finale,
           puis nombre d'examinateurs compatibles, puis creneaux de pre-soutenance, puis identifiant.
        3. Parmi les non-admissibles : nombre croissant d'examinateurs compatibles x creneaux de pre-soutenance.
        """
        def difficulty_key(sid: str) -> tuple:
            stu = self.students[sid]
            nb_exam = len(self.eligible_examiners[sid])
            nb_pres = len(self.eligible_presidents[sid])
            nb_pre_slots = len(self.student_pre_avail[sid])
            if stu["eligible_final"]:
                nb_fin_slots = len(self.student_fin_avail[sid])
                sup_id = stu["supervisor_id"]
                sup_cap = self.teachers[sup_id]["max_sessions_per_day"]
                return (
                    0,  # Priorite absolue aux admissibles
                    nb_fin_slots,
                    nb_exam,
                    sup_cap,
                    nb_pre_slots,
                    nb_pres,
                    sid,
                )
            return (
                1,  # Non-admissibles ensuite
                nb_pre_slots * nb_exam,
                nb_exam,
                nb_pre_slots,
                nb_pres,
                0,
                sid,
            )

        return sorted(self.students.keys(), key=difficulty_key)

    def _find_placement_for_student(
        self,
        sid: str,
        forbidden_exact: set[tuple] | None = None,
    ) -> StudentAssignment | None:
        """
        Cherche le premier placement valide pour l'etudiant sid en privilegiant
        les enseignants et creneaux les moins satures pour eviter les blocages.
        """
        stu = self.students[sid]
        pre_slots = self.student_pre_avail[sid]
        if not pre_slots:
            return None

        # Tri dynamique des examinateurs et presidents : les moins charges et les moins rares d'abord
        examiners = sorted(
            self.eligible_examiners[sid],
            key=lambda tid: (self.teacher_total_load[tid], self.teacher_scarcity[tid], tid),
        )
        presidents = sorted(
            self.eligible_presidents[sid],
            key=lambda tid: (self.teacher_total_load[tid], self.teacher_scarcity[tid], tid),
        )

        if not stu["eligible_final"]:
            # Etudiant non-admissible : uniquement une pre-soutenance en ligne
            for pre_day, pre_slot in pre_slots:
                avail_examiners = [
                    e for e in examiners if self._teacher_free(e, pre_day, pre_slot)
                ]
                if not avail_examiners:
                    continue
                avail_presidents = [
                    p for p in presidents if self._teacher_free(p, pre_day, pre_slot)
                ]
                if not avail_presidents:
                    continue
                for exam_id in avail_examiners:
                    for pres_id in avail_presidents:
                        if pres_id == exam_id:
                            continue
                        sig = (pres_id, exam_id, pre_day, pre_slot, None, None, None)
                        if forbidden_exact and sig in forbidden_exact:
                            continue
                        return StudentAssignment(
                            student_id=sid,
                            eligible_final=False,
                            president_id=pres_id,
                            examiner_id=exam_id,
                            pre_day=pre_day,
                            pre_slot=pre_slot,
                        )
            return None

        # Etudiant admissible : placer la finale (plus contrainte) puis la pre-soutenance avec le meme duo
        sup_id = stu["supervisor_id"]
        fin_slots = self.student_fin_avail[sid]
        if not fin_slots:
            return None

        # Tri des creneaux de finale : les jours ou l'encadrant a le plus de marge journaliere d'abord
        ordered_fin_slots = sorted(
            fin_slots,
            key=lambda ds: (
                self.teacher_daily_count[(sup_id, ds[0])],
                ds[0],
                ds[1],
            ),
        )
        sorted_rooms = sorted(self.rooms.keys())

        for fin_day, fin_slot in ordered_fin_slots:
            if not self._teacher_free(sup_id, fin_day, fin_slot):
                continue

            # Trouver une salle libre sur (fin_day, fin_slot)
            free_rooms = [
                rid
                for rid in sorted_rooms
                if self._room_free(rid, fin_day, fin_slot)
            ]
            if not free_rooms:
                continue

            # Examinateurs et presidents libres sur (fin_day, fin_slot)
            fin_examiners = [
                e for e in examiners if self._teacher_free(e, fin_day, fin_slot)
            ]
            if not fin_examiners:
                continue
            fin_presidents = [
                p for p in presidents if self._teacher_free(p, fin_day, fin_slot)
            ]
            if not fin_presidents:
                continue

            # Pour chaque duo compatible en finale, chercher un creneau de pre-soutenance libre
            for exam_id in fin_examiners:
                # Filtrer les creneaux de pre-soutenance ou exam_id est libre
                exam_pre_slots = [
                    ds for ds in pre_slots if self._teacher_free(exam_id, ds[0], ds[1])
                ]
                if not exam_pre_slots:
                    continue
                for pres_id in fin_presidents:
                    if pres_id == exam_id:
                        continue
                    for pre_day, pre_slot in exam_pre_slots:
                        if self._teacher_free(pres_id, pre_day, pre_slot):
                            room_id = free_rooms[0]
                            sig = (
                                pres_id,
                                exam_id,
                                pre_day,
                                pre_slot,
                                fin_day,
                                fin_slot,
                                room_id,
                            )
                            if forbidden_exact and sig in forbidden_exact:
                                continue
                            return StudentAssignment(
                                student_id=sid,
                                eligible_final=True,
                                president_id=pres_id,
                                examiner_id=exam_id,
                                pre_day=pre_day,
                                pre_slot=pre_slot,
                                fin_day=fin_day,
                                fin_slot=fin_slot,
                                fin_room_id=room_id,
                            )
        return None

    def _candidate_conflicting_students(self, sid: str) -> list[str]:
        """
        Identifie les etudiants deja places qui occupent des ressources critiques pour sid
        (encadrant en finale, salles en finale, examinateurs sur les creneaux de sid).
        """
        stu = self.students[sid]
        conflicts: list[str] = []
        seen: set[str] = set()

        def add_victim(other_sid: str | None) -> None:
            if other_sid and other_sid != sid and other_sid not in seen:
                seen.add(other_sid)
                conflicts.append(other_sid)

        if stu["eligible_final"]:
            sup_id = stu["supervisor_id"]
            # 1. Etudiants qui occupent l'encadrant de sid sur ses creneaux ou jours de finale
            for fin_day, fin_slot in self.student_fin_avail[sid]:
                add_victim(self.teacher_busy.get((sup_id, fin_day, fin_slot)))
                # Si l'encadrant a atteint son plafond journalier ce jour-la
                if (
                    self.teacher_daily_count[(sup_id, fin_day)]
                    >= self.teachers[sup_id]["max_sessions_per_day"]
                ):
                    for (tid, d, _s), other_sid in self.teacher_busy.items():
                        if tid == sup_id and d == fin_day:
                            add_victim(other_sid)
                # Salles occupees sur ce creneau
                for rid in sorted(self.rooms):
                    add_victim(self.room_busy.get((rid, fin_day, fin_slot)))
                # Examinateurs occupes sur ce creneau
                for exam_id in self.eligible_examiners[sid]:
                    add_victim(self.teacher_busy.get((exam_id, fin_day, fin_slot)))

        # 2. Examinateurs ou presidents occupes sur les creneaux de pre-soutenance de sid
        for pre_day, pre_slot in self.student_pre_avail[sid]:
            for exam_id in self.eligible_examiners[sid]:
                add_victim(self.teacher_busy.get((exam_id, pre_day, pre_slot)))
            for pres_id in self.eligible_presidents[sid]:
                add_victim(self.teacher_busy.get((pres_id, pre_day, pre_slot)))

        return conflicts

    def _repair_and_place(self, sid: str, depth: int = 2) -> bool:
        """
        Reparation limitee (retour arriere borne / ejection en chaine de profondeur <= depth) :
        tente de deplacer un etudiant deja place en conflit avec sid vers un autre placement valide.
        """
        if depth <= 0 or self._time_exceeded():
            return False

        candidates = self._candidate_conflicting_students(sid)
        for other_sid in candidates:
            if self._time_exceeded():
                return False
            if other_sid not in self.assignments:
                continue

            old_asg = self._remove_assignment(other_sid)
            new_asg_for_sid = self._find_placement_for_student(sid)
            if new_asg_for_sid is not None:
                self._apply_assignment(new_asg_for_sid)
                old_sig = (
                    old_asg.president_id,
                    old_asg.examiner_id,
                    old_asg.pre_day,
                    old_asg.pre_slot,
                    old_asg.fin_day,
                    old_asg.fin_slot,
                    old_asg.fin_room_id,
                )
                alt_for_other = self._find_placement_for_student(
                    other_sid, forbidden_exact={old_sig}
                )
                if alt_for_other is not None:
                    self._apply_assignment(alt_for_other)
                    return True
                if depth > 1 and self._repair_and_place(other_sid, depth - 1):
                    return True
                # Echec de la relocalisation de other_sid : on annule new_asg_for_sid
                self._remove_assignment(sid)

            # Restauration de l'affectation initiale de other_sid
            self._apply_assignment(old_asg)

        return False

    def build_solution(self) -> tuple[dict | None, str, float, float]:
        """
        Construit le planning complet.
        Retourne (solution_dict | None, stop_status, build_seconds, search_seconds).
        """
        ordered_sids = self._ordered_students()
        build_sec = time.perf_counter() - self.t_start

        t_search = time.perf_counter()
        for sid in ordered_sids:
            if self._time_exceeded():
                return None, "TIMEOUT", build_sec, time.perf_counter() - t_search

            asg = self._find_placement_for_student(sid)
            if asg is not None:
                self._apply_assignment(asg)
                continue

            # Si aucun placement direct n'est possible, on lance la reparation limitee
            if not self._repair_and_place(sid, depth=2):
                search_sec = time.perf_counter() - t_search
                status = "TIMEOUT" if self._time_exceeded() else "INFEASIBLE"
                return None, status, build_sec, search_sec

        search_sec = time.perf_counter() - t_search

        # Mise en forme stricte selon solution.schema.json (version 4.0)
        sessions: list[dict] = []
        for sid in sorted(self.assignments):
            asg = self.assignments[sid]
            sessions.append(
                {
                    "student_id": asg.student_id,
                    "phase": "predefence",
                    "day": int(asg.pre_day),
                    "slot": int(asg.pre_slot),
                    "room_id": None,
                    "president_id": asg.president_id,
                    "examiner_id": asg.examiner_id,
                }
            )
            if asg.eligible_final:
                sessions.append(
                    {
                        "student_id": asg.student_id,
                        "phase": "final",
                        "day": int(asg.fin_day),  # type: ignore[arg-type]
                        "slot": int(asg.fin_slot),  # type: ignore[arg-type]
                        "room_id": asg.fin_room_id,
                        "president_id": asg.president_id,
                        "examiner_id": asg.examiner_id,
                    }
                )

        solution = {
            "schema_version": SCHEMA_VERSION,
            "instance_id": self.instance["instance_id"],
            "sessions": sessions,
        }
        return solution, "FEASIBLE", build_sec, search_sec


def solve(instance: dict, time_limit: float = 60.0, seed: int = 0) -> dict:
    """
    Point d'entree conforme au contrat du lanceur commun (src/runner.py).
    Note : l'algorithme glouton etant 100 % deterministe, le parametre 'seed'
    est accepte pour respecter la signature commune mais n'introduit aucun alea.
    """
    _ = seed
    planner = GreedyPlanner(instance, time_limit=time_limit)
    solution, stop_status, build_sec, search_sec = planner.build_solution()
    total_sec = build_sec + search_sec
    return {
        "solution": solution,
        "stop_status": stop_status,
        "build_seconds": round(build_sec, 4),
        "search_seconds": round(search_sec, 4),
        "first_feasible_seconds": round(total_sec, 4) if solution is not None else "",
    }
