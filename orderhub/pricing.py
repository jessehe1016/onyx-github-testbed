"""Pricing engine: coupons, discounts and order quotes.

All monetary results are ``Decimal`` values in CNY. See ``docs/module-pricing.md``
for the business rules and the known issues tracked in this module.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from typing import Dict, Iterable, List, Optional, Tuple

from .utils import to_money

# Proposal for issue #3: at most three coupons may be stacked on one order.
MAX_STACKED_COUPONS = 3


class PricingError(ValueError):
    """Raised when a pricing rule is violated (unknown coupon, minimum, ...)."""


@dataclass(frozen=True)
class Coupon:
    """A discount coupon.

    Exactly one of ``percent_off`` (1-100) or ``amount_off`` (> 0, CNY) must be
    provided. ``valid_from`` and ``valid_until`` are inclusive dates.
    """

    code: str
    percent_off: Optional[int] = None
    amount_off: Optional[Decimal] = None
    min_subtotal: Decimal = Decimal("0")
    valid_from: Optional[date] = None
    valid_until: Optional[date] = None
    active: bool = True

    def __post_init__(self) -> None:
        if (self.percent_off is None) == (self.amount_off is None):
            raise PricingError(
                "Coupon must define exactly one of percent_off or amount_off"
            )
        if self.percent_off is not None and not (0 < self.percent_off <= 100):
            raise PricingError("percent_off must be between 1 and 100")
        if self.amount_off is not None and Decimal(str(self.amount_off)) <= 0:
            raise PricingError("amount_off must be positive")
        if Decimal(str(self.min_subtotal)) < 0:
            raise PricingError("min_subtotal must not be negative")

    def is_active_on(self, day: date) -> bool:
        """Return True when the coupon is usable on ``day`` (inclusive window)."""
        if not self.active:
            return False
        if self.valid_from is not None and day < self.valid_from:
            return False
        if self.valid_until is not None and day > self.valid_until:
            return False
        return True


class PricingEngine:
    """Applies coupons to a basket and produces order quotes."""

    def __init__(self, coupons: Iterable[Coupon] = ()) -> None:
        self._coupons: Dict[str, Coupon] = {}
        for coupon in coupons:
            self.register_coupon(coupon)

    def register_coupon(self, coupon: Coupon) -> None:
        """Register (or replace) a coupon.

        Fixes #9: coupon codes are normalised with ``strip().upper()`` so that
        ``SAVE15``, ``save15`` and `` Save15 `` all refer to the same coupon.
        """
        self._coupons[coupon.code.strip().upper()] = coupon

    def coupons(self) -> List[Coupon]:
        return list(self._coupons.values())

    def subtotal(self, items: Iterable[Tuple[object, int]]) -> Decimal:
        """Sum ``unit_price * quantity`` for every item and round to cents."""
        total = Decimal("0")
        for unit_price, quantity in items:
            if quantity <= 0:
                raise PricingError("quantity must be positive")
            total += Decimal(str(unit_price)) * quantity
        return to_money(total)

    def apply_coupon(
        self, subtotal: Decimal, code: str, day: Optional[date] = None
    ) -> Tuple[Decimal, Decimal]:
        """Apply ``code`` to ``subtotal`` and return ``(discount, payable)``.

        Fixes #1: the discount is rounded to cents (ROUND_HALF_UP) *before* it
        is subtracted. Fixes #9: lookups ignore case and surrounding spaces.

        ``day`` is accepted for validity checks but currently ignored
        (issue #17: validity windows are not enforced).
        """
        raw_code = code
        code = code.strip().upper()
        if code not in self._coupons:
            raise PricingError(f"Unknown coupon: {raw_code}")
        coupon = self._coupons[code]
        if not coupon.active:
            raise PricingError(f"Coupon is not active: {raw_code}")
        subtotal = Decimal(str(subtotal))
        if subtotal < Decimal(str(coupon.min_subtotal)):
            raise PricingError("Order subtotal does not meet the coupon minimum")
        if coupon.percent_off is not None:
            discount = to_money(
                subtotal * Decimal(coupon.percent_off) / Decimal(100)
            )
        else:
            discount = to_money(min(Decimal(str(coupon.amount_off)), subtotal))
        payable = to_money(subtotal - discount)
        return discount, payable

    def apply_coupons(
        self, subtotal: Decimal, codes: Iterable[str], day: Optional[date] = None
    ) -> Tuple[Decimal, Decimal]:
        """Stack several coupons in the given order (proposal for issue #3).

        Discounts are applied sequentially: each coupon is evaluated against
        the payable amount left by the previous coupon. The order therefore
        matters (``percent`` then ``amount`` differs from ``amount`` then
        ``percent``). The total discount can never exceed the subtotal.

        Returns ``(total_discount, payable)``. Not merged to ``main`` yet;
        :meth:`quote` still accepts a single ``coupon_code``.
        """
        stacked = [code.strip().upper() for code in codes]
        if not stacked:
            raise PricingError("at least one coupon code is required for stacking")
        if len(stacked) > MAX_STACKED_COUPONS:
            raise PricingError(
                f"at most {MAX_STACKED_COUPONS} coupons can be stacked on one order"
            )
        if len(set(stacked)) != len(stacked):
            raise PricingError("duplicate coupon code in stack")
        running = to_money(subtotal)
        total_discount = Decimal("0.00")
        for code in stacked:
            discount, running = self.apply_coupon(running, code, day=day)
            total_discount = to_money(total_discount + discount)
        return total_discount, to_money(running)

    def quote(
        self,
        items: Iterable[Tuple[object, int]],
        coupon_code: Optional[str] = None,
        shipping_fee: object = Decimal("0"),
        day: Optional[date] = None,
    ) -> dict:
        """Build a quote for ``items``.

        Returns a dict with ``subtotal``, ``discount``, ``shipping`` and
        ``total``. Fixes #12: ``total = to_money(payable + shipping)``.
        """
        subtotal = self.subtotal(items)
        discount = Decimal("0")
        payable = subtotal
        if coupon_code:
            discount, payable = self.apply_coupon(subtotal, coupon_code, day=day)
        shipping = to_money(shipping_fee)
        if shipping < 0:
            raise PricingError("shipping_fee must not be negative")
        total = to_money(payable + shipping)
        return {
            "subtotal": to_money(subtotal),
            "discount": to_money(discount),
            "shipping": shipping,
            "total": total,
        }
