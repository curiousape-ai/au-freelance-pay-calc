"""Medicare levy and single low-income shade.

FY2025-26 single thresholds: lower $28,011, upper $35,013.
ATO example: Angie, taxable income $29,000, levy $98.90.
https://www.ato.gov.au/individuals-and-families/medicare-and-private-health-insurance/medicare-levy/medicare-levy-reduction/medicare-levy-reduction-for-low-income-earners
"""
import unittest

from helpers import *  # noqa: F401
import taxlib as T


class MedicareLevyTests(unittest.TestCase):
    def test_no_levy_at_or_below_lower_threshold(self):
        for fy in ("2025-26", "2026-27"):
            self.assertEqual(T.medicare_levy(0, fy), 0.0)
            self.assertEqual(T.medicare_levy(28011, fy), 0.0)

    def test_shade_starts_above_lower_threshold(self):
        self.assertAlmostEqual(T.medicare_levy(28012, "2025-26"), 0.10)

    def test_ato_angie_example(self):
        self.assertAlmostEqual(T.medicare_levy(29000, "2025-26"), 98.90)

    def test_shade_applies_at_upper_threshold(self):
        # (35013 - 28011) * 10% = 700.20, which is below 2% of $35,013.
        self.assertAlmostEqual(T.medicare_levy(35013, "2025-26"), 700.20)

    def test_full_levy_above_upper_threshold(self):
        self.assertAlmostEqual(T.medicare_levy(35014, "2025-26"), 700.28)
        self.assertAlmostEqual(T.medicare_levy(80000, "2025-26"), 1600.0)
        self.assertAlmostEqual(T.medicare_levy(176000, "2025-26"), 3520.0)

    def test_shade_is_capped_at_two_percent(self):
        levy = T.medicare_levy(35012, "2025-26")
        self.assertLessEqual(levy, 35012 * 0.02)
        self.assertAlmostEqual(levy, 700.10)


if __name__ == "__main__":
    unittest.main()
