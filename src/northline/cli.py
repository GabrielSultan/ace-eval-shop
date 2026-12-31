"""Command-line interface for catalog, quotes, and checkout."""

from __future__ import annotations

import argparse
import json
from typing import Any

from northline.app import create_app
from northline.errors import NorthlineError


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="northline", description="Northline wholesale engine")
    sub = parser.add_subparsers(dest="command", required=True)

    catalog = sub.add_parser("catalog", help="Catalog commands")
    catalog_sub = catalog.add_subparsers(dest="catalog_command", required=True)
    catalog_list = catalog_sub.add_parser("list", help="List active products")
    catalog_list.add_argument("--category", help="Filter by category")
    catalog_search = catalog_sub.add_parser("search", help="Search products")
    catalog_search.add_argument("--query", required=True)

    customers = sub.add_parser("customers", help="Customer commands")
    customers_sub = customers.add_subparsers(dest="customers_command", required=True)
    customers_sub.add_parser("list", help="List active customers")

    quote = sub.add_parser("quote", help="Quote a one-line order")
    _add_order_arguments(quote)

    checkout = sub.add_parser("checkout", help="Checkout a one-line order")
    _add_order_arguments(checkout)
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    app = create_app()
    try:
        payload = _dispatch(app, args)
    except NorthlineError as exc:
        print(json.dumps({"ok": False, "error": str(exc)}))
        return 1
    print(json.dumps(payload, default=str, indent=2))
    return 0


def _dispatch(app: Any, args: argparse.Namespace) -> dict[str, Any]:
    if args.command == "catalog" and args.catalog_command == "list":
        products = app.catalog.list_products(category=args.category)
        return {"ok": True, "products": [_product_row(product) for product in products]}
    if args.command == "catalog" and args.catalog_command == "search":
        products = app.catalog.search_products(args.query)
        return {"ok": True, "products": [_product_row(product) for product in products]}
    if args.command == "customers":
        customers = app.customers.list_customers()
        return {
            "ok": True,
            "customers": [
                {
                    "customer_id": customer.customer_id,
                    "name": customer.name,
                    "tier": customer.tier,
                    "tax_region": customer.tax_region,
                }
                for customer in customers
            ],
        }
    if args.command in {"quote", "checkout"}:
        order = app.orders.create_order(args.customer)
        app.orders.add_item(order.order_id, args.sku, args.qty)
        if args.promo:
            app.orders.apply_promotion(order.order_id, args.promo)
        quote = app.checkout.quote(order.order_id)
        payload: dict[str, Any] = {
            "ok": True,
            "order_id": order.order_id,
            "total": str(quote.merchandise_subtotal),
            "tax": str(quote.tax),
            "shipping": str(quote.shipping),
            "promo_discount": str(quote.promo_discount),
        }
        if args.command == "checkout":
            invoice = app.checkout.checkout(order.order_id)
            payload["invoice_id"] = invoice.invoice_id
        return payload
    raise NorthlineError("Unknown command")


def _add_order_arguments(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--customer", required=True)
    parser.add_argument("--sku", required=True)
    parser.add_argument("--qty", type=int, required=True)
    parser.add_argument("--promo")


def _product_row(product: Any) -> dict[str, Any]:
    return {
        "sku": product.sku,
        "name": product.name,
        "category": product.category,
        "unit_price": str(product.unit_price),
    }
