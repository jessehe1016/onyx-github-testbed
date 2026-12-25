"""OrderHub core package.

OrderHub is a small, dependency-free order management core covering catalog,
pricing, inventory and order lifecycle. See ``docs/architecture.md`` for the
module map and ``docs/api-reference.md`` for the public API.
"""

__version__ = "1.0.0"

from .catalog import Catalog, CatalogError, Product
from .inventory import Inventory, InventoryError, StockItem
from .orders import Order, OrderError, OrderLine
from .pricing import Coupon, PricingEngine, PricingError

__all__ = [
    "__version__",
    "Catalog",
    "CatalogError",
    "Product",
    "Coupon",
    "PricingEngine",
    "PricingError",
    "Inventory",
    "InventoryError",
    "StockItem",
    "Order",
    "OrderError",
    "OrderLine",
]
