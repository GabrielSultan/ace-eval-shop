from decimal import Decimal

from northline.config import Settings


def test_default_settings() -> None:
    settings = Settings()
    assert settings.currency == "EUR"
    assert settings.warehouse == "LYON"
    assert settings.free_shipping_threshold == Decimal("250.00")
    assert settings.gold_free_shipping is True
