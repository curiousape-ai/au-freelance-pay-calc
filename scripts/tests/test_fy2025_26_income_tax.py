"""FY2025-26 Australian resident income tax, excluding Medicare.

Expected bases and rates are the ATO resident table:
https://www.ato.gov.au/tax-rates-and-codes/tax-rates-australian-residents
"""
import unittest

from helpers import *  # noqa: F401
import taxlib as T

FY = "2025-26"


class Fy202526IncomeTaxTests(unittest.TestCase):
    def test_tax_free_threshold(self):
        self.assertEqual(T.income_tax(0, FY), 0.0)
        self.assertEqual(T.income_tax(18200, FY), 0.0)

    def test_sixteen_cent_bracket(self):
        self.assertAlmostEqual(T.income_tax(18201, FY), 0.16)
        self.assertAlmostEqual(T.income_tax(45000, FY), 4288.0)

    def test_thirty_cent_bracket_base(self):
        self.assertAlmostEqual(T.income_tax(45001, FY), 4288.30)
        self.assertAlmostEqual(T.income_tax(80000, FY), 14788.0)
        self.assertAlmostEqual(T.income_tax(135000, FY), 31288.0)

    def test_thirty_seven_cent_bracket_base(self):
        self.assertAlmostEqual(T.income_tax(135001, FY), 31288.37)
        self.assertAlmostEqual(T.income_tax(176000, FY), 46458.0)
        self.assertAlmostEqual(T.income_tax(190000, FY), 51638.0)

    def test_forty_five_cent_bracket_base(self):
        self.assertAlmostEqual(T.income_tax(190001, FY), 51638.45)
        self.assertAlmostEqual(T.income_tax(200000, FY), 56138.0)

    def test_negative_taxable_income_is_treated_as_zero(self):
        self.assertEqual(T.income_tax(-100, FY), 0.0)


if __name__ == "__main__":
    unittest.main()
