"""Unit tests for :mod:`orderhub.inventory`."""

import unittest
from decimal import Decimal

from orderhub.catalog import Catalog, Product
from orderhub.inventory import Inventory, InventoryError


class InventoryTests(unittest.TestCase):
    def setUp(self):
        self.catalog = Catalog(
            [
                Product(sku="SKU-1001", name="Wireless Earbuds", price=Decimal("199.00")),
                Product(sku="SKU-1002", name="Mechanical Keyboard", price=Decimal("329.00")),
            ]
        )
        self.inventory = Inventory(self.catalog)
        self.inventory.set_stock("SKU-1001", 10)
        self.inventory.set_stock("SKU-1002", 3)

    def test_set_stock_requires_known_sku(self):
        with self.assertRaises(KeyError):
            self.inventory.set_stock("SKU-404", 5)

    def test_set_stock_rejects_negative_quantity(self):
        with self.assertRaises(InventoryError):
            self.inventory.set_stock("SKU-1001", -1)

    def test_reserve_decrements_available(self):
        item = self.inventory.reserve("SKU-1001", 4)
        self.assertEqual(item.reserved, 4)
        self.assertEqual(item.available, 6)

    def test_reserve_more_than_available_raises(self):
        with self.assertRaises(InventoryError):
            self.inventory.reserve("SKU-1002", 4)
        self.assertEqual(self.inventory.get_item("SKU-1002").available, 3)

    def test_release_returns_units_to_available(self):
        self.inventory.reserve("SKU-1001", 4)
        self.inventory.release("SKU-1001", 2)
        self.assertEqual(self.inventory.get_item("SKU-1001").available, 8)

    def test_release_more_than_reserved_raises(self):
        self.inventory.reserve("SKU-1001", 1)
        with self.assertRaises(InventoryError):
            self.inventory.release("SKU-1001", 2)

    def test_commit_moves_reserved_units_out_of_stock(self):
        self.inventory.reserve("SKU-1001", 4)
        self.inventory.commit("SKU-1001", 4)
        snapshot = self.inventory.snapshot()["SKU-1001"]
        self.assertEqual(snapshot, {"on_hand": 6, "reserved": 0, "available": 6})

    def test_low_stock_uses_default_threshold(self):
        # SKU-1002 has 3 available, SKU-1001 has 10 available.
        self.assertEqual([i.sku for i in self.inventory.low_stock()], ["SKU-1002"])


if __name__ == "__main__":
    unittest.main()
