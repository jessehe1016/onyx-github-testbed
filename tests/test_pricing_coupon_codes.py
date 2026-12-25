"""Regression tests for issue #9: coupon codes are case-insensitive."""

import unittest
from decimal import Decimal

from orderhub.pricing import Coupon, PricingEngine, PricingError


class CouponCodeNormalisationTests(unittest.TestCase):
    def setUp(self):
        self.engine = PricingEngine([Coupon(code="SAVE15", percent_off=15)])

    def test_lowercase_code_is_accepted(self):
        discount, payable = self.engine.apply_coupon(Decimal("100.00"), "save15")
        self.assertEqual(discount, Decimal("15.00"))
        self.assertEqual(payable, Decimal("85.00"))

    def test_mixed_case_and_surrounding_spaces_are_accepted(self):
        discount, _ = self.engine.apply_coupon(Decimal("100.00"), "  SaVe15  ")
        self.assertEqual(discount, Decimal("15.00"))

    def test_coupon_registered_in_lowercase_is_redeemable_in_uppercase(self):
        engine = PricingEngine([Coupon(code="spring10", percent_off=10)])
        discount, _ = engine.apply_coupon(Decimal("50.00"), "SPRING10")
        self.assertEqual(discount, Decimal("5.00"))

    def test_quote_accepts_lowercase_coupon_code(self):
        quote = self.engine.quote([(Decimal("199.00"), 1)], coupon_code="save15")
        self.assertEqual(quote["discount"], Decimal("29.85"))

    def test_unknown_code_still_raises_with_original_spelling(self):
        with self.assertRaises(PricingError) as ctx:
            self.engine.apply_coupon(Decimal("100.00"), "Save99")
        self.assertIn("Save99", str(ctx.exception))


if __name__ == "__main__":
    unittest.main()
