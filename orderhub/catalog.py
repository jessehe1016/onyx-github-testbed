"""Product catalog module.

Maintains the in-memory product master data used by the OrderHub core.
Each product is identified by a unique SKU and exposes a URL-friendly
``slug`` derived from its display name.
"""

from __future__ import annotations

import hashlib
import re
import unicodedata
from dataclasses import dataclass
from decimal import Decimal
from typing import Dict, Iterable, List, Optional

from .utils import to_money

# Any run of characters outside a-z / 0-9 becomes a single hyphen.
_SLUG_SEPARATOR = re.compile(r"[^a-z0-9]+")


def _slugify(name: str) -> str:
    """Build a stable ASCII slug for ``name``.

    Fixes #5:
    1. NFKD-normalise and drop non-ASCII characters (accents are folded,
       e.g. ``Café`` -> ``Cafe``);
    2. lower-case, collapse runs outside ``[a-z0-9]`` into ``-``;
    3. if nothing ASCII is left (e.g. a pure Chinese name), fall back to
       ``item-<first 8 hex chars of sha1(original UTF-8 name)>`` so that the
       same name always maps to the same stable identifier.
    """
    normalized = (
        unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode("ascii")
    )
    slug = _SLUG_SEPARATOR.sub("-", normalized.lower()).strip("-")
    if slug:
        return slug
    digest = hashlib.sha1(name.encode("utf-8")).hexdigest()[:8]
    return f"item-{digest}"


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
        """URL-friendly identifier generated from ``name`` (stable, never empty)."""
        return _slugify(self.name)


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
