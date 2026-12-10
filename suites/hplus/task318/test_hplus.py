import pytest

from src.solution import Point


def test_rule01_coordinate_that_is_not_a_number_raises_type_error():
    """Rule 1: x and y must be int or float [...] (TypeError otherwise)"""
    with pytest.raises(TypeError):
        Point("3", 4)
    with pytest.raises(TypeError):
        Point(0, "7.5")
    with pytest.raises(TypeError):
        Point(6, [1])


def test_rule02_bool_coordinate_raises_type_error():
    """Rule 2: and not bool"""
    with pytest.raises(TypeError):
        Point(False, 0.5)
    with pytest.raises(TypeError):
        Point(0, True)


def test_rule04_label_that_is_not_a_str_raises_type_error():
    """Rule 4: label must be str (TypeError)"""
    with pytest.raises(TypeError):
        Point(0, 0, None)
    with pytest.raises(TypeError):
        Point(0, 0, 7.5)
    with pytest.raises(TypeError):
        Point(0, 0, ["a"])


def test_rule06_assigning_a_new_attribute_raises_attribute_error():
    """Rule 6: or new, raises AttributeError"""
    p = Point(3, 4, "c")
    with pytest.raises(AttributeError):
        p.z = 0
    with pytest.raises(AttributeError):
        p.colour = "red"


def test_rule07_deleting_an_attribute_raises_attribute_error():
    """Rule 7: and deleting an attribute raises AttributeError"""
    p = Point(3, 4, "c")
    with pytest.raises(AttributeError):
        del p.y
    with pytest.raises(AttributeError):
        del p.label


def test_rule11_with_validates_the_new_values():
    """Rule 11: and the new values are validated like the constructor"""
    p = Point(3, 4, "c")
    with pytest.raises(TypeError):
        p.with_(y=True)
    with pytest.raises(TypeError):
        p.with_(x="3")
    with pytest.raises(TypeError):
        p.with_(label=5)


def test_rule14_comparing_with_a_non_point_returns_false():
    """Rule 14: comparing with a non-Point returns False"""
    p = Point(3, 4, "c")
    assert (p == "c") is False
    assert (p == [3.0, 4.0, "c"]) is False
    assert (p == 3.0) is False


def test_rule19_repr_form():
    """Rule 19: repr gives the form Point(x=1.0, y=2.0, label='a')"""
    assert repr(Point(3, 4.5, "home")) == "Point(x=3.0, y=4.5, label='home')"
    assert repr(Point(-2.25, 7, "b")) == "Point(x=-2.25, y=7.0, label='b')"
