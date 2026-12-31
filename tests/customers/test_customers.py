from northline.errors import ValidationError


def test_get_customer_normalizes_id(app) -> None:
    customer = app.customers.get_customer("c200")
    assert customer.customer_id == "C200"
    assert customer.tier == "silver"
    assert customer.tax_region == "BE"


def test_list_customers_hides_inactive(app) -> None:
    ids = [customer.customer_id for customer in app.customers.list_customers()]
    assert "C400" not in ids
    assert "C100" in ids


def test_inactive_customer_is_rejected(app) -> None:
    try:
        app.customers.require_active_customer("C400")
    except ValidationError as exc:
        assert "inactive" in str(exc)
    else:
        raise AssertionError("expected ValidationError")
