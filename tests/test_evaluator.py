"""
Tests unitaires pour le Lot L6 (Membre 2) : recoupement strict entre src/evaluator.py
et validator.py (compute_metrics + validate_solution).
"""
from __future__ import annotations

import copy
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
for p in (ROOT, SRC):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

import validator  # noqa: E402
from evaluator import (  # noqa: E402
    CRITERIA_KEYS,
    compute_normalized_score,
    dominates,
    evaluate_sessions,
    evaluate_solution,
    extract_vector,
)


class EvaluatorCrossCheckTests(unittest.TestCase):
    def setUp(self) -> None:
        self.demo_instance = validator.load_json(ROOT / "examples" / "demo_instance.json")
        self.demo_solution = validator.load_json(ROOT / "examples" / "demo_solution.json")

    def assertMatchesValidator(self, instance: dict, solution: dict) -> dict:
        """Verifie que evaluate_solution retourne exactement les memes metriques que validator.py."""
        val_report = validator.validate_solution(instance, solution)
        self.assertTrue(val_report["valid"], f"Solution invalide : {val_report['errors']}")
        val_metrics = val_report["metrics"]

        eval_metrics = evaluate_solution(instance, solution)
        for key in CRITERIA_KEYS:
            self.assertEqual(
                eval_metrics[key],
                val_metrics[key],
                f"Divergence sur le critere {key}: evaluator={eval_metrics[key]} vs validator={val_metrics[key]}",
            )
        self.assertEqual(
            eval_metrics["teacher_session_counts"],
            val_metrics["teacher_session_counts"],
        )
        self.assertEqual(
            eval_metrics["vector"],
            tuple(val_metrics[k] for k in CRITERIA_KEYS),
        )
        return eval_metrics

    def test_demo_solution_exact_match(self) -> None:
        """Recoupement sur la mini-demonstration officielle : vecteur attendu (6, 6, 5, 2, 2)."""
        metrics = self.assertMatchesValidator(self.demo_instance, self.demo_solution)
        self.assertEqual(metrics["vector"], (6, 6, 5, 2, 2))

    def test_contiguous_sessions_zero_idle_and_zero_breaks(self) -> None:
        """Si les seances sont collees (creneaux 2, 3, 4 en predefence ; 0, 1 en finale), f2=0 et f4=0."""
        sol = copy.deepcopy(self.demo_solution)
        # En pre-soutenance (jour 0) : ETU-1 au creneau 2, ETU-2 au creneau 3, ETU-3 reste au creneau 4 (ENS-C dispo 4..7)
        sol["sessions"][0]["slot"] = 2
        sol["sessions"][1]["slot"] = 3
        sol["sessions"][2]["slot"] = 4
        # En finale (jour 2) : ETU-1 au creneau 0, ETU-2 au creneau 1
        sol["sessions"][3]["slot"] = 0
        sol["sessions"][4]["slot"] = 1

        metrics = self.assertMatchesValidator(self.demo_instance, sol)
        self.assertEqual(metrics["teacher_idle_slots"], 0)
        self.assertEqual(metrics["supervisor_group_breaks"], 0)

    def test_simultaneous_online_predefences_same_supervisor(self) -> None:
        """
        Deux pre-soutenances simultanees au meme creneau pour un meme encadrant
        comptent pour un seul creneau occupe dans f4 (supervisor_group_breaks).
        """
        sol = copy.deepcopy(self.demo_solution)
        # ETU-1 et ETU-2 (tous deux encadres par ENS-C) passent au creneau 0 en pre-soutenance
        # avec deux jurys distincts : (ENS-A, ENS-B) et (ENS-D, ENS-C impossible car ENS-C est sup en finale)
        # Ajoutons un enseignant ENS-E dans l'instance pour permettre deux jurys disjoints au creneau 0
        inst = copy.deepcopy(self.demo_instance)
        inst["teachers"].append(
            {
                "id": "ENS-E",
                "domains": ["IA"],
                "eligible_roles": ["president", "examiner"],
                "max_sessions_per_day": 4,
                "availability": copy.deepcopy(inst["teachers"][0]["availability"]),
            }
        )
        # ETU-2 utilise le jury (ENS-D, ENS-E) aux deux phases, et passe au creneau 0 en predefence
        sol["sessions"][1]["slot"] = 0
        sol["sessions"][1]["president_id"] = "ENS-D"
        sol["sessions"][1]["examiner_id"] = "ENS-E"
        sol["sessions"][4]["president_id"] = "ENS-D"
        sol["sessions"][4]["examiner_id"] = "ENS-E"
        sol["sessions"][4]["slot"] = 1

        metrics = self.assertMatchesValidator(inst, sol)
        self.assertEqual(metrics["supervisor_group_breaks"], 0)

    def test_normalized_score_and_pareto_dominance(self) -> None:
        """Teste la somme ponderee normalisee (Option A) et la dominance de Pareto."""
        ref_vec = (10, 20, 5, 4, 8)
        # Le score d'une solution egale a la reference avec poids unitaires vaut 5.0
        self.assertAlmostEqual(compute_normalized_score(ref_vec, ref_vec), 5.0)

        better_vec = (8, 10, 5, 2, 8)
        worse_vec = (12, 20, 5, 4, 8)
        incomparable_vec = (8, 25, 5, 4, 8)

        self.assertTrue(dominates(better_vec, ref_vec))
        self.assertFalse(dominates(ref_vec, better_vec))
        self.assertFalse(dominates(ref_vec, ref_vec))
        self.assertTrue(dominates(ref_vec, worse_vec))
        self.assertFalse(dominates(incomparable_vec, ref_vec))
        self.assertFalse(dominates(ref_vec, incomparable_vec))

        # Test avec un critere de reference a 0 (plancher de 1 pour eviter la division par zero)
        zero_ref = (10, 0, 5, 0, 4)
        cand = (10, 2, 5, 0, 4)
        self.assertAlmostEqual(compute_normalized_score(cand, zero_ref), 1.0 + 2.0 + 1.0 + 0.0 + 1.0)
        self.assertEqual(extract_vector(evaluate_sessions(self.demo_instance, self.demo_solution["sessions"])), (6, 6, 5, 2, 2))


if __name__ == "__main__":
    unittest.main()
