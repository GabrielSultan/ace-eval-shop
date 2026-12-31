"""Order quotes assembled from catalog, promotions, tax, and shipping."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal

from northline.catalog.service import CatalogService
from northline.clock import Clock
from northline.customers.models import Customer
from northline.money import ZERO, money
from northline.orders.models import Order
from northline.pricing.discounts import line_amount_after_tier, tier_discount_amount, tier_discount_rate
from northline.pricing.models import QuoteLine
from northline.pricing.tax import tax_amount
from northline.promotions.models import Promotion
from northline.promotions.service import PromotionService
from northline.shipping.service import ShippingService


@dataclass(frozen=True)
class Quote:
    lines: tuple[QuoteLine, ...]
    merchandise_subtotal: Decimal
    tier_discount: Decimal
    promo_code: str | None
    promo_discount: Decimal
    taxable_base: Decimal
    tax: Decimal
    shipping: Decimal
    total: Decimal
    weight_kg: Decimal


def quote_order(
    order: Order,
    customer: Customer,
    catalog: CatalogService,
    promotions: PromotionService,
    shipping: ShippingService,
    clock: Clock,
) -> Quote:
    lines = _build_lines(order, catalog)
    merchandise = money(sum((line.subtotal for line in lines), ZERO))
    tier_rate = tier_discount_rate(customer.tier)
    tier_discount = tier_discount_amount(merchandise, customer.tier)
    after_tier = money(merchandise - tier_discount)

    promotion: Promotion | None = None
    promo_discount = ZERO
    if order.promo_code:
        promotion = promotions.require_applicable(order.promo_code, clock.today(), after_tier)
        promo_discount = promotions.compute_discount(promotion, list(lines), tier_rate)

    discounted = money(after_tier - promo_discount)
    taxable_base = _taxable_base(lines, tier_rate, promotion, promo_discount)
    tax = tax_amount(taxable_base, customer.tax_region)
    weight = sum((line.weight_kg * line.quantity for line in lines), Decimal("0"))
    ship = shipping.quote_shipping(weight, customer, discounted)
    total = money(discounted + tax + ship)
    return Quote(
        lines=lines,
        merchandise_subtotal=merchandise,
        tier_discount=tier_discount,
        promo_code=promotion.code if promotion else None,
        promo_discount=promo_discount,
        taxable_base=taxable_base,
        tax=tax,
        shipping=ship,
        total=total,
        weight_kg=weight,
    )


def _build_lines(order: Order, catalog: CatalogService) -> tuple[QuoteLine, ...]:
    lines: list[QuoteLine] = []
    for item in order.lines:
        product = catalog.get_product(item.sku)
        subtotal = money(product.unit_price * item.quantity)
        lines.append(
            QuoteLine(
                sku=product.sku,
                name=product.name,
                category=product.category,
                quantity=item.quantity,
                unit_price=product.unit_price,
                subtotal=subtotal,
                taxable=product.taxable,
                weight_kg=product.weight_kg,
            )
        )
    return tuple(lines)


def _taxable_base(
    lines: tuple[QuoteLine, ...],
    tier_rate: Decimal,
    promotion: Promotion | None,
    promo_discount: Decimal,
) -> Decimal:
    taxable_after_tier = ZERO
    eligible_after_tier = ZERO
    taxable_eligible_after_tier = ZERO
    for line in lines:
        after_tier = line_amount_after_tier(line.subtotal, tier_rate)
        eligible = promotion is not None and (
            not promotion.categories or line.category in promotion.categories
        )
        if line.taxable:
            taxable_after_tier += after_tier
        if eligible:
            eligible_after_tier += after_tier
            if line.taxable:
                taxable_eligible_after_tier += after_tier

    promo_on_taxable = ZERO
    if promotion is not None and promo_discount > ZERO and eligible_after_tier > ZERO:
        promo_on_taxable = money(promo_discount * taxable_eligible_after_tier / eligible_after_tier)
    return money(taxable_after_tier - promo_on_taxable)
