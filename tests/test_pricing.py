"""Unit tests for :mod:`orderhub.pricing` (baseline behaviour)."""

import unittest
from datetime import date
from decimal import Decimal

from orderhub.pricing import Coupon, PricingEngine, PricingError


class CouponValidationTests(unittest.TestCase):
    def test_coupon_requires_exactly_one_discount_kind(self):
        with self.assertRaises(PricingError):
            Coupon(code="EMPTY")
        with self.assertRaises(PricingError):
            Coupon(code="BOTH", percent_off=10, amount_off=Decimal("5.00"))

    def test_percent_off_must_be_between_1_and_100(self):
        with self.assertRaises(PricingError):
            Coupon(code="BAD", percent_off=0)
        with self.assertRaises(PricingError):
            Coupon(code="BAD", percent_off=101)

    def test_amount_off_must_be_positive(self):
        with self.assertRaises(PricingError):
            Coupon(code="BAD", amount_off=Decimal("0"))

    def test_is_active_on_respects_inclusive_window(self):
        coupon = Coupon(
            code="SPRING",
            percent_off=10,
            valid_from=date(2026, 3, 1),
            valid_until=date(2026, 3, 31),
        )
        self.assertFalse(coupon.is_active_on(date(2026, 2, 28)))
        self.assertTrue(coupon.is_active_on(date(2026, 3, 1)))
        self.assertTrue(coupon.is_active_on(date(2026, 3, 31)))
        self.assertFalse(coupon.is_active_on(date(2026, 4, 1)))


class PricingEngineTests(unittest.TestCase):
    def setUp(self):
        self.engine = PricingEngine(
            [
                Coupon(code="SAVE15", percent_off=15, min_subtotal=Decimal("100.00")),
                Coupon(code="MINUS20", amount_off=Decimal("20.00")),
                Coupon(code="INACTIVE", percent_off=5, active=False),
            ]
        )

    def test_subtotal_sums_unit_price_times_quantity(self):
        self.assertEqual(
            self.engine.subtotal([(Decimal("199.00"), 1), (Decimal("29.90"), 2)]),
            Decimal("258.80"),
        )

    def test_subtotal_rejects_non_positive_quantity(self):
        with self.assertRaises(PricingError):
            self.engine.subtotal([(Decimal("10.00"), 0)])

    def test_fixed_amount_coupon(self):
        discount, payable = self.engine.apply_coupon(Decimal("80.00"), "MINUS20")
        self.assertEqual(discount, Decimal("20.00"))
        self.assertEqual(payable, Decimal("60.00"))

    def test_fixed_amount_coupon_never_exceeds_subtotal(self):
        discount, payable = self.engine.apply_coupon(Decimal("12.50"), "MINUS20")
        self.assertEqual(discount, Decimal("12.50"))
        self.assertEqual(payable, Decimal("0.00"))

    def test_unknown_coupon_raises(self):
        with self.assertRaises(PricingError):
            self.engine.apply_coupon(Decimal("150.00"), "NOPE")

    def test_inactive_coupon_raises(self):
        with self.assertRaises(PricingError):
            self.engine.apply_coupon(Decimal("150.00"), "INACTIVE")

    def test_minimum_subtotal_is_enforced(self):
        with self.assertRaises(PricingError):
            self.engine.apply_coupon(Decimal("99.99"), "SAVE15")

    def test_quote_without_coupon_or_shipping(self):
        quote = self.engine.quote([(Decimal("199.00"), 1)])
        self.assertEqual(quote["subtotal"], Decimal("199.00"))
        self.assertEqual(quote["discount"], Decimal("0.00"))
        self.assertEqual(quote["shipping"], Decimal("0.00"))
        self.assertEqual(quote["total"], Decimal("199.00"))

    def test_quote_with_minus20_coupon(self):
        quote = self.engine.quote([(Decimal("199.00"), 1), (Decimal("29.90"), 1)], coupon_code="MINUS20")
        self.assertEqual(quote["subtotal"], Decimal("228.90"))
        self.assertEqual(quote["discount"], Decimal("20.00"))
        self.assertEqual(quote["total"], Decimal("208.90"))


if __name__ == "__main__":
    unittest.main()
