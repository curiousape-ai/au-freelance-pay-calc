"""GST inclusive and exclusive contractor splits at 10%."""
import unittest

from helpers import *  # noqa: F401
import taxlib as T

FY = "2025-26"


class GstTests(unittest.TestCase):
    def test_exclusive_day_rate_adds_gst(self):
        r = T.calculate("day", 800, 220, False, 0, FY)
        self.assertAlmostEqual(r["dayEx"], 800.0)
        self.assertAlmostEqual(r["dayIncl"], 880.0)
        self.assertAlmostEqual(r["annualEx"], 176000.0)
        self.assertAlmostEqual(r["annualGst"], 17600.0)
        self.assertAlmostEqual(r["annualIncl"], 193600.0)

    def test_inclusive_day_rate_strips_gst_before_tax(self):
        r = T.calculate("day", 880, 220, True, 0, FY)
        self.assertAlmostEqual(r["dayEx"], 800.0)
        self.assertAlmostEqual(r["annualEx"], 176000.0)
        self.assertAlmostEqual(r["tax"], 46458.0)
        self.assertAlmostEqual(r["takeHome"], 126022.0)

    def test_inclusive_800_matches_prior_verified_snapshot(self):
        r = T.calculate("day", 800, 220, True, 0, FY)
        self.assertAlmostEqual(r["annualEx"], 160000.0)
        self.assertAlmostEqual(r["tax"], 40538.0)
        self.assertAlmostEqual(r["medicare"], 3200.0)
        self.assertAlmostEqual(r["takeHome"], 116262.0)

    def test_employee_salary_ignores_gst_toggle(self):
        r = T.calculate("employee", 80000, 220, True, 0, FY)
        self.assertEqual(r["annualGst"], 0.0)
        self.assertAlmostEqual(r["annualEx"], 80000.0)
        self.assertFalse(r["gstInclusive"])

    def test_gst_registration_threshold_is_75000(self):
        self.assertEqual(T.CONFIG["gst_registration_threshold"], 75000)
        under = T.calculate("day", 300, 220, False, 0, FY)
        over = T.calculate("day", 400, 220, False, 0, FY)
        self.assertLess(under["annualEx"], 75000)
        self.assertGreaterEqual(over["annualEx"], 75000)


if __name__ == "__main__":
    unittest.main()
