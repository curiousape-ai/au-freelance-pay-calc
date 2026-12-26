"""Billable days, hourly conversion, and annual contractor revenue."""
import unittest

from helpers import *  # noqa: F401
import taxlib as T

FY = "2025-26"


class BillableDayTests(unittest.TestCase):
    def test_default_days_are_220(self):
        self.assertEqual(T.CONFIG["default_days"], 220)
        r = T.calculate("day", 800, fy=FY)
        self.assertEqual(r["days"], 220.0)
        self.assertAlmostEqual(r["annualEx"], 176000.0)

    def test_annual_revenue_scales_with_days(self):
        r180 = T.calculate("day", 800, 180, False, 0, FY)
        r240 = T.calculate("day", 800, 240, False, 0, FY)
        self.assertAlmostEqual(r180["annualEx"], 144000.0)
        self.assertAlmostEqual(r240["annualEx"], 192000.0)
        self.assertNotEqual(r180["takeHome"], r240["takeHome"])

    def test_hourly_rate_uses_hours_per_day(self):
        hourly = T.calculate("hourly", 100, 220, False, 0, FY, False, 8)
        day = T.calculate("day", 800, 220, False, 0, FY)
        self.assertAlmostEqual(hourly["annualEx"], day["annualEx"])
        self.assertAlmostEqual(hourly["takeHome"], day["takeHome"])
        six = T.calculate("hourly", 100, 220, False, 0, FY, False, 6)
        self.assertAlmostEqual(six["annualEx"], 132000.0)

    def test_annual_mode_divides_by_days(self):
        r = T.calculate("annual", 176000, 220, False, 0, FY)
        self.assertAlmostEqual(r["dayEx"], 800.0)
        self.assertAlmostEqual(r["takeHome"], 126022.0)

    def test_one_billable_day_does_not_crash(self):
        r = T.calculate("day", 800, 1, False, 0, FY)
        self.assertAlmostEqual(r["annualEx"], 800.0)
        self.assertEqual(r["tax"], 0.0)
        self.assertAlmostEqual(r["takeHome"], 800.0)

    def test_negative_billable_days_clamp_to_one(self):
        clamped = T.calculate("day", 800, -10, False, 0, FY)
        one = T.calculate("day", 800, 1, False, 0, FY)
        self.assertEqual(clamped["days"], 1.0)
        self.assertAlmostEqual(clamped["annualEx"], one["annualEx"])
        self.assertAlmostEqual(clamped["takeHome"], one["takeHome"])
        self.assertGreater(clamped["annualEx"], 0.0)
        cmp = T.compare_payg_contractor(120000, 800, -10, 0, FY)
        self.assertEqual(cmp["days"], 1.0)
        self.assertGreaterEqual(cmp["contractor"]["annualEx"], 0.0)


if __name__ == "__main__":
    unittest.main()
