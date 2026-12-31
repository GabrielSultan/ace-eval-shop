"""Warehouse stock records."""

from __future__ import annotations

from dataclasses import dataclass

from northline.catalog.models import normalize_sku


@dataclass
class StockRecord:
    sku: str
    on_hand: int
    reserved: int = 0

    def __post_init__(self) -> None:
        self.sku = normalize_sku(self.sku)
        if self.on_hand < 0 or self.reserved < 0:
            raise ValueError("Stock quantities must be >= 0")
        if self.reserved > self.on_hand:
            raise ValueError("Reserved stock cannot exceed on-hand stock")

    @property
    def available(self) -> int:
        return self.on_hand - self.reserved
