"""Weight-based shipping rates."""

from __future__ import annotations

from decimal import Decimal

from northline.money import money

BASE_FEE = Decimal("6.90")
PER_KG = Decimal("1.20")


def shipping_fee(weight_kg: Decimal) -> Decimal:
    weight = Decimal(str(weight_kg))
    if weight < 0:
        raise ValueError("Weight must be >= 0")
    return money(BASE_FEE + (PER_KG * weight))
