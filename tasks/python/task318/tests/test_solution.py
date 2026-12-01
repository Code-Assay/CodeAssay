import pytest

from src.solution import Point


def test_worked_example():
    p = Point(1, 2)
    q = p.with_(y=5)
    assert q == Point(1, 5)
    assert p.y == 2
    with pytest.raises(AttributeError):
        p.x = 3


def test_repr_format():
    assert repr(Point(1, 2, "a")) == "Point(x=1.0, y=2.0, label='a')"
    assert repr(Point(0.5, -1)) == "Point(x=0.5, y=-1.0, label='')"


def test_equality_and_hash_include_label():
    assert Point(1, 2, "a") == Point(1.0, 2.0, "a")
    assert hash(Point(1, 2, "a")) == hash(Point(1.0, 2.0, "a"))
    assert Point(1, 2, "a") != Point(1, 2, "b")
    assert len({Point(1, 2), Point(1, 2), Point(2, 1)}) == 2


def test_with_unknown_field_raises_type_error():
    p = Point(1, 2)
    with pytest.raises(TypeError):
        p.with_(z=3)
    with pytest.raises(TypeError):
        p.with_(x=1, colour="red")


def test_translated_keeps_label_and_original():
    p = Point(1, 2, "home")
    t = p.translated(3, -1)
    assert t == Point(4, 1, "home")
    assert t.label == "home"
    assert p == Point(1, 2, "home")
    assert p.translated(0, 0) == p


def test_non_number_coordinates_raise_type_error():
    with pytest.raises(TypeError):
        Point(True, 2)
    with pytest.raises(TypeError):
        Point(1, "2")
    with pytest.raises(TypeError):
        Point(None, 0)
    with pytest.raises(TypeError):
        Point(1, 2).with_(x=False)


def test_distance_to():
    assert Point(0, 0).distance_to(Point(3, 4)) == 5.0
    assert Point(1, 1).distance_to(Point(1, 1)) == 0.0
    assert Point(-1, -1).distance_to(Point(1, 1)) == pytest.approx(2.8284271247)


def test_immutability_covers_label_new_attributes_and_deletion():
    p = Point(1, 2, "a")
    with pytest.raises(AttributeError):
        p.label = "b"
    with pytest.raises(AttributeError):
        p.extra = 1
    with pytest.raises(AttributeError):
        del p.x
    assert p == Point(1, 2, "a")


def test_with_no_changes_returns_equal_new_instance():
    p = Point(1, 2, "a")
    q = p.with_()
    assert q == p
    assert q is not p
    r = p.with_(x=9, y=8, label="z")
    assert (r.x, r.y, r.label) == (9.0, 8.0, "z")
    assert isinstance(r.x, float)


def test_non_str_label_raises_type_error():
    with pytest.raises(TypeError):
        Point(1, 2, 3)
    with pytest.raises(TypeError):
        Point(1, 2).with_(label=None)


def test_distance_to_non_point_raises_type_error():
    with pytest.raises(TypeError):
        Point(0, 0).distance_to((3, 4))
    with pytest.raises(TypeError):
        Point(0, 0).distance_to(None)


def test_inequality_and_comparison_with_other_types():
    assert Point(1, 2) != Point(2, 2)
    assert Point(1, 2) != Point(1, 3)
    assert (Point(1, 2) == (1.0, 2.0, "")) is False
    assert (Point(1, 2) == None) is False


def test_with_rejects_unknown_fields():
    p = Point(1, 2)
    with pytest.raises(TypeError):
        p.with_(z=3)
    with pytest.raises(TypeError):
        p.with_(x=5, bogus=1)
    assert p.with_(x=5) == Point(5, 2)
