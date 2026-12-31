from northline.errors import ValidationError


def test_create_order_and_merge_lines(app) -> None:
    order = app.orders.create_order("C100")
    app.orders.add_item(order.order_id, "tea-earl", 1)
    app.orders.add_item(order.order_id, "TEA-EARL", 2)
    stored = app.orders.get_order(order.order_id)
    assert len(stored.lines) == 1
    assert stored.lines[0].quantity == 3


def test_cannot_add_inactive_product(app) -> None:
    order = app.orders.create_order("C100")
    try:
        app.orders.add_item(order.order_id, "TEA-OLD", 1)
    except ValidationError:
        return
    raise AssertionError("expected ValidationError")


def test_cannot_add_more_than_available_stock(app) -> None:
    order = app.orders.create_order("C100")
    try:
        app.orders.add_item(order.order_id, "SOAP-LAV", 3)
    except ValidationError as exc:
        assert "available" in str(exc)
    else:
        raise AssertionError("expected ValidationError")


def test_inactive_customer_cannot_create_order(app) -> None:
    try:
        app.orders.create_order("C400")
    except ValidationError:
        return
    raise AssertionError("expected ValidationError")


def test_apply_promotion_normalizes_code(app) -> None:
    order = app.orders.create_order("C100")
    app.orders.add_item(order.order_id, "TEA-EARL", 2)
    app.orders.apply_promotion(order.order_id, "tea5")
    assert app.orders.get_order(order.order_id).promo_code == "TEA5"
