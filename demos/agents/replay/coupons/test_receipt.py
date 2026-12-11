import unittest
from datetime import date

from app import CART
from checkout import checkout
from receipt import money, receipt

DEC_1 = date(2026, 12, 1)


class ReceiptTest(unittest.TestCase):
    def test_money(self):
        self.assertEqual(money(123456), "1,234.56")

    def test_receipt_with_a_coupon(self):
        text = receipt(CART, checkout(CART, "WINTER25", DEC_1), "Nexoma Demo Shop")
        self.assertEqual(text.splitlines()[0], "Nexoma Demo Shop (USD)")
        self.assertIn("Coupon WINTER25", text)
        self.assertTrue(text.splitlines()[-1].endswith("129.58"))

    def test_rejected_coupon_note_is_printed(self):
        text = receipt(CART, checkout(CART, "FREEGIFT", DEC_1))
        self.assertIn("Note: FREEGIFT expired on Jun 30, 2026", text)

    def test_rows_line_up(self):
        text = receipt(CART, checkout(CART, today=DEC_1))
        self.assertEqual({len(line) for line in text.splitlines()[1:]}, {32})


if __name__ == "__main__":
    unittest.main()
