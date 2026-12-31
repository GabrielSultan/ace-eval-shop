from decimal import Decimal

from northline.pricing.discounts import apply_tier_discount, tier_discount_rate
from northline.pricing.tax import tax_amount, tax_rate
from northline.shipping.rates import shipping_fee


def test_tier_rates() -> None:
    assert tier_discount_rate("standard") == Decimal("0.00")
    assert tier_discount_rate("silver") == Decimal("0.05")
    assert tier_discount_rate("gold") == Decimal("0.10")
    assert apply_tier_discount(Decimal("100.00"), "gold") == Decimal("90.00")


def test_tax_rates_by_region() -> None:
    assert tax_rate("FR") == Decimal("0.20")
    assert tax_rate("BE") == Decimal("0.21")
    assert tax_rate("DE") == Decimal("0.19")
    assert tax_amount(Decimal("10.00"), "FR") == Decimal("2.00")
    assert tax_amount(Decimal("10.00"), "BE") == Decimal("2.10")


def test_shipping_fee_uses_weight() -> None:
    assert shipping_fee(Decimal("0.60")) == Decimal("7.62")
    assert shipping_fee(Decimal("0")) == Decimal("6.90")
