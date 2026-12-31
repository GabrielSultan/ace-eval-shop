"""Checkout, confirmation, and cancellation."""

from __future__ import annotations

from northline.billing.invoices import Invoice, InvoiceService
from northline.catalog.service import CatalogService
from northline.clock import Clock
from northline.customers.service import CustomerService
from northline.errors import CreditLimitExceeded, ValidationError
from northline.inventory.service import InventoryService
from northline.orders.models import Order
from northline.orders.service import OrderService
from northline.pricing.quotes import Quote, quote_order
from northline.promotions.service import PromotionService
from northline.shipping.service import ShippingService


class CheckoutService:
    def __init__(
        self,
        orders: OrderService,
        catalog: CatalogService,
        customers: CustomerService,
        inventory: InventoryService,
        promotions: PromotionService,
        shipping: ShippingService,
        invoices: InvoiceService,
        clock: Clock,
    ) -> None:
        self._orders = orders
        self._catalog = catalog
        self._customers = customers
        self._inventory = inventory
        self._promotions = promotions
        self._shipping = shipping
        self._invoices = invoices
        self._clock = clock

    def quote(self, order_id: str) -> Quote:
        order = self._orders.get_order(order_id)
        if not order.lines:
            raise ValidationError(f"Order {order.order_id} has no lines")
        customer = self._customers.get_customer(order.customer_id)
        return quote_order(
            order,
            customer,
            self._catalog,
            self._promotions,
            self._shipping,
            self._clock,
        )

    def checkout(self, order_id: str) -> Invoice:
        order = self._orders.get_order(order_id)
        if order.status != "draft":
            raise ValidationError(f"Order {order.order_id} is {order.status}")
        if not order.lines:
            raise ValidationError(f"Order {order.order_id} has no lines")

        customer = self._customers.require_active_customer(order.customer_id)
        quote = self.quote(order_id)
        if quote.total > customer.credit_limit:
            raise CreditLimitExceeded(
                f"Order total {quote.total} exceeds credit limit {customer.credit_limit}"
            )

        reserved: list[tuple[str, int]] = []
        try:
            for line in order.lines:
                self._inventory.reserve_stock(line.sku, line.quantity)
                reserved.append((line.sku, line.quantity))
        except Exception:
            for sku, quantity in reserved:
                self._inventory.release_stock(sku, quantity)
            raise

        if order.promo_code:
            self._promotions.record_use(order.promo_code)
        order.status = "confirmed"
        return self._invoices.issue(order.order_id, customer.customer_id, quote)

    def cancel(self, order_id: str) -> Order:
        order = self._orders.get_order(order_id)
        if order.status == "cancelled":
            raise ValidationError(f"Order {order.order_id} is already cancelled")
        if order.status == "confirmed":
            for line in order.lines:
                self._inventory.release_stock(line.sku, line.quantity)
            self._invoices.void_for_order(order.order_id)
        order.status = "cancelled"
        return order
