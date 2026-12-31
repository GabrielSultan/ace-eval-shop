from northline.errors import NotFoundError, ValidationError


def test_get_product_is_case_insensitive(app) -> None:
    product = app.catalog.get_product("tea-earl")
    assert product.sku == "TEA-EARL"
    assert product.unit_price == product.unit_price.__class__("12.50")


def test_list_products_hides_inactive_by_default(app) -> None:
    skus = [product.sku for product in app.catalog.list_products()]
    assert "TEA-OLD" not in skus
    assert "TEA-EARL" in skus


def test_list_products_filters_category(app) -> None:
    products = app.catalog.list_products(category="Tea")
    assert {product.sku for product in products} == {"TEA-EARL", "TEA-MINT"}


def test_search_matches_name_or_sku(app) -> None:
    names = {product.sku for product in app.catalog.search_products("stoneware")}
    assert names == {"MUG-STONE"}
    skus = {product.sku for product in app.catalog.search_products("hny")}
    assert skus == {"HNY-WILD"}


def test_inactive_product_cannot_be_required(app) -> None:
    try:
        app.catalog.require_active_product("TEA-OLD")
    except ValidationError as exc:
        assert "inactive" in str(exc)
    else:
        raise AssertionError("expected ValidationError")


def test_unknown_sku_raises(app) -> None:
    try:
        app.catalog.get_product("NOPE-1")
    except NotFoundError:
        return
    raise AssertionError("expected NotFoundError")
