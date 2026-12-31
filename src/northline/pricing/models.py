"""Shared pricing records."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True)
class QuoteLine:
    sku: str
    name: str
    category: str
    quantity: int
    unit_price: Decimal
    subtotal: Decimal
    taxable: bool
    weight_kg: Decimal
