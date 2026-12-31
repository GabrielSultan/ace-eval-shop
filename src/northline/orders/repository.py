"""In-memory order store."""

from __future__ import annotations

from northline.errors import NotFoundError
from northline.orders.models import Order


class OrderRepository:
    def __init__(self) -> None:
        self._orders: dict[str, Order] = {}
        self._next_id = 1

    def next_id(self) -> str:
        order_id = f"ORD-{self._next_id:04d}"
        self._next_id += 1
        return order_id

    def add(self, order: Order) -> None:
        self._orders[order.order_id] = order

    def get(self, order_id: str) -> Order:
        try:
            return self._orders[order_id]
        except KeyError as exc:
            raise NotFoundError(f"Unknown order: {order_id}") from exc

    def list_all(self) -> list[Order]:
        return [self._orders[key] for key in sorted(self._orders)]
