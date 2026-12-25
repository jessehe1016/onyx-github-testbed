"""Order lifecycle: line items, totals, status transitions and audit trail."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from decimal import Decimal
from typing import Dict, List, Tuple

from .utils import to_money, utc_now

# Allowed status transitions. Terminal states map to an empty tuple.
# Note: a paid order cannot jump to cancelled directly; it must be refunded.
TRANSITIONS: Dict[str, Tuple[str, ...]] = {
    "pending": ("paid", "cancelled"),
    "paid": ("shipped", "refunded"),
    "shipped": ("delivered",),
    "delivered": ("refunded",),
    "cancelled": (),
    "refunded": (),
}

ALL_STATUSES = tuple(TRANSITIONS.keys())


class OrderError(ValueError):
    """Raised for invalid order data or an illegal status transition."""


@dataclass
class OrderLine:
    """A single order line: SKU, unit price and quantity."""

    sku: str
    unit_price: Decimal
    quantity: int

    def __post_init__(self) -> None:
        if not self.sku:
            raise OrderError("line sku is required")
        if self.quantity <= 0:
            raise OrderError("line quantity must be positive")
        self.unit_price = to_money(self.unit_price)

    @property
    def amount(self) -> Decimal:
        return to_money(self.unit_price * self.quantity)


@dataclass
class Order:
    """An order aggregate with a strict state machine."""

    order_id: str
    customer_email: str
    lines: List[OrderLine] = field(default_factory=list)
    shipping_fee: Decimal = Decimal("0")
    discount: Decimal = Decimal("0")
    status: str = "pending"
    # Fixes #14: timezone-aware UTC timestamp (offset +00:00) instead of naive
    # server-local time. An explicit created_at passed by a caller is preserved
    # as-is for backward compatibility with tests and imports.
    created_at: datetime = field(default_factory=utc_now)
    history: List[str] = field(default_factory=list)

    def __post_init__(self) -> None:
        if not self.order_id.strip():
            raise OrderError("order_id is required")
        if "@" not in self.customer_email:
            raise OrderError("customer_email looks invalid")
        if self.status not in TRANSITIONS:
            raise OrderError(f"Unknown order status: {self.status}")
        self.shipping_fee = to_money(self.shipping_fee)
        self.discount = to_money(self.discount)
        self.history.append(f"{self.created_at.isoformat()} created:{self.status}")

    @property
    def subtotal(self) -> Decimal:
        total = sum((line.amount for line in self.lines), Decimal("0"))
        return to_money(total)

    @property
    def total(self) -> Decimal:
        """Grand total = subtotal - discount + shipping fee."""
        return to_money(self.subtotal - self.discount + self.shipping_fee)

    def add_line(self, line: OrderLine) -> None:
        if self.status != "pending":
            raise OrderError("lines can only be added while the order is pending")
        self.lines.append(line)

    def transition(self, new_status: str) -> None:
        """Move the order to ``new_status`` if the transition table allows it."""
        if new_status not in TRANSITIONS:
            raise OrderError(f"Unknown order status: {new_status}")
        allowed = TRANSITIONS[self.status]
        if new_status not in allowed:
            raise OrderError(
                f"Illegal transition for order {self.order_id}: "
                f"{self.status} -> {new_status}"
            )
        previous = self.status
        self.status = new_status
        self.history.append(f"{utc_now().isoformat()} {previous}->{new_status}")

    def cancel(self, reason: str = "") -> None:
        """Cancel a pending order. Paid orders must use the refund flow."""
        if self.status != "pending":
            raise OrderError(
                "Only pending orders can be cancelled directly; "
                "paid orders must be refunded via the refund flow"
            )
        self.transition("cancelled")
        if reason:
            self.history.append(f"cancel reason: {reason}")

    def audit_entry(self) -> str:
        """Return the audit log line for this order.

        Issue #8: the customer's plaintext email is embedded in the audit
        entry, violating SECURITY.md which requires masking (a***@example.com).
        """
        return (
            f"order={self.order_id} customer={self.customer_email} "
            f"status={self.status} total={self.total}"
        )

    def to_dict(self) -> Dict[str, object]:
        return {
            "order_id": self.order_id,
            "customer_email": self.customer_email,
            "status": self.status,
            "subtotal": str(self.subtotal),
            "discount": str(self.discount),
            "shipping_fee": str(self.shipping_fee),
            "total": str(self.total),
            "created_at": self.created_at.isoformat(),
            "lines": [
                {"sku": l.sku, "unit_price": str(l.unit_price), "quantity": l.quantity}
                for l in self.lines
            ],
            "history": list(self.history),
        }
