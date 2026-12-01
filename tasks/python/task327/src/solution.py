import json
import math
from typing import Any


def _dimension(value: Any, name: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(f"{name} must be a number")
    if not math.isfinite(value) or value <= 0:
        raise ValueError(f"{name} must be > 0")
    return float(value)


def _check_renderer(renderer: Any) -> Any:
    for name in ("render_circle", "render_rectangle"):
        if not callable(getattr(renderer, name, None)):
            raise TypeError(f"renderer lacks callable {name}")
    return renderer


class Shape:
    def __init__(self, renderer: Any) -> None:
        self.renderer = _check_renderer(renderer)

    def set_renderer(self, renderer: Any) -> None:
        self.renderer = _check_renderer(renderer)

    def draw(self) -> str:
        raise NotImplementedError

    def area(self) -> float:
        raise NotImplementedError


class Circle(Shape):
    def __init__(self, renderer: Any, radius: float) -> None:
        super().__init__(renderer)
        self.radius = _dimension(radius, "radius")

    def draw(self) -> str:
        return self.renderer.render_circle(self.radius)

    def area(self) -> float:
        return math.pi * self.radius * self.radius


class Rectangle(Shape):
    def __init__(self, renderer: Any, width: float, height: float) -> None:
        super().__init__(renderer)
        self.width = _dimension(width, "width")
        self.height = _dimension(height, "height")

    def draw(self) -> str:
        return self.renderer.render_rectangle(self.width, self.height)

    def area(self) -> float:
        return self.width * self.height


class TextRenderer:
    def render_circle(self, radius: float) -> str:
        return f"circle r={radius}"

    def render_rectangle(self, width: float, height: float) -> str:
        return f"rect {width}x{height}"


class JsonRenderer:
    @staticmethod
    def _dump(payload: dict) -> str:
        return json.dumps(payload, sort_keys=True, separators=(",", ":"))

    def render_circle(self, radius: float) -> str:
        return self._dump({"type": "circle", "dimensions": {"radius": float(radius)}})

    def render_rectangle(self, width: float, height: float) -> str:
        return self._dump({"type": "rectangle", "dimensions": {"width": float(width), "height": float(height)}})
