"""HELP/HECS marginal repayments from FY2025-26.

ATO table for 2025-26:
  $0 – $67,000 nil
  $67,001 – $125,000 15c per $1 over $67,000
  $125,001 – $179,285 $8,700 plus 17c per $1 over $125,000
  $179,286 and over 10% of repayment income
https://www.ato.gov.au/tax-rates-and-codes/study-and-training-support-loans-rates-and-repayment-thresholds
"""
import unittest

from helpers import *  # noqa: F401
import taxlib as T

FY = "2025-26"


class HelpRepaymentTests(unittest.TestCase):
    def test_nil_at_or_below_threshold(self):
        self.assertEqual(T.help_repayment(0, FY), 0.0)
        self.assertEqual(T.help_repayment(67000, FY), 0.0)

    def test_fifteen_cents_in_lower_band(self):
        self.assertAlmostEqual(T.help_repayment(67001, FY), 0.15)
        self.assertAlmostEqual(T.help_repayment(80000, FY), 1950.0)
        self.assertAlmostEqual(T.help_repayment(125000, FY), 8700.0)

    def test_seventeen_cents_above_upper_threshold(self):
        self.assertAlmostEqual(T.help_repayment(125001, FY), 8700.17)
        # $8,700 plus 17c for each $1 over $125,000.
        self.assertAlmostEqual(T.help_repayment(176000, FY), 17370.0)

    def test_ten_percent_cap(self):
        self.assertAlmostEqual(T.help_repayment(179286, FY), 17928.60)
        self.assertAlmostEqual(T.help_repayment(200000, FY), 20000.0)

    def test_help_reduces_take_home_only_when_selected(self):
        without = T.calculate("day", 800, 220, False, 0, FY, False)
        with_help = T.calculate("day", 800, 220, False, 0, FY, True)
        self.assertEqual(without["helpRepayment"], 0.0)
        self.assertAlmostEqual(with_help["helpRepayment"], 17370.0)
        self.assertAlmostEqual(with_help["takeHome"], without["takeHome"] - 17370.0)


if __name__ == "__main__":
    unittest.main()
