"""Deductions, zero/negative inputs, and the reverse day-rate solver."""
import unittest

from helpers import *  # noqa: F401
import taxlib as T

FY = "2025-26"


class DeductionAndSolverTests(unittest.TestCase):
    def test_deductions_reduce_taxable_income(self):
        base = T.calculate("day", 800, 220, False, 0, FY)
        deducted = T.calculate("day", 800, 220, False, 10000, FY)
        self.assertAlmostEqual(deducted["taxable"], 166000.0)
        self.assertLess(deducted["tax"], base["tax"])
        self.assertGreater(deducted["takeHome"], base["takeHome"] - 10000)

    def test_deductions_cannot_push_taxable_below_zero(self):
        r = T.calculate("day", 400, 220, False, 200000, FY)
        self.assertEqual(r["taxable"], 0.0)
        self.assertEqual(r["takeHome"], 0.0)

    def test_negative_inputs_are_clamped(self):
        r = T.calculate("day", -50, 220, False, -10, FY)
        self.assertEqual(r["annualEx"], 0.0)
        self.assertEqual(r["deductions"], 0.0)
        self.assertEqual(r["takeHome"], 0.0)

    def test_zero_target_solves_to_zero(self):
        self.assertEqual(T.solve_day_rate_for_weekly_take_home(0, 220, 0, FY), 0.0)

    def test_solver_recovers_800_day_rate_weekly_take_home(self):
        weekly = T.calculate("day", 800, 220, False, 0, FY)["weeklyTakeHome"]
        solved = T.solve_day_rate_for_weekly_take_home(weekly, 220, 0, FY)
        self.assertAlmostEqual(solved, 800.0, places=2)

    def test_employee_equivalent_matches_salary_take_home(self):
        salary = T.calculate("employee", 80000, 220, False, 0, FY)
        day_rate = T.solve_contractor_day_rate_for_employee_salary(80000, 220, 0, FY)
        contractor = T.calculate("day", day_rate, 220, False, 0, FY)
        self.assertAlmostEqual(contractor["takeHome"], salary["takeHome"], places=1)

    def test_800_day_rate_fy2025_26_snapshot(self):
        r = T.calculate("day", 800, 220, False, 0, FY)
        self.assertAlmostEqual(r["tax"], 46458.0)
        self.assertAlmostEqual(r["medicare"], 3520.0)
        self.assertAlmostEqual(r["takeHome"], 126022.0)


if __name__ == "__main__":
    unittest.main()
