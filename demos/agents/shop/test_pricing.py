import unittest

from app import CART
from pricing import subtotal


class PricingTest(unittest.TestCase):
    def test_subtotal_is_in_cents(self):
        self.assertEqual(subtotal(CART), 15997)  # 79.00 + 2 x 25.50 + 3 x 9.99


if __name__ == "__main__":
    unittest.main()
