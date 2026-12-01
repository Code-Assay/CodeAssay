import pytest

from src.solution import Beverage, Espresso, Milk, Sugar, Syrup, Tea


def test_tea_with_sugar():
    b = Sugar(Tea())
    assert b.cost() == 1.7
    assert b.description() == "Tea, Sugar"


def test_plain_tea():
    t = Tea()
    assert t.cost() == 1.5
    assert t.description() == "Tea"


def test_cost_is_rounded_to_two_decimals():
    b = Sugar(Sugar(Sugar(Sugar(Tea()))))
    assert b.cost() == 2.3
    assert str(b.cost()) == "2.3"


def test_syrup_on_non_beverage_raises_type_error():
    with pytest.raises(TypeError):
        Syrup(42, "vanilla")


def test_wrappers_are_beverages():
    b = Sugar(Milk(Espresso()))
    assert isinstance(b, Beverage)
    assert isinstance(Espresso(), Beverage)
    assert Milk(b).description() == "Espresso, Milk, Sugar, Milk"


def test_wrapping_none_raises_type_error():
    with pytest.raises(TypeError):
        Sugar(None)
