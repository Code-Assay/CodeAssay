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
