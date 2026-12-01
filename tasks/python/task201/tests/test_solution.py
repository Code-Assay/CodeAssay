import pytest

from src.solution import Beverage, Espresso, Milk, Sugar, Syrup, Tea


def test_worked_example():
    b = Syrup(Milk(Espresso()), "vanilla")
    assert b.cost() == 3.2
    assert b.description() == "Espresso, Milk, Syrup(vanilla)"


def test_tea_with_sugar():
    b = Sugar(Tea())
    assert b.cost() == 1.7
    assert b.description() == "Tea, Sugar"


def test_plain_espresso():
    e = Espresso()
    assert e.cost() == 2.0
    assert e.description() == "Espresso"


def test_plain_tea():
    t = Tea()
    assert t.cost() == 1.5
    assert t.description() == "Tea"


def test_same_wrapper_twice_is_charged_twice():
    b = Milk(Milk(Tea()))
    assert b.cost() == 2.5
    assert b.description() == "Tea, Milk, Milk"


def test_cost_is_rounded_to_two_decimals():
    b = Sugar(Sugar(Sugar(Sugar(Tea()))))
    assert b.cost() == 2.3
    assert str(b.cost()) == "2.3"


def test_wrapping_a_string_raises_type_error():
    with pytest.raises(TypeError):
        Milk("espresso")


def test_syrup_on_non_beverage_raises_type_error():
    with pytest.raises(TypeError):
        Syrup(42, "vanilla")


def test_two_syrups_keep_application_order():
    b = Syrup(Syrup(Espresso(), "vanilla"), "caramel")
    assert b.description() == "Espresso, Syrup(vanilla), Syrup(caramel)"
    assert b.cost() == 3.4


def test_wrappers_are_beverages():
    b = Sugar(Milk(Espresso()))
    assert isinstance(b, Beverage)
    assert isinstance(Espresso(), Beverage)
    assert Milk(b).description() == "Espresso, Milk, Sugar, Milk"


def test_wrapping_does_not_change_inner_beverage():
    inner = Espresso()
    Milk(inner)
    Syrup(inner, "mint")
    assert inner.cost() == 2.0
    assert inner.description() == "Espresso"


def test_wrapping_none_raises_type_error():
    with pytest.raises(TypeError):
        Sugar(None)
