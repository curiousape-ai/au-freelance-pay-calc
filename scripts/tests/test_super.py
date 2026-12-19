"""Super guarantee planning amount of 12%."""
import unittest

from helpers import *  # noqa: F401
import taxlib as T

FY = "2025-26"


class SuperTests(unittest.TestCase):
    def test_sg_rate_is_twelve_percent(self):
        self.assertEqual(T.CONFIG["sg_rate"], 0.12)

    def test_contractor_super_is_set_aside_from_ex_gst_revenue(self):
        r = T.calculate("day", 800, 220, False, 0, FY)
        self.assertAlmostEqual(r["superSetAside"], 21120.0)
        self.assertEqual(r["employerSuper"], 0.0)
        self.assertAlmostEqual(r["takeHomeAfterSuper"], r["takeHome"] - 21120.0)

    def test_employee_super_is_on_top_of_salary(self):
        r = T.calculate("employee", 80000, 220, False, 0, FY)
        self.assertAlmostEqual(r["employerSuper"], 9600.0)
        self.assertEqual(r["superSetAside"], 0.0)
        self.assertAlmostEqual(r["takeHomeAfterSuper"], r["takeHome"])
        self.assertAlmostEqual(r["takeHome"], 63612.0)

    def test_gst_inclusive_super_uses_ex_gst_revenue(self):
        r = T.calculate("day", 880, 220, True, 0, FY)
        self.assertAlmostEqual(r["superSetAside"], 21120.0)


if __name__ == "__main__":
    unittest.main()
