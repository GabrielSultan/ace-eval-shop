"""Application facade that wires repositories and services."""

from __future__ import annotations

from pathlib import Path

from northline.billing.invoices import InvoiceService
from northline.billing.ledger import Ledger
from northline.catalog.repository import CatalogRepository
from northline.catalog.service import CatalogService
from northline.clock import Clock, SystemClock
from northline.config import Settings
from northline.customers.repository import CustomerRepository
from northline.customers.service import CustomerService
from northline.inventory.repository import InventoryRepository
from northline.inventory.service import InventoryService
from northline.orders.checkout import CheckoutService
from northline.orders.repository import OrderRepository
from northline.orders.service import OrderService
from northline.promotions.repository import PromotionRepository
from northline.promotions.service import PromotionService
from northline.reports.sales import SalesReport
from northline.shipping.service import ShippingService


class NorthlineApp:
    def __init__(
        self,
        *,
        catalog: CatalogService,
        customers: CustomerService,
        inventory: InventoryService,
        promotions: PromotionService,
        orders: OrderService,
        checkout: CheckoutService,
        invoices: InvoiceService,
        reports: SalesReport,
        ledger: Ledger,
        settings: Settings,
        clock: Clock,
        order_repository: OrderRepository,
    ) -> None:
        self.catalog = catalog
        self.customers = customers
        self.inventory = inventory
        self.promotions = promotions
        self.orders = orders
        self.checkout = checkout
        self.invoices = invoices
        self.reports = reports
        self.ledger = ledger
        self.settings = settings
        self.clock = clock
        self.order_repository = order_repository


def create_app(
    *,
    data_dir: Path | None = None,
    clock: Clock | None = None,
    settings: Settings | None = None,
) -> NorthlineApp:
    resolved_settings = settings or Settings()
    resolved_clock = clock or SystemClock()
    resolved_data = Path(data_dir) if data_dir is not None else resolved_settings.data_dir

    catalog_repo = CatalogRepository.from_json_file(resolved_data / "catalog.json")
    customer_repo = CustomerRepository.from_json_file(resolved_data / "customers.json")
    inventory_repo = InventoryRepository.from_json_file(resolved_data / "inventory.json")
    promotion_repo = PromotionRepository.from_json_file(resolved_data / "promotions.json")
    order_repo = OrderRepository()
    ledger = Ledger()

    catalog = CatalogService(catalog_repo)
    customers = CustomerService(customer_repo)
    inventory = InventoryService(inventory_repo)
    promotions = PromotionService(promotion_repo)
    shipping = ShippingService(resolved_settings)
    orders = OrderService(order_repo, catalog, customers, inventory)
    invoices = InvoiceService(ledger, resolved_clock)
    checkout = CheckoutService(
        orders,
        catalog,
        customers,
        inventory,
        promotions,
        shipping,
        invoices,
        resolved_clock,
    )
    reports = SalesReport(order_repo, catalog)
    return NorthlineApp(
        catalog=catalog,
        customers=customers,
        inventory=inventory,
        promotions=promotions,
        orders=orders,
        checkout=checkout,
        invoices=invoices,
        reports=reports,
        ledger=ledger,
        settings=resolved_settings,
        clock=resolved_clock,
        order_repository=order_repo,
    )
