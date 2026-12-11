import unittest
from datetime import date

from app import CART
from checkout import checkout

DEC_1 = date(2026, 12, 1)
SMALL = [("Mouse", 2550, 2)]  # 51.00: under the $100 automatic discount


class CheckoutTest(unittest.TestCase):
    def test_no_coupon_uses_the_automatic_discount(self):
        order = checkout(CART, today=DEC_1)
        self.assertEqual((order.subtotal, order.saving, order.tax, order.total), (15997, 1599, 1152, 15550))
        self.assertEqual(order.saving_label, "Discount 10%")
        self.assertIsNone(order.coupon)

    def test_bigger_coupon_wins(self):
        order = checkout(CART, "WINTER25", DEC_1)
        self.assertEqual((order.coupon, order.saving, order.total), ("WINTER25", 3999, 12958))

    def test_smaller_coupon_keeps_the_discount(self):
        order = checkout(CART, "SAVE5", DEC_1)
        self.assertEqual((order.coupon, order.saving), (None, 1599))
        self.assertIn("saves less than your automatic discount", order.note)

    def test_coupon_on_a_small_order(self):
        order = checkout(SMALL, "SAVE5", DEC_1)
        self.assertEqual((order.coupon, order.saving, order.tax, order.total), ("SAVE5", 500, 368, 4968))

    def test_rejected_coupon_explains_why(self):
        order = checkout(CART, "FREEGIFT", DEC_1)
        self.assertIsNone(order.coupon)
        self.assertEqual(order.note, "FREEGIFT expired on Jun 30, 2026")

    def test_empty_cart(self):
        with self.assertRaisesRegex(ValueError, "empty"):
            checkout([], today=DEC_1)

    def test_bad_cart_line(self):
        with self.assertRaisesRegex(ValueError, "Bad cart line"):
            checkout([("Ghost", 100, 0)], today=DEC_1)


if __name__ == "__main__":
    unittest.main()
