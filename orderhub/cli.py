"""Command line entry point for local demos.

Usage::

    python -m orderhub.cli demo
"""

from __future__ import annotations

import argparse
import json
import sys
from decimal import Decimal
from typing import List, Optional

from .catalog import Catalog, Product
from .inventory import Inventory
from .orders import Order, OrderLine
from .pricing import Coupon, PricingEngine


def run_demo() -> dict:
    """Create a small in-memory dataset and return a JSON-serialisable summary."""
    catalog = Catalog(
        [
            Product(sku="SKU-1001", name="Wireless Earbuds", price=Decimal("199.00"), category="audio"),
            Product(sku="SKU-1002", name="Mechanical Keyboard", price=Decimal("329.00"), category="accessories"),
            Product(sku="SKU-1003", name="USB-C Cable 1m", price=Decimal("29.90"), category="accessories"),
        ]
    )
    pricing = PricingEngine(
        coupons=[
            Coupon(code="SAVE15", percent_off=15, min_subtotal=Decimal("100.00")),
            Coupon(code="MINUS20", amount_off=Decimal("20.00"), min_subtotal=Decimal("150.00")),
        ]
    )
    inventory = Inventory(catalog)
    inventory.set_stock("SKU-1001", 3)
    inventory.set_stock("SKU-1002", 8)
    inventory.set_stock("SKU-1003", 40)

    items = [(Decimal("199.00"), 1), (Decimal("29.90"), 2)]
    quote = pricing.quote(items, coupon_code="SAVE15", shipping_fee=Decimal("12.00"))

    order = Order(order_id="ORD-2026-0001", customer_email="alice@example.com")
    order.add_line(OrderLine(sku="SKU-1001", unit_price=Decimal("199.00"), quantity=1))
    order.add_line(OrderLine(sku="SKU-1003", unit_price=Decimal("29.90"), quantity=2))
    order.transition("paid")

    return {
        "catalog": [{"sku": p.sku, "name": p.name, "slug": p.slug, "price": str(p.price)} for p in catalog.list_active()],
        "quote": {k: str(v) for k, v in quote.items()},
        "inventory": inventory.snapshot(),
        "order": order.to_dict(),
    }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="orderhub", description="OrderHub core CLI")
    parser.add_argument("command", choices=["demo"], help="command to run")
    return parser


def main(argv: Optional[List[str]] = None) -> int:
    args = build_parser().parse_args(argv)
    if args.command == "demo":
        print(json.dumps(run_demo(), ensure_ascii=False, indent=2))
        return 0
    return 1


if __name__ == "__main__":
    sys.exit(main())
