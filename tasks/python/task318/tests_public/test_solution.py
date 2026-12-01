import pytest

from src.solution import Point


def test_repr_format():
    assert repr(Point(1, 2, "a")) == "Point(x=1.0, y=2.0, label='a')"
    assert repr(Point(0.5, -1)) == "Point(x=0.5, y=-1.0, label='')"


def test_with_unknown_field_raises_type_error():
    p = Point(1, 2)
    with pytest.raises(TypeError):
        p.with_(z=3)
    with pytest.raises(TypeError):
        p.with_(x=1, colour="red")


def test_non_number_coordinates_raise_type_error():
    with pytest.raises(TypeError):
        Point(True, 2)
    with pytest.raises(TypeError):
        Point(1, "2")
    with pytest.raises(TypeError):
        Point(None, 0)
    with pytest.raises(TypeError):
        Point(1, 2).with_(x=False)


def test_immutability_covers_label_new_attributes_and_deletion():
    p = Point(1, 2, "a")
    with pytest.raises(AttributeError):
        p.label = "b"
    with pytest.raises(AttributeError):
        p.extra = 1
    with pytest.raises(AttributeError):
        del p.x
    assert p == Point(1, 2, "a")


def test_non_str_label_raises_type_error():
    with pytest.raises(TypeError):
        Point(1, 2, 3)
    with pytest.raises(TypeError):
        Point(1, 2).with_(label=None)


def test_inequality_and_comparison_with_other_types():
    assert Point(1, 2) != Point(2, 2)
    assert Point(1, 2) != Point(1, 3)
    assert (Point(1, 2) == (1.0, 2.0, "")) is False
    assert (Point(1, 2) == None) is False
