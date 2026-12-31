"""Promotion records."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from decimal import Decimal

from northline.money import money

KINDS = {"percent", "fixed"}


def normalize_code(code: str) -> str:
    value = code.strip().upper()
    if not value:
        raise ValueError("Promotion code is empty")
    return value


@dataclass
class Promotion:
    code: str
    kind: str
    amount: Decimal
    min_subtotal: Decimal
    expires_on: date
    categories: tuple[str, ...] = ()
    max_uses: int | None = None
    uses: int = 0
    active: bool = True

    def __post_init__(self) -> None:
        self.code = normalize_code(self.code)
        kind = self.kind.strip().lower()
        if kind not in KINDS:
            raise ValueError(f"Unknown promotion kind: {self.kind}")
        self.kind = kind
        self.amount = money(self.amount)
        self.min_subtotal = money(self.min_subtotal)
        self.categories = tuple(category.strip().lower() for category in self.categories)
        if self.kind == "percent" and (self.amount <= 0 or self.amount > 100):
            raise ValueError("Percent promotions must be between 0 and 100")
        if self.kind == "fixed" and self.amount <= 0:
            raise ValueError("Fixed promotions must be > 0")
        if self.max_uses is not None and self.max_uses < 1:
            raise ValueError("max_uses must be >= 1")
        if self.uses < 0:
            raise ValueError("uses must be >= 0")

    def is_expired(self, today: date) -> bool:
        return today >= self.expires_on
