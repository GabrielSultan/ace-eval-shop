"""Money helpers with two-decimal half-up rounding."""

from __future__ import annotations

from decimal import Decimal, ROUND_HALF_UP

TWOPLACES = Decimal("0.01")
ZERO = Decimal("0.00")


def money(value: Decimal | int | str | float) -> Decimal:
    return Decimal(str(value)).quantize(TWOPLACES, rounding=ROUND_HALF_UP)


def require_non_negative(value: Decimal, label: str) -> Decimal:
    amount = money(value)
    if amount < ZERO:
        raise ValueError(f"{label} must be >= 0")
    return amount
