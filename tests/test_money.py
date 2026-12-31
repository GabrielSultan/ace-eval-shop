from decimal import Decimal

from northline.money import money


def test_money_rounds_half_up() -> None:
    assert money("1.225") == Decimal("1.23")
    assert money("1.224") == Decimal("1.22")


def test_money_keeps_two_places() -> None:
    assert str(money(3)) == "3.00"
