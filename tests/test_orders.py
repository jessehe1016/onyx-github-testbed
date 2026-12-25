"""Unit tests for :mod:`orderhub.orders`."""

import unittest
from decimal import Decimal

from orderhub.orders import Order, OrderError, OrderLine


class OrderTests(unittest.TestCase):
    def setUp(self):
        self.order = Order(order_id="ORD-2026-0001", customer_email="alice@example.com")
        self.order.add_line(OrderLine(sku="SKU-1001", unit_price=Decimal("199.00"), quantity=2))
        self.order.add_line(OrderLine(sku="SKU-1003", unit_price=Decimal("29.90"), quantity=1))

    def test_subtotal_and_total(self):
        self.order.discount = Decimal("20.00")
        self.order.shipping_fee = Decimal("12.00")
        self.assertEqual(self.order.subtotal, Decimal("427.90"))
        self.assertEqual(self.order.total, Decimal("419.90"))

    def test_new_order_is_pending_and_records_history(self):
        self.assertEqual(self.order.status, "pending")
        self.assertEqual(len(self.order.history), 1)
        self.assertIn("created:pending", self.order.history[0])

    def test_add_line_is_rejected_after_payment(self):
        self.order.transition("paid")
        with self.assertRaises(OrderError):
            self.order.add_line(OrderLine(sku="SKU-1002", unit_price=Decimal("329.00"), quantity=1))

    def test_happy_path_transitions(self):
        for status in ("paid", "shipped", "delivered", "refunded"):
            self.order.transition(status)
        self.assertEqual(self.order.status, "refunded")

    def test_pending_order_can_be_cancelled(self):
        self.order.cancel("customer changed mind")
        self.assertEqual(self.order.status, "cancelled")
        self.assertIn("cancel reason: customer changed mind", self.order.history[-1])

    def test_paid_order_cannot_be_cancelled_directly(self):
        self.order.transition("paid")
        with self.assertRaises(OrderError):
            self.order.cancel("too late")
        self.assertEqual(self.order.status, "paid")

    def test_illegal_transition_raises(self):
        with self.assertRaises(OrderError):
            self.order.transition("shipped")

    def test_unknown_status_raises(self):
        with self.assertRaises(OrderError):
            self.order.transition("archived")

    def test_invalid_email_is_rejected(self):
        with self.assertRaises(OrderError):
            Order(order_id="ORD-2026-0002", customer_email="not-an-email")

    def test_audit_entry_contains_order_and_status(self):
        entry = self.order.audit_entry()
        self.assertIn("order=ORD-2026-0001", entry)
        self.assertIn("status=pending", entry)

    def test_to_dict_is_json_friendly(self):
        data = self.order.to_dict()
        self.assertEqual(data["order_id"], "ORD-2026-0001")
        self.assertEqual(data["total"], "427.90")
        self.assertEqual(len(data["lines"]), 2)


if __name__ == "__main__":
    unittest.main()
