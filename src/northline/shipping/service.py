"""Shipping quotes, including free-shipping rules."""

from __future__ import annotations

from decimal import Decimal

from northline.config import Settings
from northline.customers.models import Customer
from northline.money import ZERO, money
from northline.shipping.rates import shipping_fee


class ShippingService:
    def __init__(self, settings: Settings) -> None:
        self._settings = settings

    def quote_shipping(
        self,
        weight_kg: Decimal,
        customer: Customer,
        discounted_merchandise: Decimal,
    ) -> Decimal:
        if self._is_free(customer, discounted_merchandise):
            return ZERO
        return shipping_fee(weight_kg)

    def _is_free(self, customer: Customer, discounted_merchandise: Decimal) -> bool:
        if self._settings.gold_free_shipping and customer.tier == "gold":
            return False
        return money(discounted_merchandise) >= self._settings.free_shipping_threshold
