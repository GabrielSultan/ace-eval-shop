from decimal import Decimal


def _order_with(app, customer_id: str, sku: str, qty: int, promo: str | None = None):
    order = app.orders.create_order(customer_id)
    app.orders.add_item(order.order_id, sku, qty)
    if promo:
        app.orders.apply_promotion(order.order_id, promo)
    return order


def test_standard_french_quote(app) -> None:
    order = _order_with(app, "C100", "TEA-EARL", 3)
    quote = app.checkout.quote(order.order_id)
    assert quote.merchandise_subtotal == Decimal("37.50")
    assert quote.tier_discount == Decimal("0.00")
    assert quote.tax == Decimal("7.50")
    assert quote.shipping == Decimal("7.62")
    assert quote.total == Decimal("52.62")


def test_silver_promotion_quote(app) -> None:
    order = _order_with(app, "C200", "MUG-STONE", 3, "SPRING10")
    quote = app.checkout.quote(order.order_id)
    assert quote.merchandise_subtotal == Decimal("54.00")
    assert quote.tier_discount == Decimal("2.70")
    assert quote.promo_discount == Decimal("5.13")
    assert quote.tax == Decimal("9.70")
    assert quote.shipping == Decimal("8.52")
    assert quote.total == Decimal("64.39")


def test_gold_customer_gets_free_shipping(app) -> None:
    order = _order_with(app, "C300", "MUG-STONE", 2)
    quote = app.checkout.quote(order.order_id)
    assert quote.tier_discount == Decimal("3.60")
    assert quote.tax == Decimal("6.16")
    assert quote.shipping == Decimal("0.00")
    assert quote.total == Decimal("38.56")


def test_untaxed_item_does_not_increase_tax(app) -> None:
    order = _order_with(app, "C100", "BAG-TOTE", 1)
    quote = app.checkout.quote(order.order_id)
    assert quote.taxable_base == Decimal("0.00")
    assert quote.tax == Decimal("0.00")
    assert quote.shipping == Decimal("7.08")
    assert quote.total == Decimal("15.08")


def test_tea_fixed_promotion(app) -> None:
    order = _order_with(app, "C100", "TEA-EARL", 2, "TEA5")
    quote = app.checkout.quote(order.order_id)
    assert quote.promo_discount == Decimal("5.00")
    assert quote.tax == Decimal("4.00")
    assert quote.total == Decimal("31.38")


def test_standard_customer_gets_free_shipping_above_threshold(app) -> None:
    order = _order_with(app, "C100", "PLT-SAND", 12)
    quote = app.checkout.quote(order.order_id)
    assert quote.merchandise_subtotal == Decimal("264.00")
    assert quote.shipping == Decimal("0.00")
    assert quote.tax == Decimal("52.80")
    assert quote.total == Decimal("316.80")


def test_expired_promotion_cannot_be_quoted(app) -> None:
    order = _order_with(app, "C100", "MUG-STONE", 3, "OLDDEAL")
    try:
        app.checkout.quote(order.order_id)
    except Exception as exc:
        assert "expired" in str(exc)
        return
    raise AssertionError("expected expired promotion to fail")
