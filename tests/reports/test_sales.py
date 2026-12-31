from decimal import Decimal


def test_sales_report_counts_confirmed_orders_only(app) -> None:
    first = app.orders.create_order("C100")
    app.orders.add_item(first.order_id, "TEA-EARL", 2)
    app.checkout.checkout(first.order_id)

    draft = app.orders.create_order("C100")
    app.orders.add_item(draft.order_id, "MUG-STONE", 1)

    cancelled = app.orders.create_order("C200")
    app.orders.add_item(cancelled.order_id, "HNY-WILD", 1)
    app.checkout.checkout(cancelled.order_id)
    app.checkout.cancel(cancelled.order_id)

    assert app.reports.confirmed_order_count() == 1
    assert app.reports.units_by_sku() == {"TEA-EARL": 2}
    assert app.reports.merchandise_by_category() == {"tea": Decimal("25.00")}
