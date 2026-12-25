"""Regression tests for issue #12: quote total must include the shipping fee."""

import unittest
from decimal import Decimal

from orderhub.pricing import Coupon, PricingEngine, PricingError


class PricingShippingRegressionTests(unittest.TestCase):
    def setUp(self):
        self.engine = PricingEngine(
            [
                Coupon(code="SAVE15", percent_off=15, min_subtotal=Decimal("100.00")),
                Coupon(code="MINUS20", amount_off=Decimal("20.00")),
            ]
        )

    def test_shipping_fee_is_added_to_total(self):
        quote = self.engine.quote([(Decimal("199.00"), 1)], shipping_fee=Decimal("12.00"))
        self.assertEqual(quote["subtotal"], Decimal("199.00"))
        self.assertEqual(quote["discount"], Decimal("0.00"))
        self.assertEqual(quote["shipping"], Decimal("12.00"))
        self.assertEqual(quote["total"], Decimal("211.00"))

    def test_total_with_coupon_and_shipping(self):
        quote = self.engine.quote(
            [(Decimal("199.00"), 1)], coupon_code="SAVE15", shipping_fee=Decimal("12.00")
        )
        self.assertEqual(quote["discount"], Decimal("29.85"))
        self.assertEqual(quote["shipping"], Decimal("12.00"))
        self.assertEqual(quote["total"], Decimal("181.15"))

    def test_total_with_minus20_coupon_and_shipping(self):
        quote = self.engine.quote(
            [(Decimal("199.00"), 1), (Decimal("29.90"), 1)],
            coupon_code="minus20",
            shipping_fee=Decimal("8.00"),
        )
        self.assertEqual(quote["subtotal"], Decimal("228.90"))
        self.assertEqual(quote["discount"], Decimal("20.00"))
        self.assertEqual(quote["total"], Decimal("216.90"))

    def test_reconcile_formula_holds(self):
        quote = self.engine.quote([(Decimal("10.05"), 1)], shipping_fee=Decimal("6.50"))
        self.assertEqual(
            quote["subtotal"] - quote["discount"] + quote["shipping"], quote["total"]
        )

    def test_negative_shipping_fee_is_rejected(self):
        with self.assertRaises(PricingError):
            self.engine.quote([(Decimal("10.00"), 1)], shipping_fee=Decimal("-1.00"))


if __name__ == "__main__":
    unittest.main()
