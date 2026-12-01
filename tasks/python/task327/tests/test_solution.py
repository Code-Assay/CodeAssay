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


def test_worked_example():
    assert Circle(JsonRenderer(), 1).draw() == '{"dimensions":{"radius":1.0},"type":"circle"}'
    assert Rectangle(TextRenderer(), 2, 3).draw() == "rect 2.0x3.0"


def test_text_renderer_circle():
    assert Circle(TextRenderer(), 2).draw() == "circle r=2.0"
    assert Circle(TextRenderer(), 0.5).draw() == "circle r=0.5"
    assert TextRenderer().render_rectangle(1.0, 1.5) == "rect 1.0x1.5"


def test_set_renderer_switches_at_runtime():
    shape = Circle(TextRenderer(), 2)
    assert shape.draw() == "circle r=2.0"
    shape.set_renderer(JsonRenderer())
    assert shape.draw() == '{"dimensions":{"radius":2.0},"type":"circle"}'
    rec = Recording()
    shape.set_renderer(rec)
    assert shape.draw() == "C"
    assert rec.calls == [("circle", 2.0)]
    assert shape.renderer is rec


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


def test_area_computed_in_abstraction():
    assert Circle(Recording(), 1).area() == pytest.approx(math.pi)
    assert Circle(Recording(), 2).area() == pytest.approx(4 * math.pi)
    assert Rectangle(Recording(), 2, 3).area() == 6.0
    assert Rectangle(Recording(), 0.5, 0.5).area() == 0.25


def test_non_positive_dimensions_raise_value_error():
    with pytest.raises(ValueError):
        Circle(TextRenderer(), 0)
    with pytest.raises(ValueError):
        Circle(TextRenderer(), -1)
    with pytest.raises(ValueError):
        Rectangle(TextRenderer(), 0, 1)
    with pytest.raises(ValueError):
        Rectangle(TextRenderer(), 1, -0.5)


def test_json_renderer_rectangle_exact_string():
    assert Rectangle(JsonRenderer(), 2, 3).draw() == '{"dimensions":{"height":3.0,"width":2.0},"type":"rectangle"}'
    assert JsonRenderer().render_rectangle(1.5, 4.0) == '{"dimensions":{"height":4.0,"width":1.5},"type":"rectangle"}'


def test_wrong_dimension_types_raise_type_error():
    with pytest.raises(TypeError):
        Circle(TextRenderer(), True)
    with pytest.raises(TypeError):
        Circle(TextRenderer(), "2")
    with pytest.raises(TypeError):
        Rectangle(TextRenderer(), 2, None)
    with pytest.raises(TypeError):
        Rectangle(TextRenderer(), False, 2)


def test_dimensions_stored_as_floats_and_passed_through():
    c = Circle(TextRenderer(), 2)
    assert c.radius == 2.0 and isinstance(c.radius, float)
    r = Rectangle(TextRenderer(), 4, 5)
    assert (r.width, r.height) == (4.0, 5.0)
    assert isinstance(r.width, float) and isinstance(r.height, float)
    rec = Recording()
    Rectangle(rec, 4, 5).draw()
    assert rec.calls == [("rect", 4.0, 5.0)]


def test_float_dimensions_render_and_area():
    r = Rectangle(TextRenderer(), 2.5, 1.5)
    assert r.draw() == "rect 2.5x1.5"
    assert r.area() == 3.75
    assert Circle(TextRenderer(), 0.25).draw() == "circle r=0.25"


def test_base_shape_methods_raise_not_implemented():
    shape = Shape(TextRenderer())
    with pytest.raises(NotImplementedError):
        shape.draw()
    with pytest.raises(NotImplementedError):
        shape.area()
    assert isinstance(Circle(TextRenderer(), 1), Shape)
    assert isinstance(Rectangle(TextRenderer(), 1, 1), Shape)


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


def test_non_finite_dimensions_raise_value_error():
    for bad in (float("nan"), float("inf"), -float("inf")):
        with pytest.raises(ValueError):
            Circle(TextRenderer(), bad)
        with pytest.raises(ValueError):
            Rectangle(TextRenderer(), bad, 1)
        with pytest.raises(ValueError):
            Rectangle(TextRenderer(), 1, bad)
