"""Customer records."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal

from northline.money import money

TIERS = {"standard", "silver", "gold"}
TAX_REGIONS = {"FR", "BE", "DE"}


def normalize_customer_id(customer_id: str) -> str:
    value = customer_id.strip().upper()
    if not value:
        raise ValueError("Customer id is empty")
    return value


@dataclass(frozen=True)
class Customer:
    customer_id: str
    name: str
    tier: str
    tax_region: str
    credit_limit: Decimal
    active: bool = True

    def __post_init__(self) -> None:
        object.__setattr__(self, "customer_id", normalize_customer_id(self.customer_id))
        tier = self.tier.strip().lower()
        region = self.tax_region.strip().upper()
        if tier not in TIERS:
            raise ValueError(f"Unknown tier: {self.tier}")
        if region not in TAX_REGIONS:
            raise ValueError(f"Unknown tax region: {self.tax_region}")
        object.__setattr__(self, "tier", tier)
        object.__setattr__(self, "tax_region", region)
        object.__setattr__(self, "credit_limit", money(self.credit_limit))
