from datetime import date
from decimal import Decimal

from northline.errors import PromotionError
from northline.pricing.models import QuoteLine


def _tea_line() -> QuoteLine:
    return QuoteLine(
        sku="TEA-EARL",
        name="Earl Grey tins",
        category="tea",
        quantity=2,
        unit_price=Decimal("12.50"),
        subtotal=Decimal("25.00"),
        taxable=True,
        weight_kg=Decimal("0.20"),
    )


def test_promotion_is_valid_on_expiry_date(app) -> None:
    promotion = app.promotions.get_promotion("spring10")
    assert promotion.is_expired(date(2026, 6, 30)) is False
    assert promotion.is_expired(date(2026, 7, 1)) is True


def test_expired_promotion_is_rejected(app) -> None:
    try:
        app.promotions.require_applicable("OLDDEAL", date(2026, 6, 15), Decimal("50.00"))
    except PromotionError as exc:
        assert "expired" in str(exc)
    else:
        raise AssertionError("expected PromotionError")


def test_min_subtotal_is_enforced(app) -> None:
    try:
        app.promotions.require_applicable("SPRING10", date(2026, 6, 15), Decimal("39.99"))
    except PromotionError as exc:
        assert "subtotal" in str(exc)
    else:
        raise AssertionError("expected PromotionError")


def test_percent_discount_uses_eligible_lines(app) -> None:
    promotion = app.promotions.get_promotion("SPRING10")
    discount = app.promotions.compute_discount(promotion, [_tea_line()], Decimal("0.00"))
    assert discount == Decimal("2.50")


def test_fixed_discount_applies_only_to_tea(app) -> None:
    promotion = app.promotions.get_promotion("TEA5")
    mug = QuoteLine(
        sku="MUG-STONE",
        name="Stoneware mug",
        category="tableware",
        quantity=1,
        unit_price=Decimal("18.00"),
        subtotal=Decimal("18.00"),
        taxable=True,
        weight_kg=Decimal("0.45"),
    )
    try:
        app.promotions.compute_discount(promotion, [mug], Decimal("0.00"))
    except PromotionError:
        pass
    else:
        raise AssertionError("expected PromotionError")
    discount = app.promotions.compute_discount(promotion, [_tea_line(), mug], Decimal("0.00"))
    assert discount == Decimal("5.00")


def test_once_promotion_tracks_uses(app) -> None:
    app.promotions.record_use("ONCE")
    try:
        app.promotions.require_applicable("ONCE", date(2026, 6, 15), Decimal("20.00"))
    except PromotionError as exc:
        assert "remaining uses" in str(exc)
    else:
        raise AssertionError("expected PromotionError")
