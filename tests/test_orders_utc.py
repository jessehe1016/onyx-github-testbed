"""Regression tests for issue #14: order timestamps must use UTC."""

import unittest
from datetime import datetime, timedelta, timezone

from orderhub.orders import Order


class OrderUtcTimestampRegressionTests(unittest.TestCase):
    def test_created_at_defaults_to_utc_aware_datetime(self):
        before = datetime.now(timezone.utc)
        order = Order(order_id="ORD-2026-1001", customer_email="alice@example.com")
        after = datetime.now(timezone.utc)
        self.assertIsNotNone(order.created_at.tzinfo)
        self.assertEqual(order.created_at.utcoffset(), timedelta(0))
        self.assertLessEqual(order.created_at - before, timedelta(seconds=5))
        self.assertGreaterEqual(order.created_at, before)
        self.assertLessEqual(order.created_at, after)

    def test_created_history_entry_uses_utc_offset(self):
        order = Order(order_id="ORD-2026-1002", customer_email="alice@example.com")
        self.assertTrue(order.history[0].startswith(order.created_at.isoformat()))
        self.assertIn("+00:00 created:pending", order.history[0])

    def test_transition_history_uses_utc(self):
        order = Order(order_id="ORD-2026-1003", customer_email="alice@example.com")
        order.transition("paid")
        self.assertIn("+00:00 pending->paid", order.history[-1])

    def test_to_dict_serialises_offset(self):
        order = Order(order_id="ORD-2026-1004", customer_email="alice@example.com")
        data = order.to_dict()
        self.assertTrue(str(data["created_at"]).endswith("+00:00"))

    def test_explicit_created_at_is_preserved(self):
        fixed = datetime(2026, 12, 1, 8, 30, tzinfo=timezone.utc)
        order = Order(order_id="ORD-2026-1005", customer_email="alice@example.com", created_at=fixed)
        self.assertEqual(order.created_at, fixed)
        self.assertEqual(order.to_dict()["created_at"], "2026-12-01T08:30:00+00:00")


if __name__ == "__main__":
    unittest.main()
