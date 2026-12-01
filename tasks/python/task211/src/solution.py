import re
from typing import Any, Callable


class Validator:
    """Chainable field validator that reports the first failing rule per field."""

    def __init__(self) -> None:
        self._fields: list[tuple[str, list[tuple[str, Any]]]] = []
        self._rules: list[tuple[str, Any]] | None = None

    def field(self, name: str) -> "Validator":
        if not isinstance(name, str) or not name:
            raise ValueError("field name must be a non-empty str")
        self._rules = []
        self._fields.append((name, self._rules))
        return self

    def _add(self, kind: str, arg: Any) -> "Validator":
        if self._rules is None:
            raise RuntimeError("call field() before adding rules")
        self._rules.append((kind, arg))
        return self

    def required(self) -> "Validator":
        return self._add("required", None)

    def type(self, t: type) -> "Validator":
        return self._add("type", t)

    def min(self, n: Any) -> "Validator":
        return self._add("min", n)

    def max(self, n: Any) -> "Validator":
        return self._add("max", n)

    def matches(self, pattern: str) -> "Validator":
        return self._add("matches", (pattern, re.compile(pattern)))

    def custom(self, fn: Callable[[Any], bool], message: str) -> "Validator":
        return self._add("custom", (fn, message))

    @staticmethod
    def _fails(kind: str, arg: Any, value: Any, name: str) -> str | None:
        if kind == "type":
            bad_bool = isinstance(value, bool) and arg in (int, float)
            if bad_bool or not isinstance(value, arg):
                return f"{name} must be {arg.__name__}"
        elif kind == "min" and value < arg:
            return f"{name} must be >= {arg}"
        elif kind == "max" and value > arg:
            return f"{name} must be <= {arg}"
        elif kind == "matches":
            pattern, compiled = arg
            if not isinstance(value, str) or compiled.fullmatch(value) is None:
                return f"{name} must match {pattern}"
        elif kind == "custom":
            fn, message = arg
            if not fn(value):
                return message
        return None

    def validate(self, data: dict) -> list[str]:
        if not isinstance(data, dict):
            raise TypeError("data must be a dict")
        messages: list[str] = []
        for name, rules in self._fields:
            if name not in data:
                if any(kind == "required" for kind, _ in rules):
                    messages.append(f"{name} is required")
                continue
            for kind, arg in rules:
                if kind == "required":
                    continue
                msg = self._fails(kind, arg, data[name], name)
                if msg is not None:
                    messages.append(msg)
                    break
        return messages
