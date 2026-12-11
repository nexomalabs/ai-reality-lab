import unittest
from datetime import date

from coupons import CATALOG, Coupon, CouponError, amount_off, apply, check, find

DEC_1 = date(2026, 12, 1)


class FindTest(unittest.TestCase):
    def test_codes_ignore_case_and_spaces(self):
        self.assertEqual(find(" save5 ").code, "SAVE5")

    def test_unknown_code(self):
        with self.assertRaisesRegex(CouponError, "Unknown coupon code: NOPE"):
            find("NOPE")


class CheckTest(unittest.TestCase):
    def test_valid_coupon_passes(self):
        check(CATALOG["SAVE5"], 6000, DEC_1)

    def test_min_spend(self):
        with self.assertRaisesRegex(CouponError, r"at least \$50.00"):
            check(CATALOG["SAVE5"], 4999, DEC_1)

    def test_expired(self):
        with self.assertRaisesRegex(CouponError, "FREEGIFT expired on Jun 30, 2026"):
            check(CATALOG["FREEGIFT"], 20000, DEC_1)

    def test_not_expired_yet(self):
        check(CATALOG["WINTER25"], 20000, DEC_1)

    def test_first_order_only(self):
        with self.assertRaisesRegex(CouponError, "first order only"):
            check(CATALOG["WELCOME10"], 1000, DEC_1, first_order=False)
        check(CATALOG["WELCOME10"], 1000, DEC_1, first_order=True)

    def test_bad_percent(self):
        with self.assertRaisesRegex(CouponError, "between 1 and 100"):
            check(Coupon("BROKEN", "percent", 150), 1000, DEC_1)

    def test_unknown_type(self):
        with self.assertRaisesRegex(CouponError, "unknown coupon type"):
            check(Coupon("ODD", "bogo", 1), 1000, DEC_1)


class AmountOffTest(unittest.TestCase):
    def test_percent(self):
        self.assertEqual(amount_off(CATALOG["WINTER25"], 15997), 3999)

    def test_fixed(self):
        self.assertEqual(amount_off(CATALOG["SAVE5"], 6000), 500)

    def test_never_more_than_the_order(self):
        self.assertEqual(amount_off(Coupon("BIG", "fixed", 9000), 4000), 4000)

    def test_apply_returns_coupon_and_cents(self):
        coupon, off = apply("winter25", 20000, DEC_1)
        self.assertEqual((coupon.code, off), ("WINTER25", 5000))


if __name__ == "__main__":
    unittest.main()
