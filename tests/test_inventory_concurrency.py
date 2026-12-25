"""Regression tests for issue #2: concurrent reservations must never oversell."""

import threading
import time
import unittest
from decimal import Decimal

from orderhub.catalog import Catalog, Product
from orderhub.inventory import Inventory, InventoryError


class InventoryConcurrencyRegressionTests(unittest.TestCase):
    def setUp(self):
        catalog = Catalog(
            [Product(sku="SKU-1042", name="Wireless Earbuds Pro", price=Decimal("299.00"))]
        )
        self.inventory = Inventory(catalog)
        # Widen the race window between the availability check and the write:
        # without the lock both threads pass the check while one sleeps.
        self.inventory._post_check_hook = lambda: time.sleep(0.05)

    def _reserve_concurrently(self, sku, quantity, workers):
        start = threading.Event()
        outcomes = []
        lock = threading.Lock()

        def worker():
            start.wait()
            try:
                self.inventory.reserve(sku, quantity)
                outcome = "ok"
            except InventoryError:
                outcome = "rejected"
            with lock:
                outcomes.append(outcome)

        threads = [threading.Thread(target=worker) for _ in range(workers)]
        for t in threads:
            t.start()
        start.set()
        for t in threads:
            t.join()
        return outcomes

    def test_two_threads_competing_for_last_unit(self):
        self.inventory.set_stock("SKU-1042", 1)
        outcomes = self._reserve_concurrently("SKU-1042", 1, workers=2)
        self.assertEqual(outcomes.count("ok"), 1)
        self.assertEqual(outcomes.count("rejected"), 1)
        snapshot = self.inventory.snapshot()["SKU-1042"]
        self.assertEqual(snapshot, {"on_hand": 1, "reserved": 1, "available": 0})

    def test_many_threads_never_push_available_below_zero(self):
        self.inventory.set_stock("SKU-1042", 3)
        outcomes = self._reserve_concurrently("SKU-1042", 1, workers=10)
        self.assertEqual(outcomes.count("ok"), 3)
        self.assertEqual(outcomes.count("rejected"), 7)
        snapshot = self.inventory.snapshot()["SKU-1042"]
        self.assertEqual(snapshot["reserved"], 3)
        self.assertEqual(snapshot["available"], 0)
        self.assertGreaterEqual(snapshot["available"], 0)


if __name__ == "__main__":
    unittest.main()
