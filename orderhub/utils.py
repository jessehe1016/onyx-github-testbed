"""Shared helpers for money handling and timestamps.

Money rules (ADR-0001): every monetary value is a ``Decimal`` in CNY rounded
to two decimal places using ROUND_HALF_UP. Never use binary floats for money.
"""

from __future__ import annotations

from datetime import datetime, timezone
from decimal import Decimal, ROUND_HALF_UP
from typing import Union

CENT = Decimal("0.01")
Number = Union[int, float, str, Decimal]


def to_money(value: Number) -> Decimal:
    """Convert ``value`` to a ``Decimal`` with exactly two decimal places.

    Uses ROUND_HALF_UP, which is the rounding rule required by the finance
    team (0.005 rounds up to 0.01).
    """
    if isinstance(value, Decimal):
        amount = value
    else:
        amount = Decimal(str(value))
    return amount.quantize(CENT, rounding=ROUND_HALF_UP)


def utc_now() -> datetime:
    """Return the current time as a timezone-aware UTC datetime."""
    return datetime.now(timezone.utc)


def format_dt(value: datetime) -> str:
    """Format a datetime as ``YYYY-MM-DD HH:MM:SS`` (no timezone suffix)."""
    return value.strftime("%Y-%m-%d %H:%M:%S")
