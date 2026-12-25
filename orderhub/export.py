"""CSV export helpers for orders (draft implementation for issue #6).

The exporter masks customer emails by default so that exported files comply
with the masking rule in SECURITY.md (see also issue #8).
"""

from __future__ import annotations

import csv
import io
from typing import Iterable, List, Optional

from .orders import Order

EXPORT_COLUMNS = [
    "order_id",
    "customer_email",
    "status",
    "subtotal",
    "discount",
    "shipping_fee",
    "total",
    "created_at",
]


def mask_email(email: str) -> str:
    """Mask an email address as ``a***@domain`` (SECURITY.md rule)."""
    if "@" not in email:
        return "***"
    local, domain = email.split("@", 1)
    first = local[0] if local else "*"
    return f"{first}***@{domain}"


def orders_to_csv(orders: Iterable[Order], mask: bool = True) -> str:
    """Serialise ``orders`` to a CSV string with a header row.

    Column order follows :data:`EXPORT_COLUMNS`. Monetary values are rendered
    as plain two-decimal strings (for example ``427.90``).
    """
    buffer = io.StringIO(newline="")
    writer = csv.writer(buffer)
    writer.writerow(EXPORT_COLUMNS)
    for order in orders:
        writer.writerow(_order_row(order, mask=mask))
    return buffer.getvalue()


def export_orders_csv(
    orders: Iterable[Order], path: Optional[str] = None, mask: bool = True
) -> str:
    """Serialise orders and optionally write the CSV to ``path`` (UTF-8)."""
    content = orders_to_csv(orders, mask=mask)
    if path is not None:
        with open(path, "w", encoding="utf-8", newline="") as handle:
            handle.write(content)
    return content


def _order_row(order: Order, mask: bool = True) -> List[str]:
    email = mask_email(order.customer_email) if mask else order.customer_email
    return [
        order.order_id,
        email,
        order.status,
        str(order.subtotal),
        str(order.discount),
        str(order.shipping_fee),
        str(order.total),
        order.created_at.isoformat(),
    ]
