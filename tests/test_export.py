"""Tests for the draft CSV export feature (issue #6, draft PR)."""

import csv
import io
import os
import tempfile
import unittest
from decimal import Decimal

from orderhub.export import EXPORT_COLUMNS, export_orders_csv, mask_email, orders_to_csv
from orderhub.orders import Order, OrderLine


class ExportCsvDraftTests(unittest.TestCase):
    def setUp(self):
        self.order = Order(order_id="ORD-2026-0001", customer_email="alice@example.com")
        self.order.add_line(OrderLine(sku="SKU-1001", unit_price=Decimal("199.00"), quantity=2))
        self.order.discount = Decimal("59.70")
        self.order.shipping_fee = Decimal("12.00")

    def test_header_matches_export_columns(self):
        rows = list(csv.reader(io.StringIO(orders_to_csv([]))))
        self.assertEqual(rows, [EXPORT_COLUMNS])

    def test_row_values(self):
        rows = list(csv.reader(io.StringIO(orders_to_csv([self.order]))))
        self.assertEqual(len(rows), 2)
        row = dict(zip(rows[0], rows[1]))
        self.assertEqual(row["order_id"], "ORD-2026-0001")
        self.assertEqual(row["status"], "pending")
        self.assertEqual(row["subtotal"], "398.00")
        self.assertEqual(row["discount"], "59.70")
        self.assertEqual(row["shipping_fee"], "12.00")
        self.assertEqual(row["total"], "350.30")

    def test_email_is_masked_by_default(self):
        rows = list(csv.reader(io.StringIO(orders_to_csv([self.order]))))
        row = dict(zip(rows[0], rows[1]))
        self.assertEqual(row["customer_email"], "a***@example.com")

    def test_masking_can_be_disabled_explicitly(self):
        rows = list(csv.reader(io.StringIO(orders_to_csv([self.order], mask=False))))
        row = dict(zip(rows[0], rows[1]))
        self.assertEqual(row["customer_email"], "alice@example.com")

    def test_mask_email_helper(self):
        self.assertEqual(mask_email("bob@shop.example"), "b***@shop.example")
        self.assertEqual(mask_email("invalid"), "***")

    def test_export_to_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "orders.csv")
            content = export_orders_csv([self.order], path=path)
            with open(path, "r", encoding="utf-8", newline="") as handle:
                self.assertEqual(handle.read(), content)
            self.assertIn("ORD-2026-0001", content)
            self.assertNotIn("alice@example.com", content)


if __name__ == "__main__":
    unittest.main()
