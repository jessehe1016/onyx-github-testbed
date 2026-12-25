"""Regression tests for issue #11: configurable low-stock threshold."""

import unittest
from decimal import Decimal

from orderhub.catalog import Catalog, Product
from orderhub.inventory import Inventory, InventoryError


def build_catalog():
    return Catalog(
        [
            Product(sku="SKU-1001", name="Wireless Earbuds", price=Decimal("199.00")),
            Product(sku="SKU-1002", name="Mechanical Keyboard", price=Decimal("329.00")),
            Product(sku="SKU-1003", name="USB-C Cable 1m", price=Decimal("29.90")),
        ]
    )


class LowStockThresholdRegressionTests(unittest.TestCase):
    def test_default_threshold_is_five(self):
        inventory = Inventory(build_catalog())
        self.assertEqual(inventory.low_stock_threshold, 5)

    def test_custom_threshold_flags_more_items_during_flash_sale(self):
        inventory = Inventory(build_catalog(), low_stock_threshold=20)
        inventory.set_stock("SKU-1001", 12)  # below 20 -> low
        inventory.set_stock("SKU-1002", 25)  # above 20 -> ok
        inventory.set_stock("SKU-1003", 0)   # zero -> low
        self.assertEqual([i.sku for i in inventory.low_stock()], ["SKU-1001", "SKU-1003"])

    def test_zero_threshold_only_reports_out_of_stock(self):
        inventory = Inventory(build_catalog(), low_stock_threshold=0)
        inventory.set_stock("SKU-1001", 0)
        inventory.set_stock("SKU-1002", 1)
        self.assertEqual([i.sku for i in inventory.low_stock()], ["SKU-1001"])

    def test_reserved_units_count_against_available_for_low_stock(self):
        inventory = Inventory(build_catalog(), low_stock_threshold=5)
        inventory.set_stock("SKU-1001", 8)
        inventory.reserve("SKU-1001", 3)  # available = 5 -> low
        self.assertEqual([i.sku for i in inventory.low_stock()], ["SKU-1001"])

    def test_invalid_threshold_is_rejected(self):
        for bad in (-1, 1.5, "5", True):
            with self.subTest(bad=bad):
                with self.assertRaises(InventoryError):
                    Inventory(build_catalog(), low_stock_threshold=bad)


if __name__ == "__main__":
    unittest.main()
