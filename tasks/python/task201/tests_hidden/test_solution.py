import pytest

from src.solution import Beverage, Espresso, Milk, Sugar, Syrup, Tea


def test_worked_example():
    b = Syrup(Milk(Espresso()), "vanilla")
    assert b.cost() == 3.2
    assert b.description() == "Espresso, Milk, Syrup(vanilla)"


def test_plain_espresso():
    e = Espresso()
    assert e.cost() == 2.0
    assert e.description() == "Espresso"


def test_same_wrapper_twice_is_charged_twice():
    b = Milk(Milk(Tea()))
    assert b.cost() == 2.5
    assert b.description() == "Tea, Milk, Milk"


def test_wrapping_a_string_raises_type_error():
    with pytest.raises(TypeError):
        Milk("espresso")


def test_two_syrups_keep_application_order():
    b = Syrup(Syrup(Espresso(), "vanilla"), "caramel")
    assert b.description() == "Espresso, Syrup(vanilla), Syrup(caramel)"
    assert b.cost() == 3.4


def test_wrapping_does_not_change_inner_beverage():
    inner = Espresso()
    Milk(inner)
    Syrup(inner, "mint")
    assert inner.cost() == 2.0
    assert inner.description() == "Espresso"
