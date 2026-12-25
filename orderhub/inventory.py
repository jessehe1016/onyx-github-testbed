"""Inventory module: stock levels, reservations and low-stock reporting."""

from __future__ import annotations

import threading
from dataclasses import dataclass
from typing import Dict, List

from .catalog import Catalog


class InventoryError(ValueError):
    """Raised for invalid stock operations (unknown SKU, oversell, ...)."""


@dataclass
class StockItem:
    """Stock counters for a single SKU.

    ``available`` is derived as ``on_hand - reserved``; reserved units belong
    to pending orders and are not sellable until released or committed.
    """

    sku: str
    on_hand: int = 0
    reserved: int = 0

    @property
    def available(self) -> int:
        return self.on_hand - self.reserved


class Inventory:
    """In-memory stock ledger for a :class:`~orderhub.catalog.Catalog`.

    Fixes #2: all mutating operations are serialised by a reentrant lock so
    that the availability check and the reservation write happen atomically.
    Fixes #11: the low-stock threshold is configurable per instance.
    """

    DEFAULT_LOW_STOCK_THRESHOLD = 5

    def __init__(self, catalog: Catalog, low_stock_threshold: int = DEFAULT_LOW_STOCK_THRESHOLD) -> None:
        if catalog is None:
            raise InventoryError("catalog is required")
        if isinstance(low_stock_threshold, bool) or not isinstance(low_stock_threshold, int):
            raise InventoryError("low_stock_threshold must be an integer")
        if low_stock_threshold < 0:
            raise InventoryError("low_stock_threshold must not be negative")
        self.catalog = catalog
        self._items: Dict[str, StockItem] = {}
        self._lock = threading.RLock()
        self.low_stock_threshold = low_stock_threshold

    def _post_check_hook(self) -> None:
        """Test seam called between the availability check and the write.

        Production code keeps this as a no-op. Concurrency regression tests
        override it (for example with ``time.sleep``) to widen the race
        window of :meth:`reserve` deterministically. The hook is invoked while
        the lock is held, so overriding it must not block on another thread
        that needs the same lock.
        """
        return None

    def set_stock(self, sku: str, quantity: int) -> StockItem:
        """Set the physical on-hand quantity for ``sku`` (absolute value)."""
        self.catalog.get(sku)  # validates that the SKU exists
        if quantity < 0:
            raise InventoryError("quantity must not be negative")
        with self._lock:
            item = self._items.get(sku)
            if item is None:
                item = StockItem(sku=sku)
                self._items[sku] = item
            item.on_hand = quantity
            return item

    def get_item(self, sku: str) -> StockItem:
        try:
            return self._items[sku]
        except KeyError as exc:
            raise InventoryError(f"No stock record for SKU: {sku}") from exc

    def reserve(self, sku: str, quantity: int) -> StockItem:
        """Atomically reserve ``quantity`` units for a pending order."""
        if quantity <= 0:
            raise InventoryError("reservation quantity must be positive")
        with self._lock:
            item = self._items.get(sku)
            if item is None:
                raise InventoryError(f"No stock record for SKU: {sku}")
            if item.available < quantity:
                raise InventoryError(
                    f"Insufficient stock for SKU {sku}: "
                    f"available={item.available}, requested={quantity}"
                )
            self._post_check_hook()
            item.reserved += quantity
            return item

    def release(self, sku: str, quantity: int) -> StockItem:
        """Release previously reserved units (order cancelled)."""
        if quantity <= 0:
            raise InventoryError("release quantity must be positive")
        with self._lock:
            item = self.get_item(sku)
            if item.reserved < quantity:
                raise InventoryError(
                    f"Cannot release {quantity} units for {sku}: reserved={item.reserved}"
                )
            item.reserved -= quantity
            return item

    def commit(self, sku: str, quantity: int) -> StockItem:
        """Commit reserved units: stock leaves the warehouse (order shipped)."""
        if quantity <= 0:
            raise InventoryError("commit quantity must be positive")
        with self._lock:
            item = self.get_item(sku)
            if item.reserved < quantity:
                raise InventoryError(
                    f"Cannot commit {quantity} units for {sku}: reserved={item.reserved}"
                )
            if item.on_hand < quantity:
                raise InventoryError(
                    f"Cannot commit {quantity} units for {sku}: on_hand={item.on_hand}"
                )
            item.reserved -= quantity
            item.on_hand -= quantity
            return item

    def low_stock(self) -> List[StockItem]:
        """Return items whose available quantity is at or below the threshold."""
        with self._lock:
            items = [
                item
                for item in self._items.values()
                if item.available <= self.low_stock_threshold
            ]
        return sorted(items, key=lambda item: item.sku)

    def snapshot(self) -> Dict[str, Dict[str, int]]:
        """Return a plain-dict snapshot keyed by SKU."""
        with self._lock:
            return {
                sku: {"on_hand": i.on_hand, "reserved": i.reserved, "available": i.available}
                for sku, i in sorted(self._items.items())
            }
