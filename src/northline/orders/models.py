"""Order records."""

from __future__ import annotations

from dataclasses import dataclass, field

from northline.catalog.models import normalize_sku
from northline.customers.models import normalize_customer_id
from northline.promotions.models import normalize_code

STATUSES = {"draft", "confirmed", "cancelled"}


@dataclass
class OrderLine:
    sku: str
    quantity: int

    def __post_init__(self) -> None:
        self.sku = normalize_sku(self.sku)
        if self.quantity < 1:
            raise ValueError("Quantity must be >= 1")


@dataclass
class Order:
    order_id: str
    customer_id: str
    lines: list[OrderLine] = field(default_factory=list)
    promo_code: str | None = None
    status: str = "draft"

    def __post_init__(self) -> None:
        self.customer_id = normalize_customer_id(self.customer_id)
        if self.status not in STATUSES:
            raise ValueError(f"Unknown order status: {self.status}")
        if self.promo_code:
            self.promo_code = normalize_code(self.promo_code)

    def line_for(self, sku: str) -> OrderLine | None:
        key = normalize_sku(sku)
        for line in self.lines:
            if line.sku == key:
                return line
        return None
