"""
Tests unitaires pour le Lot L5 et le recoupement L5/L6 (Membre 2) :
- Verification du glouton de reference (src/greedy.py) sur la mini-demo et les 30 instances.
- Verification du determinisme strict.
- Recoupement a 100 % entre src/evaluator.py et validator.py sur les 30 solutions du glouton.
"""
from __future__ import annotations

from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
for p in (ROOT, SRC):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

import validator  # noqa: E402
from evaluator import CRITERIA_KEYS, evaluate_solution  # noqa: E402
from greedy import solve as greedy_solve  # noqa: E402
from io_utils import list_instances  # noqa: E402


class GreedySolverTests(unittest.TestCase):
    def test_demo_instance_solved_and_valid(self) -> None:
        inst = validator.load_json(ROOT / "examples" / "demo_instance.json")
        res = greedy_solve(inst, time_limit=10.0, seed=0)
        self.assertEqual(res["stop_status"], "FEASIBLE")
        self.assertIsNotNone(res["solution"])

        val = validator.validate_solution(inst, res["solution"])
        self.assertTrue(val["valid"], f"Demo solution invalide : {val['errors']}")

        eval_metrics = evaluate_solution(inst, res["solution"])
        for k in CRITERIA_KEYS:
            self.assertEqual(eval_metrics[k], val["metrics"][k])

    def test_determinism_independent_of_seed(self) -> None:
        inst = validator.load_json(ROOT / "data" / "small_01.json")
        sol_0 = greedy_solve(inst, time_limit=10.0, seed=0)["solution"]
        sol_42 = greedy_solve(inst, time_limit=10.0, seed=42)["solution"]
        self.assertEqual(sol_0, sol_42)

    def test_all_30_benchmark_instances_feasible_and_cross_checked(self) -> None:
        """
        Verifie que le glouton trouve un planning valide sur chacune des 30 instances
        et que l'evaluateur interne (L6) coincide a 100 % avec validator.py sur ces 30 plannings.
        """
        instances = list_instances(ROOT / "data")
        self.assertEqual(len(instances), 30)

        for inst_path in instances:
            with self.subTest(instance=inst_path.stem):
                inst = validator.load_json(inst_path)
                res = greedy_solve(inst, time_limit=60.0, seed=0)
                self.assertEqual(res["stop_status"], "FEASIBLE")
                self.assertIsNotNone(res["solution"])

                val = validator.validate_solution(inst, res["solution"])
                self.assertTrue(
                    val["valid"],
                    f"Planning glouton invalide sur {inst_path.stem}: {val['errors']}",
                )

                eval_metrics = evaluate_solution(inst, res["solution"])
                for k in CRITERIA_KEYS:
                    self.assertEqual(
                        eval_metrics[k],
                        val["metrics"][k],
                        f"Ecart evaluator vs validator sur {inst_path.stem} ({k})",
                    )


if __name__ == "__main__":
    unittest.main()
