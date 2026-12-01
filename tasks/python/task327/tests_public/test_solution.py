import math

import pytest

from src.solution import Circle, JsonRenderer, Rectangle, Shape, TextRenderer


class Recording:
    def __init__(self):
        self.calls = []

    def render_circle(self, radius):
        self.calls.append(("circle", radius))
        return "C"

    def render_rectangle(self, width, height):
        self.calls.append(("rect", width, height))
        return "R"


def test_text_renderer_circle():
    assert Circle(TextRenderer(), 2).draw() == "circle r=2.0"
    assert Circle(TextRenderer(), 0.5).draw() == "circle r=0.5"
    assert TextRenderer().render_rectangle(1.0, 1.5) == "rect 1.0x1.5"


def test_renderer_missing_method_raises_type_error():
    class OnlyCircle:
        def render_circle(self, radius):
            return ""

    with pytest.raises(TypeError):
        Circle(OnlyCircle(), 1)
    with pytest.raises(TypeError):
        Rectangle(object(), 1, 1)
    with pytest.raises(TypeError):
        Shape(None)


def test_non_positive_dimensions_raise_value_error():
    with pytest.raises(ValueError):
        Circle(TextRenderer(), 0)
    with pytest.raises(ValueError):
        Circle(TextRenderer(), -1)
    with pytest.raises(ValueError):
        Rectangle(TextRenderer(), 0, 1)
    with pytest.raises(ValueError):
        Rectangle(TextRenderer(), 1, -0.5)


def test_wrong_dimension_types_raise_type_error():
    with pytest.raises(TypeError):
        Circle(TextRenderer(), True)
    with pytest.raises(TypeError):
        Circle(TextRenderer(), "2")
    with pytest.raises(TypeError):
        Rectangle(TextRenderer(), 2, None)
    with pytest.raises(TypeError):
        Rectangle(TextRenderer(), False, 2)


def test_float_dimensions_render_and_area():
    r = Rectangle(TextRenderer(), 2.5, 1.5)
    assert r.draw() == "rect 2.5x1.5"
    assert r.area() == 3.75
    assert Circle(TextRenderer(), 0.25).draw() == "circle r=0.25"


def test_set_renderer_invalid_keeps_old_renderer():
    class Broken:
        render_circle = 5
        render_rectangle = "no"

    shape = Rectangle(TextRenderer(), 2, 3)
    old = shape.renderer
    with pytest.raises(TypeError):
        shape.set_renderer(Broken())
    with pytest.raises(TypeError):
        shape.set_renderer(None)
    assert shape.renderer is old
    assert shape.draw() == "rect 2.0x3.0"
    with pytest.raises(TypeError):
        Circle(Broken(), 1)
