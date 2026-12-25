"""Regression tests for issue #5: unicode-aware product slugs."""

import unittest
from decimal import Decimal

from orderhub.catalog import Product


def make(name: str) -> Product:
    return Product(sku="SKU-0001", name=name, price=Decimal("9.90"))


class CatalogSlugRegressionTests(unittest.TestCase):
    def test_ascii_name_is_unchanged(self):
        self.assertEqual(make("Wireless Earbuds").slug, "wireless-earbuds")
        self.assertEqual(make("USB-C Cable 1m").slug, "usb-c-cable-1m")

    def test_accents_are_folded_to_ascii(self):
        self.assertEqual(make("Café Mug").slug, "cafe-mug")
        self.assertEqual(make("Crème Brûlée Set").slug, "creme-brulee-set")

    def test_pure_chinese_name_gets_stable_hash_slug(self):
        self.assertEqual(make("无线耳机").slug, "item-9b00e000")
        self.assertEqual(make("机械键盘").slug, "item-50722197")
        self.assertEqual(make("咖啡杯").slug, "item-163f3e2c")

    def test_mixed_name_keeps_ascii_part_and_drops_cjk(self):
        self.assertEqual(make("USB-C 数据线 1m").slug, "usb-c-1m")

    def test_slug_never_empty(self):
        for name in ("无线耳机", "纯中文名称", "!!!", "   ", "日本語の商品"):
            with self.subTest(name=name):
                self.assertTrue(make(name).slug)

    def test_slug_is_deterministic(self):
        self.assertEqual(make("无线耳机").slug, make("无线耳机").slug)

    def test_slug_is_lowercase_and_hyphen_only(self):
        slug = make("  Limited   Edition -- T-Shirt  ").slug
        self.assertEqual(slug, "limited-edition-t-shirt")


if __name__ == "__main__":
    unittest.main()
