"""Tests for the coupon stacking proposal (issue #3, open PR)."""

import unittest
from decimal import Decimal

from orderhub.pricing import Coupon, MAX_STACKED_COUPONS, PricingEngine, PricingError


class CouponStackingProposalTests(unittest.TestCase):
    def setUp(self):
        self.engine = PricingEngine(
            [
                Coupon(code="SAVE15", percent_off=15, min_subtotal=Decimal("100.00")),
                Coupon(code="SAVE10", percent_off=10),
                Coupon(code="MINUS20", amount_off=Decimal("20.00")),
                Coupon(code="MINUS5", amount_off=Decimal("5.00")),
                Coupon(code="EXPIRED", percent_off=50, active=False),
            ]
        )

    def test_percent_then_amount(self):
        discount, payable = self.engine.apply_coupons(Decimal("200.00"), ["SAVE15", "MINUS20"])
        self.assertEqual(discount, Decimal("50.00"))
        self.assertEqual(payable, Decimal("150.00"))

    def test_amount_then_percent_order_matters(self):
        discount, payable = self.engine.apply_coupons(Decimal("200.00"), ["MINUS20", "SAVE15"])
        self.assertEqual(discount, Decimal("47.00"))
        self.assertEqual(payable, Decimal("153.00"))

    def test_codes_are_case_insensitive_when_stacked(self):
        discount, payable = self.engine.apply_coupons(Decimal("200.00"), ["save15", " minus20 "])
        self.assertEqual((discount, payable), (Decimal("50.00"), Decimal("150.00")))

    def test_minimum_subtotal_is_checked_against_running_total(self):
        # 110 - 20 = 90, below SAVE15's 100 minimum -> rejected
        with self.assertRaises(PricingError):
            self.engine.apply_coupons(Decimal("110.00"), ["MINUS20", "SAVE15"])

    def test_duplicate_codes_are_rejected(self):
        with self.assertRaises(PricingError):
            self.engine.apply_coupons(Decimal("200.00"), ["SAVE15", "save15"])

    def test_at_most_three_coupons(self):
        self.assertEqual(MAX_STACKED_COUPONS, 3)
        with self.assertRaises(PricingError):
            self.engine.apply_coupons(
                Decimal("300.00"), ["SAVE15", "SAVE10", "MINUS20", "MINUS5"]
            )

    def test_empty_stack_is_rejected(self):
        with self.assertRaises(PricingError):
            self.engine.apply_coupons(Decimal("200.00"), [])

    def test_inactive_coupon_in_stack_raises(self):
        with self.assertRaises(PricingError):
            self.engine.apply_coupons(Decimal("200.00"), ["SAVE15", "EXPIRED"])

    def test_total_discount_never_exceeds_subtotal(self):
        discount, payable = self.engine.apply_coupons(Decimal("20.00"), ["MINUS20", "SAVE10"])
        self.assertEqual(discount, Decimal("20.00"))
        self.assertEqual(payable, Decimal("0.00"))

    def test_components_reconcile(self):
        subtotal = Decimal("258.80")
        discount, payable = self.engine.apply_coupons(subtotal, ["SAVE10", "MINUS5"])
        self.assertEqual(subtotal - discount, payable)


if __name__ == "__main__":
    unittest.main()
