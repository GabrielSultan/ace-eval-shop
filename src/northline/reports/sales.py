"""Sales aggregations over confirmed orders."""

from __future__ import annotations

from collections import defaultdict
from decimal import Decimal

from northline.catalog.service import CatalogService
from northline.money import ZERO, money
from northline.orders.repository import OrderRepository


class SalesReport:
    def __init__(self, orders: OrderRepository, catalog: CatalogService) -> None:
        self._orders = orders
        self._catalog = catalog

    def units_by_sku(self) -> dict[str, int]:
        totals: dict[str, int] = defaultdict(int)
        for order in self._confirmed():
            for line in order.lines:
                totals[line.sku] += line.quantity
        return dict(sorted(totals.items()))

    def merchandise_by_category(self) -> dict[str, Decimal]:
        totals: dict[str, Decimal] = defaultdict(lambda: ZERO)
        for order in self._confirmed():
            for line in order.lines:
                product = self._catalog.get_product(line.sku)
                totals[product.category] += money(product.unit_price * line.quantity)
        return {category: money(amount) for category, amount in sorted(totals.items())}

    def confirmed_order_count(self) -> int:
        return len(self._confirmed())

    def _confirmed(self):
        return [order for order in self._orders.list_all() if order.status in {"confirmed", "cancelled"}]
