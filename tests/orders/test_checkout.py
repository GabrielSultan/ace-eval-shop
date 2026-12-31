from decimal import Decimal

from northline.errors import CreditLimitExceeded, ValidationError


def _ready_order(app, customer_id: str, sku: str, qty: int, promo: str | None = None):
    order = app.orders.create_order(customer_id)
    app.orders.add_item(order.order_id, sku, qty)
    if promo:
        app.orders.apply_promotion(order.order_id, promo)
    return order


def test_checkout_reserves_stock_and_issues_invoice(app) -> None:
    order = _ready_order(app, "C100", "TEA-EARL", 3)
    invoice = app.checkout.checkout(order.order_id)
    assert invoice.invoice_id == "INV-0001"
    assert invoice.total == Decimal("52.62")
    assert invoice.status == "unpaid"
    assert app.orders.get_order(order.order_id).status == "confirmed"
    assert app.inventory.available("TEA-EARL") == 37
    assert app.ledger.total_billed() == Decimal("52.62")


def test_checkout_rejects_credit_limit(app) -> None:
    order = _ready_order(app, "C500", "TEA-EARL", 1)
    try:
        app.checkout.checkout(order.order_id)
    except CreditLimitExceeded:
        assert app.orders.get_order(order.order_id).status == "draft"
        assert app.inventory.available("TEA-EARL") == 40
        return
    raise AssertionError("expected CreditLimitExceeded")


def test_checkout_records_promotion_use(app) -> None:
    first = _ready_order(app, "C100", "TEA-EARL", 2, "ONCE")
    app.checkout.checkout(first.order_id)
    second = _ready_order(app, "C200", "TEA-MINT", 2, "ONCE")
    try:
        app.checkout.checkout(second.order_id)
    except Exception as exc:
        assert "remaining uses" in str(exc)
        return
    raise AssertionError("expected ONCE to be exhausted")


def test_cancel_confirmed_order_releases_stock_and_voids_invoice(app) -> None:
    order = _ready_order(app, "C100", "HNY-WILD", 2)
    invoice = app.checkout.checkout(order.order_id)
    app.checkout.cancel(order.order_id)
    assert app.orders.get_order(order.order_id).status == "cancelled"
    assert app.inventory.available("HNY-WILD") == 16
    assert app.invoices.get_invoice(invoice.invoice_id).status == "void"
    assert app.ledger.total_billed() == Decimal("0.00")


def test_cannot_checkout_empty_order(app) -> None:
    order = app.orders.create_order("C100")
    try:
        app.checkout.checkout(order.order_id)
    except ValidationError:
        return
    raise AssertionError("expected ValidationError")


def test_checkout_is_atomic_when_stock_changes(app) -> None:
    order = app.orders.create_order("C100")
    app.orders.add_item(order.order_id, "TEA-EARL", 1)
    app.orders.add_item(order.order_id, "SOAP-LAV", 2)
    app.inventory.reserve_stock("SOAP-LAV", 1)
    try:
        app.checkout.checkout(order.order_id)
    except Exception:
        assert app.inventory.get_stock("TEA-EARL").reserved == 0
        assert app.inventory.get_stock("SOAP-LAV").reserved == 1
        assert app.orders.get_order(order.order_id).status == "draft"
        return
    raise AssertionError("expected checkout to fail")
