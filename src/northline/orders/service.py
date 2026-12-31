"""Draft order lifecycle."""

from __future__ import annotations

from northline.catalog.service import CatalogService
from northline.customers.service import CustomerService
from northline.errors import ValidationError
from northline.inventory.service import InventoryService
from northline.orders.models import Order, OrderLine
from northline.orders.repository import OrderRepository
from northline.promotions.models import normalize_code


class OrderService:
    def __init__(
        self,
        repository: OrderRepository,
        catalog: CatalogService,
        customers: CustomerService,
        inventory: InventoryService,
    ) -> None:
        self._repository = repository
        self._catalog = catalog
        self._customers = customers
        self._inventory = inventory

    def create_order(self, customer_id: str) -> Order:
        customer = self._customers.require_active_customer(customer_id)
        order = Order(order_id=self._repository.next_id(), customer_id=customer.customer_id)
        self._repository.add(order)
        return order

    def get_order(self, order_id: str) -> Order:
        return self._repository.get(order_id)

    def add_item(self, order_id: str, sku: str, quantity: int) -> Order:
        order = self._require_draft(order_id)
        if quantity < 1:
            raise ValidationError("Quantity must be >= 1")
        product = self._catalog.require_active_product(sku)
        existing = order.line_for(product.sku)
        new_qty = quantity if existing is None else existing.quantity + quantity
        if new_qty > self._inventory.available(product.sku):
            raise ValidationError(
                f"Only {self._inventory.available(product.sku)} units of {product.sku} are available"
            )
        if existing is None:
            order.lines.append(OrderLine(sku=product.sku, quantity=quantity))
        else:
            existing.quantity = new_qty
        return order

    def apply_promotion(self, order_id: str, code: str) -> Order:
        order = self._require_draft(order_id)
        order.promo_code = normalize_code(code)
        return order

    def list_orders(self) -> list[Order]:
        return self._repository.list_all()

    def _require_draft(self, order_id: str) -> Order:
        order = self.get_order(order_id)
        if order.status != "draft":
            raise ValidationError(f"Order {order.order_id} is {order.status}")
        if not order.lines:
            return order
        return order
