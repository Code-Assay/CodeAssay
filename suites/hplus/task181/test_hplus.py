import pytest

from src.solution import (
    Circle,
    Rectangle,
    Square,
    AreaVisitor,
    PerimeterVisitor,
    total_area,
)


def test_rule01_dimension_that_is_not_a_number_raises_value_error():
    """Rule 1: Every dimension must be an int or float [...] otherwise raise ValueError"""
    with pytest.raises(ValueError):
        Circle("2")
    with pytest.raises(ValueError):
        Square(None)
    with pytest.raises(ValueError):
        Rectangle(4, [3])


def test_rule02_bool_dimension_raises_value_error():
    """Rule 2: (bool is rejected) [...] otherwise raise ValueError"""
    with pytest.raises(ValueError):
        Circle(True)
    with pytest.raises(ValueError):
        Rectangle(True, 2)
    with pytest.raises(ValueError):
        Rectangle(2, True)


def test_rule03_dimension_not_above_zero_raises_value_error():
    """Rule 3: that is > 0, otherwise raise ValueError"""
    with pytest.raises(ValueError):
        Square(0)
    with pytest.raises(ValueError):
        Circle(-1.5)
    with pytest.raises(ValueError):
        Rectangle(3, 0.0)
    with pytest.raises(ValueError):
        Rectangle(2, -4)


def test_rule05_circle_accept_calls_visit_circle_with_the_circle():
    """Rule 5: Circle.accept calls visitor.visit_circle(self)"""
    calls = []

    class Recorder:
        def visit_circle(self, shape):
            calls.append(("circle", shape))

        def visit_rectangle(self, shape):
            calls.append(("rectangle", shape))

        def visit_square(self, shape):
            calls.append(("square", shape))

    circle = Circle(2.5)
    circle.accept(Recorder())
    assert [name for name, _ in calls] == ["circle"]
    assert calls[0][1] is circle


def test_rule06_rectangle_accept_calls_visit_rectangle_with_the_rectangle():
    """Rule 6: Rectangle.accept calls visitor.visit_rectangle(self)"""
    calls = []

    class Recorder:
        def visit_circle(self, shape):
            calls.append(("circle", shape))

        def visit_rectangle(self, shape):
            calls.append(("rectangle", shape))

        def visit_square(self, shape):
            calls.append(("square", shape))

    rectangle = Rectangle(6, 0.5)
    rectangle.accept(Recorder())
    assert [name for name, _ in calls] == ["rectangle"]
    assert calls[0][1] is rectangle


def test_rule07_square_accept_calls_visit_square_with_the_square():
    """Rule 7: Square.accept calls visitor.visit_square(self)"""
    calls = []

    class Recorder:
        def visit_circle(self, shape):
            calls.append(("circle", shape))

        def visit_rectangle(self, shape):
            calls.append(("rectangle", shape))

        def visit_square(self, shape):
            calls.append(("square", shape))

    square = Square(7)
    square.accept(Recorder())
    assert [name for name, _ in calls] == ["square"]
    assert calls[0][1] is square


def test_rule08_visit_methods_return_a_float_for_int_dimensions():
    """Rule 8: each implementing visit_circle, visit_rectangle, and visit_square, all returning a float"""
    assert isinstance(AreaVisitor().visit_square(Square(4)), float)
    assert isinstance(AreaVisitor().visit_rectangle(Rectangle(2, 7)), float)
    assert isinstance(PerimeterVisitor().visit_square(Square(4)), float)
    assert isinstance(PerimeterVisitor().visit_rectangle(Rectangle(2, 7)), float)
    assert isinstance(AreaVisitor().visit_circle(Circle(3)), float)


def test_rule16_total_area_sums_the_results_of_the_given_visitor():
    """Rule 16: returns the sum of shape.accept(visitor) over all shapes"""
    shapes = [Square(2), Rectangle(1, 3), Square(1.5)]
    assert total_area(shapes, PerimeterVisitor()) == pytest.approx(8.0 + 8.0 + 6.0)

    class Weights:
        def visit_circle(self, shape):
            return 1.0

        def visit_rectangle(self, shape):
            return 10.0

        def visit_square(self, shape):
            return 100.0

    mixed = [Circle(1), Square(1), Square(2), Rectangle(1, 2)]
    assert total_area(mixed, Weights()) == pytest.approx(211.0)
