# task318: Immutable Point with Copy Update

## Description

Implement class Point(x: float, y: float, label: str = ''), an immutable value object. x and y must be int or float and not bool (TypeError otherwise) and are stored as float; label must be str (TypeError). Instances are immutable: assigning to any attribute, existing or new, raises AttributeError, and deleting an attribute raises AttributeError (use __slots__ with a __setattr__ override, or a frozen dataclass). with_(self, **changes) -> Point returns a new Point with the named fields replaced and the others kept; a keyword that is not x, y, or label raises TypeError, and the new values are validated like the constructor. Two points are equal when x, y, and label are all equal, and equal points have equal hashes; comparing with a non-Point returns False. translated(self, dx: float, dy: float) -> Point returns a new Point moved by dx and dy with the same label. distance_to(self, other: Point) -> float returns the Euclidean distance; a non-Point other raises TypeError. repr gives the form Point(x=1.0, y=2.0, label='a'). Example: p = Point(1, 2); q = p.with_(y=5); q == Point(1, 5); p.y == 2 still; setting p.x = 3 raises AttributeError.

## Reference solution (src/solution.py)

```python
import math
from typing import Any

_FIELDS = ("x", "y", "label")


def _number(value: Any, name: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(f"{name} must be a number")
    return float(value)


class Point:
    __slots__ = _FIELDS

    def __init__(self, x: float, y: float, label: str = "") -> None:
        if not isinstance(label, str):
            raise TypeError("label must be str")
        object.__setattr__(self, "x", _number(x, "x"))
        object.__setattr__(self, "y", _number(y, "y"))
        object.__setattr__(self, "label", label)

    def __setattr__(self, name: str, value: Any) -> None:
        raise AttributeError("Point is immutable")

    def __delattr__(self, name: str) -> None:
        raise AttributeError("Point is immutable")

    def with_(self, **changes: Any) -> "Point":
        unknown = set(changes) - set(_FIELDS)
        if unknown:
            raise TypeError(f"unknown fields: {sorted(unknown)}")
        values = {name: getattr(self, name) for name in _FIELDS}
        values.update(changes)
        return Point(**values)

    def translated(self, dx: float, dy: float) -> "Point":
        return Point(self.x + _number(dx, "dx"), self.y + _number(dy, "dy"), self.label)

    def distance_to(self, other: "Point") -> float:
        if not isinstance(other, Point):
            raise TypeError("other must be a Point")
        return math.hypot(self.x - other.x, self.y - other.y)

    def _key(self) -> tuple[float, float, str]:
        return (self.x, self.y, self.label)

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Point):
            return False
        return self._key() == other._key()

    def __hash__(self) -> int:
        return hash(self._key())

    def __repr__(self) -> str:
        return f"Point(x={self.x!r}, y={self.y!r}, label={self.label!r})"
```

## Full test suite (tests/test_solution.py)

```python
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
```
