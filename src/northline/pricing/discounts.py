"""Tier discount helpers."""

from __future__ import annotations

from decimal import Decimal

from northline.money import money

TIER_RATES = {
    "standard": Decimal("0.00"),
    "silver": Decimal("0.00"),
    "gold": Decimal("0.10"),
}


def tier_discount_rate(tier: str) -> Decimal:
    try:
        return TIER_RATES[tier]
    except KeyError as exc:
        raise ValueError(f"Unknown tier: {tier}") from exc


def apply_tier_discount(amount: Decimal, tier: str) -> Decimal:
    rate = tier_discount_rate(tier)
    return money(money(amount) * (Decimal("1") - rate))


def line_amount_after_tier(amount: Decimal, tier_rate: Decimal) -> Decimal:
    return money(money(amount) * (Decimal("1") - tier_rate))


def tier_discount_amount(merchandise: Decimal, tier: str) -> Decimal:
    return money(money(merchandise) * tier_discount_rate(tier))
