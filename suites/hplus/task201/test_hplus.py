from src.solution import Beverage, Espresso, Milk, Sugar, Syrup, Tea


def test_rule01_concrete_beverages_are_beverages():
    """Rule 1: Beverage is the base class [...] The concrete beverages are Espresso() [...] and Tea()"""
    assert isinstance(Tea(), Beverage)
    assert isinstance(Espresso(), Beverage)


def test_rule07_wrappers_are_beverages():
    """Rule 7: The wrappers Milk(beverage), Sugar(beverage), and Syrup(beverage, flavor: str) are themselves Beverage subclasses"""
    assert isinstance(Milk(Tea()), Beverage)
    assert isinstance(Sugar(Tea()), Beverage)
    assert isinstance(Syrup(Tea(), "mint"), Beverage)


def test_rule10_sugar_adds_twenty_cents():
    """Rule 10: Sugar adds 0.20"""
    assert Sugar(Espresso()).cost() == 2.2
    assert Sugar(Milk(Tea())).cost() == 2.2


def test_rule16_sugar_is_named_sugar():
    """Rule 16: Milk and Sugar are named [...] and 'Sugar'"""
    assert Sugar(Espresso()).description() == "Espresso, Sugar"
    assert Sugar(Syrup(Tea(), "honey")).description() == "Tea, Syrup(honey), Sugar"
