"""FY2026-27 resident rates and HELP thresholds.

ATO 2026-27 resident table uses 15% from $18,201 and bases
$4,020 / $31,020 / $51,370. HELP thresholds are $69,528 and $129,717.
"""
import unittest

from helpers import *  # noqa: F401
import taxlib as T

FY = "2026-27"


class Fy202627Tests(unittest.TestCase):
    def test_fifteen_cent_bracket_and_bases(self):
        self.assertEqual(T.income_tax(18200, FY), 0.0)
        self.assertAlmostEqual(T.income_tax(18201, FY), 0.15)
        self.assertAlmostEqual(T.income_tax(45000, FY), 4020.0)
        self.assertAlmostEqual(T.income_tax(135000, FY), 31020.0)
        self.assertAlmostEqual(T.income_tax(190000, FY), 51370.0)

    def test_800_day_rate_default_year_snapshot(self):
        r = T.calculate("day", 800, 220, False, 0, FY)
        self.assertAlmostEqual(r["tax"], 46190.0)
        self.assertAlmostEqual(r["medicare"], 3520.0)
        self.assertAlmostEqual(r["takeHome"], 126290.0)

    def test_help_nil_until_2026_27_threshold(self):
        self.assertEqual(T.help_repayment(69528, FY), 0.0)
        self.assertAlmostEqual(T.help_repayment(69529, FY), 0.15)
        lower_band = (129717 - 69528) * 0.15
        self.assertAlmostEqual(T.help_repayment(129717, FY), lower_band)
        self.assertAlmostEqual(
            T.help_repayment(129718, FY),
            lower_band + 0.17,
        )

    def test_year_switch_changes_tax_not_medicare_full_levy(self):
        old = T.calculate("day", 800, 220, False, 0, "2025-26")
        new = T.calculate("day", 800, 220, False, 0, FY)
        self.assertGreater(old["tax"], new["tax"])
        self.assertAlmostEqual(old["medicare"], new["medicare"])
        self.assertEqual(T.CONFIG["default_fy"], "2026-27")


if __name__ == "__main__":
    unittest.main()
