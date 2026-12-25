"""Regression tests for issue #1: coupon discounts must be rounded to cents."""

import unittest
from decimal import Decimal

from orderhub.pricing import Coupon, PricingEngine


class PricingRoundingRegressionTests(unittest.TestCase):
    def setUp(self):
        self.engine = PricingEngine([Coupon(code="SAVE15", percent_off=15), Coupon(code="SAVE10", percent_off=10)])

    def test_percent_discount_is_rounded_half_up_to_cents(self):
        # 33.33 * 15% = 4.9995 -> 5.00 (ROUND_HALF_UP)
        discount, payable = self.engine.apply_coupon(Decimal("33.33"), "SAVE15")
        self.assertEqual(discount, Decimal("5.00"))
        self.assertEqual(payable, Decimal("28.33"))
        self.assertEqual(payable, Decimal("33.33") - discount)

    def test_discount_ending_in_half_cent_rounds_up(self):
        # 10.05 * 10% = 1.005 -> 1.01
        discount, payable = self.engine.apply_coupon(Decimal("10.05"), "SAVE10")
        self.assertEqual(discount, Decimal("1.01"))
        self.assertEqual(payable, Decimal("9.04"))

    def test_quote_components_always_reconcile(self):
        quote = self.engine.quote([(Decimal("10.05"), 1)], coupon_code="SAVE10")
        self.assertEqual(quote["discount"], Decimal("1.01"))
        self.assertEqual(quote["subtotal"] - quote["discount"], quote["total"])

    def test_discount_never_has_more_than_two_decimals(self):
        discount, _ = self.engine.apply_coupon(Decimal("199.00"), "SAVE15")
        self.assertEqual(discount.as_tuple().exponent, -2)
        self.assertEqual(discount, Decimal("29.85"))


if __name__ == "__main__":
    unittest.main()
