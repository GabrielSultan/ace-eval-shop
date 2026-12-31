from northline.errors import InsufficientStockError, ValidationError


def test_available_is_on_hand_minus_reserved(app) -> None:
    stock = app.inventory.get_stock("SOAP-LAV")
    assert stock.on_hand == 2
    assert stock.available == 2


def test_reserve_and_release_stock(app) -> None:
    app.inventory.reserve_stock("TEA-EARL", 3)
    assert app.inventory.available("TEA-EARL") == 37
    app.inventory.release_stock("TEA-EARL", 3)
    assert app.inventory.available("TEA-EARL") == 40


def test_reserve_rejects_quantity_above_available(app) -> None:
    try:
        app.inventory.reserve_stock("SOAP-LAV", 3)
    except InsufficientStockError:
        assert app.inventory.available("SOAP-LAV") == 2
        return
    raise AssertionError("expected InsufficientStockError")


def test_release_rejects_more_than_reserved(app) -> None:
    try:
        app.inventory.release_stock("TEA-MINT", 1)
    except ValidationError:
        return
    raise AssertionError("expected ValidationError")
