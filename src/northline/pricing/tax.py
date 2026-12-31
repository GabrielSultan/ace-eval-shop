"""Regional tax rates and tax amounts."""

from __future__ import annotations

from decimal import Decimal

from northline.money import money

TAX_RATES = {
    "FR": Decimal("0.20"),
    "BE": Decimal("0.21"),
    "DE": Decimal("0.19"),
}


def tax_rate(region: str) -> Decimal:
    try:
        return TAX_RATES[region]
    except KeyError as exc:
        raise ValueError(f"Unknown tax region: {region}") from exc


def tax_amount(taxable_base: Decimal, region: str) -> Decimal:
    return money(money(taxable_base) * tax_rate(region))
