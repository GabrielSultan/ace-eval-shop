from decimal import Decimal


def test_invoice_for_order(app) -> None:
    order = app.orders.create_order("C300")
    app.orders.add_item(order.order_id, "MUG-STONE", 2)
    invoice = app.checkout.checkout(order.order_id)
    found = app.invoices.invoice_for_order(order.order_id)
    assert found.invoice_id == invoice.invoice_id
    assert found.total == Decimal("38.56")
    assert found.issued_on.isoformat() == "2026-06-15"
