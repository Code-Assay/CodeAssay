# task201: Decorator Pattern (Beverage Pricing)

## Description

Implement the Decorator pattern for beverage pricing. Beverage is the base class with two methods, cost() -> float and description() -> str. The concrete beverages are Espresso() with cost 2.00 and description 'Espresso', and Tea() with cost 1.50 and description 'Tea'. The wrappers Milk(beverage), Sugar(beverage), and Syrup(beverage, flavor: str) are themselves Beverage subclasses that wrap any Beverage, including another wrapper. Milk adds 0.50, Sugar adds 0.20, and Syrup adds 0.70 to the cost of the wrapped beverage. cost() returns the total rounded to 2 decimal places with round(x, 2). description() returns the base description followed by the wrapper names in the order they were applied, joined by ', '; Milk and Sugar are named 'Milk' and 'Sugar', and Syrup is named 'Syrup(' + flavor + ')'. Wrapping with the same wrapper twice is allowed and each layer is charged and listed. Wrapping does not change the wrapped beverage. Passing anything that is not a Beverage to a wrapper raises TypeError. For example, b = Syrup(Milk(Espresso()), 'vanilla') has b.cost() == 3.2 and b.description() == 'Espresso, Milk, Syrup(vanilla)'.

## Reference solution (src/solution.py)

```python
from __future__ import annotations


class Beverage:
    def cost(self) -> float:
        raise NotImplementedError

    def description(self) -> str:
        raise NotImplementedError


class Espresso(Beverage):
    def cost(self) -> float:
        return 2.00

    def description(self) -> str:
        return "Espresso"


class Tea(Beverage):
    def cost(self) -> float:
        return 1.50

    def description(self) -> str:
        return "Tea"


class _Wrapper(Beverage):
    extra = 0.0

    def __init__(self, beverage: Beverage) -> None:
        if not isinstance(beverage, Beverage):
            raise TypeError("can only wrap a Beverage")
        self._inner = beverage

    def name(self) -> str:
        return type(self).__name__

    def cost(self) -> float:
        return round(self._inner.cost() + self.extra, 2)

    def description(self) -> str:
        return f"{self._inner.description()}, {self.name()}"


class Milk(_Wrapper):
    extra = 0.50


class Sugar(_Wrapper):
    extra = 0.20


class Syrup(_Wrapper):
    extra = 0.70

    def __init__(self, beverage: Beverage, flavor: str) -> None:
        super().__init__(beverage)
        self.flavor = flavor

    def name(self) -> str:
        return f"Syrup({self.flavor})"
```

## Full test suite (tests/test_solution.py)

```python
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
```
