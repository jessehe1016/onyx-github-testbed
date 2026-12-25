"""Unit tests for :mod:`orderhub.catalog`."""

import unittest
from decimal import Decimal

from orderhub.catalog import Catalog, CatalogError, Product


class CatalogTests(unittest.TestCase):
    def setUp(self):
        self.catalog = Catalog(
            [
                Product(sku="sku-1001", name="Wireless Earbuds", price=Decimal("199.00"), category="audio"),
                Product(sku="SKU-1002", name="Mechanical Keyboard", price=Decimal("329.00"), category="accessories"),
                Product(sku="SKU-1003", name="USB-C Cable 1m", price=Decimal("29.90"), category="accessories"),
            ]
        )

    def test_sku_is_normalised_to_uppercase(self):
        self.assertIn("SKU-1001", self.catalog)
        self.assertEqual(self.catalog.get(" sku-1001 ").name, "Wireless Earbuds")

    def test_duplicate_sku_is_rejected(self):
        with self.assertRaises(CatalogError):
            self.catalog.add(Product(sku="sku-1001", name="Duplicate", price=Decimal("1.00")))

    def test_negative_or_zero_price_is_rejected(self):
        with self.assertRaises(CatalogError):
            self.catalog.add(Product(sku="SKU-9000", name="Free Sample", price=Decimal("0")))

    def test_ascii_slug(self):
        product = self.catalog.get("SKU-1003")
        self.assertEqual(product.slug, "usb-c-cable-1m")

    def test_search_matches_sku_and_name_case_insensitively(self):
        self.assertEqual([p.sku for p in self.catalog.search("keyboard")], ["SKU-1002"])
        self.assertEqual([p.sku for p in self.catalog.search("sku-1003")], ["SKU-1003"])
        self.assertEqual(self.catalog.search("   "), [])

    def test_list_active_filters_by_category(self):
        accessories = self.catalog.list_active(category="accessories")
        self.assertEqual([p.sku for p in accessories], ["SKU-1002", "SKU-1003"])

    def test_deactivate_hides_product_from_active_list(self):
        self.catalog.deactivate("SKU-1002")
        self.assertEqual([p.sku for p in self.catalog.list_active()], ["SKU-1001", "SKU-1003"])
        self.assertEqual(len(self.catalog), 3)

    def test_unknown_sku_raises_key_error(self):
        with self.assertRaises(KeyError):
            self.catalog.get("SKU-404")


if __name__ == "__main__":
    unittest.main()
