"""Catalog records."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal

from northline.money import money


def normalize_sku(sku: str) -> str:
    value = sku.strip().upper()
    if not value:
        raise ValueError("SKU is empty")
    return value


@dataclass(frozen=True)
class Product:
    sku: str
    name: str
    category: str
    unit_price: Decimal
    taxable: bool
    weight_kg: Decimal
    active: bool = True

    def __post_init__(self) -> None:
        object.__setattr__(self, "sku", normalize_sku(self.sku))
        object.__setattr__(self, "category", self.category.strip().lower())
        object.__setattr__(self, "unit_price", money(self.unit_price))
        object.__setattr__(self, "weight_kg", Decimal(str(self.weight_kg)))
