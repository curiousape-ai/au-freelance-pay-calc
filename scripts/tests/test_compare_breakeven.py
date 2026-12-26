"""Contractor vs PAYG comparison and break-even solver."""
import unittest

from helpers import *  # noqa: F401
import taxlib as T

FY = "2026-27"


class CompareBreakevenTests(unittest.TestCase):
    def test_package_converts_to_base_salary(self):
        self.assertAlmostEqual(T.employee_base_salary(134400, True), 120000.0)
        self.assertAlmostEqual(T.employee_base_salary(120000, False), 120000.0)

    def test_package_and_base_share_the_same_breakeven(self):
        base = T.solve_breakeven_contractor_day_rate(120000, 220, 0, FY, False, False)
        package = T.solve_breakeven_contractor_day_rate(134400, 220, 0, FY, False, True)
        self.assertAlmostEqual(base, package, places=2)

    def test_breakeven_matches_payg_take_home_plus_super(self):
        salary = 120000
        day_rate = T.solve_breakeven_contractor_day_rate(salary, 220, 0, FY)
        employee = T.calculate("employee", salary, 220, False, 0, FY)
        contractor = T.calculate("day", day_rate, 220, False, 0, FY)
        self.assertAlmostEqual(
            contractor["takeHomeAfterSuper"],
            employee["takeHome"] + employee["employerSuper"],
            places=1,
        )

    def test_breakeven_includes_gst_uplift(self):
        day_rate = T.solve_breakeven_contractor_day_rate(150000, 220, 0, FY)
        self.assertAlmostEqual(day_rate * 1.1, day_rate * (1 + T.CONFIG["gst_rate"]))
        cmp = T.compare_payg_contractor(150000, day_rate, 220, 0, FY)
        self.assertAlmostEqual(cmp["breakevenDayInc"], cmp["breakevenDayEx"] * 1.1)

    def test_help_and_expenses_change_the_breakeven_rate(self):
        plain = T.solve_breakeven_contractor_day_rate(180000, 220, 0, FY, False)
        help_rate = T.solve_breakeven_contractor_day_rate(180000, 220, 0, FY, True)
        expenses = T.solve_breakeven_contractor_day_rate(180000, 220, 15000, FY, False)
        self.assertGreater(help_rate, plain)
        self.assertGreater(expenses, plain)

    def test_fewer_billable_days_raise_the_breakeven_rate(self):
        short = T.solve_breakeven_contractor_day_rate(120000, 180, 0, FY)
        default = T.solve_breakeven_contractor_day_rate(120000, 220, 0, FY)
        self.assertGreater(short, default)

    def test_equivalent_payg_salary_recovers_contractor_net(self):
        salary = T.solve_payg_salary_for_contractor(800, 220, 0, FY)
        contractor = T.calculate("day", 800, 220, False, 0, FY)
        employee = T.calculate("employee", salary, 220, False, 0, FY)
        self.assertAlmostEqual(
            employee["takeHome"] + employee["employerSuper"],
            contractor["takeHomeAfterSuper"],
            places=1,
        )

    def test_hourly_equivalent_matches_day_rate(self):
        day = T.solve_payg_salary_for_contractor(800, 220, 0, FY, False, False, 8, "day")
        hourly = T.solve_payg_salary_for_contractor(100, 220, 0, FY, False, False, 8, "hourly")
        self.assertAlmostEqual(day, hourly, places=2)

    def test_compare_table_uses_shared_engine_fields(self):
        cmp = T.compare_payg_contractor(120000, 800, 220, 0, FY)
        self.assertAlmostEqual(cmp["employee"]["takeHome"], T.calculate("employee", 120000, 220, False, 0, FY)["takeHome"])
        self.assertAlmostEqual(cmp["contractor"]["takeHome"], T.calculate("day", 800, 220, False, 0, FY)["takeHome"])
        self.assertAlmostEqual(cmp["paygBenefit"], cmp["employee"]["takeHome"] + cmp["employee"]["employerSuper"])
        self.assertAlmostEqual(cmp["contractorNet"], cmp["contractor"]["takeHomeAfterSuper"])
        self.assertAlmostEqual(cmp["paygCashAfterSuper"], cmp["employee"]["takeHome"])
        self.assertAlmostEqual(cmp["contractorCashAfterSuper"], cmp["contractor"]["takeHomeAfterSuper"])
        self.assertAlmostEqual(cmp["paygTotalPackage"], cmp["paygBenefit"])
        self.assertAlmostEqual(cmp["contractorTotalPackage"], cmp["contractor"]["takeHome"])
        self.assertAlmostEqual(
            cmp["contractorTotalPackage"],
            cmp["contractorCashAfterSuper"] + cmp["contractor"]["superSetAside"],
        )
        self.assertAlmostEqual(cmp["netDifference"], cmp["contractorNet"] - cmp["paygBenefit"])
        self.assertAlmostEqual(cmp["paygTakeHomeMonthly"], cmp["employee"]["takeHome"] / 12)
        self.assertAlmostEqual(cmp["contractorTakeHomeWeekly"], cmp["contractor"]["takeHome"] / 52)

    def test_fy2026_27_120k_breakeven_snapshot(self):
        day_rate = T.solve_breakeven_contractor_day_rate(120000, 220, 0, FY)
        self.assertAlmostEqual(day_rate, 802.88, places=1)
        employee = T.calculate("employee", 120000, 220, False, 0, FY)
        self.assertAlmostEqual(employee["takeHome"], 91080.0)
        self.assertAlmostEqual(employee["employerSuper"], 14400.0)

    def test_zero_salary_solves_to_zero(self):
        self.assertEqual(T.solve_breakeven_contractor_day_rate(0, 220, 0, FY), 0.0)
        self.assertEqual(T.solve_payg_salary_for_contractor(0, 220, 0, FY), 0.0)

    def test_existing_take_home_equivalent_is_unchanged(self):
        salary = T.calculate("employee", 80000, 220, False, 0, "2025-26")
        day_rate = T.solve_contractor_day_rate_for_employee_salary(80000, 220, 0, "2025-26")
        contractor = T.calculate("day", day_rate, 220, False, 0, "2025-26")
        self.assertAlmostEqual(contractor["takeHome"], salary["takeHome"], places=1)


if __name__ == "__main__":
    unittest.main()
