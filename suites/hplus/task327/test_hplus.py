from decimal import Decimal
from fractions import Fraction

import pytest

from src.solution import Circle, JsonRenderer, Rectangle, Shape, TextRenderer


def test_rule03_renderer_with_a_missing_attribute_raises_type_error():
    """Rule 3: raises TypeError when either attribute is missing"""

    class OnlyRectangle:
        def render_rectangle(self, width, height):
            return ""

    class NoRectangle:
        def render_circle(self, radius):
            return ""

        def render_square(self, side):
            return ""

    class Neither:
        pass

    with pytest.raises(TypeError):
        Shape(OnlyRectangle())
    with pytest.raises(TypeError):
        Shape(NoRectangle())
    with pytest.raises(TypeError):
        Shape(Neither())


def test_rule04_renderer_with_an_attribute_that_is_not_callable_raises_type_error():
    """Rule 4: or not callable"""

    class CircleIsText:
        render_circle = "circle"

        def render_rectangle(self, width, height):
            return ""

    class RectangleIsList:
        render_rectangle = ["rect"]

        def render_circle(self, radius):
            return ""

    with pytest.raises(TypeError):
        Shape(CircleIsText())
    with pytest.raises(TypeError):
        Shape(RectangleIsList())


def test_rule05_set_renderer_returns_none():
    """Rule 5: set_renderer(self, renderer) -> None"""
    shape = Rectangle(TextRenderer(), 3, 4)
    assert shape.set_renderer(JsonRenderer()) is None


def test_rule07_set_renderer_makes_the_same_check():
    """Rule 7: with the same check"""

    class OnlyRectangle:
        def render_rectangle(self, width, height):
            return ""

    class CircleIsText:
        render_circle = "circle"

        def render_rectangle(self, width, height):
            return ""

    shape = Circle(TextRenderer(), 3)
    with pytest.raises(TypeError):
        shape.set_renderer(OnlyRectangle())
    with pytest.raises(TypeError):
        shape.set_renderer(CircleIsText())
    with pytest.raises(TypeError):
        shape.set_renderer("text")


def test_rule08_failed_set_renderer_leaves_the_old_renderer():
    """Rule 8: and leaves the old renderer in place when the check fails"""

    class OnlyCircle:
        def render_circle(self, radius):
            return ""

    class RectangleIsNumber:
        render_rectangle = 7

        def render_circle(self, radius):
            return ""

    old = JsonRenderer()
    shape = Circle(old, 5)
    with pytest.raises(TypeError):
        shape.set_renderer(OnlyCircle())
    assert shape.renderer is old
    with pytest.raises(TypeError):
        shape.set_renderer(RectangleIsNumber())
    assert shape.renderer is old


def test_rule11_dimension_of_another_type_raises_type_error():
    """Rule 11: each dimension must be an int or float [...] (TypeError)"""
    for bad in (Fraction(3, 2), Decimal("2.5"), "3.5", [2]):
        with pytest.raises(TypeError):
            Circle(TextRenderer(), bad)
    with pytest.raises(TypeError):
        Rectangle(TextRenderer(), Fraction(3, 2), 2)
    with pytest.raises(TypeError):
        Rectangle(TextRenderer(), 2, Decimal("2.5"))


def test_rule12_bool_dimension_raises_type_error():
    """Rule 12: and not bool (TypeError)"""
    with pytest.raises(TypeError):
        Circle(JsonRenderer(), True)
    with pytest.raises(TypeError):
        Rectangle(TextRenderer(), 3, True)
    with pytest.raises(TypeError):
        Rectangle(JsonRenderer(), True, 3)


def test_rule15_zero_dimension_raises_value_error():
    """Rule 15: > 0 [...] zero [...] raise ValueError)"""
    with pytest.raises(ValueError):
        Circle(JsonRenderer(), 0.0)
    with pytest.raises(ValueError):
        Rectangle(TextRenderer(), 5, 0)
    with pytest.raises(ValueError):
        Rectangle(JsonRenderer(), 0.0, 0.0)


def test_rule16_negative_dimension_raises_value_error():
    """Rule 16: > 0 [...] and negatives raise ValueError)"""
    with pytest.raises(ValueError):
        Circle(TextRenderer(), -2.5)
    with pytest.raises(ValueError):
        Rectangle(JsonRenderer(), -3, 4)
    with pytest.raises(ValueError):
        Rectangle(TextRenderer(), 4, -1e-9)
