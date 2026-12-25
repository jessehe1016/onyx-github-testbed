"""Product catalog module.

Maintains the in-memory product master data used by the OrderHub core.
Each product is identified by a unique SKU and exposes a URL-friendly
``slug`` derived from its display name.
"""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass
from decimal import Decimal
from typing import Dict, Iterable, List, Optional

from .utils import to_money

# Any run of characters outside a-z / 0-9 becomes a single hyphen.
_SLUG_SEPARATOR = re.compile(r"[^a-z0-9]+")


class CatalogError(ValueError):
    """Raised for invalid catalog operations (duplicate SKU, bad price, ...)."""


@dataclass
class Product:
    """A sellable product in the catalog."""

    sku: str
    name: str
    price: Decimal
    currency: str = "CNY"
    category: str = "general"
    active: bool = True

    def __post_init__(self) -> None:
        self.sku = self.sku.strip().upper()
        self.price = to_money(self.price)

    @property
    def slug(self) -> str:
        """URL-friendly identifier generated from ``name``.

        Alternative fix for issue #5: fold accents, drop non-ASCII characters
        and fall back to the literal ``"item"`` when nothing is left.
        """
        normalized = (
            unicodedata.normalize("NFKD", self.name).encode("ascii", "ignore").decode("ascii")
        )
        slug = _SLUG_SEPARATOR.sub("-", normalized.lower()).strip("-")
        return slug or "item"


class Catalog:
    """In-memory product repository keyed by SKU."""

    def __init__(self, products: Iterable[Product] = ()) -> None:
        self._products: Dict[str, Product] = {}
        for product in products:
            self.add(product)

    def add(self, product: Product) -> Product:
        if not product.sku:
            raise CatalogError("SKU must not be empty")
        if product.price <= 0:
            raise CatalogError("price must be positive")
        if product.sku in self._products:
            raise CatalogError(f"Duplicate SKU: {product.sku}")
        self._products[product.sku] = product
        return product

    def get(self, sku: str) -> Product:
        key = sku.strip().upper()
        try:
            return self._products[key]
        except KeyError as exc:
            raise KeyError(f"Unknown SKU: {sku}") from exc

    def list_active(self, category: Optional[str] = None) -> List[Product]:
        items = [p for p in self._products.values() if p.active]
        if category is not None:
            items = [p for p in items if p.category == category]
        return sorted(items, key=lambda p: p.sku)

    def search(self, keyword: str) -> List[Product]:
        """Case-insensitive substring search over SKU and name."""
        query = keyword.strip().lower()
        if not query:
            return []
        matches = [
            p
            for p in self._products.values()
            if query in p.name.lower() or query in p.sku.lower()
        ]
        return sorted(matches, key=lambda p: p.sku)

    def deactivate(self, sku: str) -> Product:
        product = self.get(sku)
        product.active = False
        return product

    def __len__(self) -> int:
        return len(self._products)

    def __contains__(self, sku: object) -> bool:
        return isinstance(sku, str) and sku.strip().upper() in self._products
