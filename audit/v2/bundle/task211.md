# task211: Fluent Validator Builder

## Description

Implement class Validator with a fluent, chainable interface. field(name: str) starts rules for a field and returns self; name must be a non-empty str else ValueError. Rule methods return self and apply to the most recent field: required(), type(t: type), min(n), max(n), matches(pattern: str), custom(fn: Callable[[Any], bool], message: str). Calling any rule method before the first field() raises RuntimeError. validate(data: dict) -> list[str] returns messages in declaration order (fields in the order declared, rules in the order added) and returns [] when everything passes; data that is not a dict raises TypeError. Messages: '<field> is required' when a required field is absent from data; '<field> must be <t.__name__>' when isinstance(value, t) is false, and a bool value never satisfies type(int) or type(float); '<field> must be >= <n>' when value < n; '<field> must be <= <n>' when value > n; '<field> must match <pattern>' when the value is not a str or re.fullmatch(pattern, value) is None; the custom message when fn(value) returns a falsy value. A field that is absent from data and has no required() rule produces no messages. For one field, checking stops at the first failing rule, so a field contributes at most one message. Example: v = Validator().field('age').required().type(int).min(3).max(10); v.validate({'age': 12}) == ['age must be <= 10']; v.validate({'age': 5}) == []; v.validate({}) == ['age is required'].

## Reference solution (src/solution.py)

```python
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
```

## Full test suite (tests/test_solution.py)

```python
import pytest

from src.solution import Validator


def age_validator():
    return Validator().field("age").required().type(int).min(3).max(10)


def test_worked_example_from_description():
    v = age_validator()
    assert v.validate({"age": 12}) == ["age must be <= 10"]
    assert v.validate({"age": 5}) == []
    assert v.validate({}) == ["age is required"]


def test_type_mismatch_message_uses_type_name():
    v = Validator().field("age").type(int)
    assert v.validate({"age": "5"}) == ["age must be int"]


def test_rule_before_field_raises_runtime_error():
    with pytest.raises(RuntimeError):
        Validator().required()


def test_missing_optional_field_produces_no_messages():
    v = Validator().field("nick").type(str).min("a")
    assert v.validate({}) == []


def test_min_and_max_boundaries_inclusive():
    v = age_validator()
    assert v.validate({"age": 3}) == []
    assert v.validate({"age": 10}) == []
    assert v.validate({"age": 2}) == ["age must be >= 3"]
    assert v.validate({"age": 11}) == ["age must be <= 10"]


def test_non_dict_data_raises_type_error():
    with pytest.raises(TypeError):
        age_validator().validate(["age"])


def test_bool_is_rejected_for_int_type():
    v = Validator().field("flag").type(int)
    assert v.validate({"flag": True}) == ["flag must be int"]
    assert v.validate({"flag": 1}) == []


def test_empty_field_name_raises_value_error():
    with pytest.raises(ValueError):
        Validator().field("")


def test_matches_uses_fullmatch_and_requires_str():
    v = Validator().field("code").matches(r"[A-Z]{3}")
    assert v.validate({"code": "ABC"}) == []
    assert v.validate({"code": "ABCD"}) == ["code must match [A-Z]{3}"]
    assert v.validate({"code": 123}) == ["code must match [A-Z]{3}"]


def test_custom_rule_uses_given_message():
    v = Validator().field("n").custom(lambda x: x % 2 == 0, "n must be even")
    assert v.validate({"n": 3}) == ["n must be even"]
    assert v.validate({"n": 4}) == []


def test_messages_follow_declaration_order_across_fields():
    v = Validator().field("b").required().field("a").required()
    assert v.validate({}) == ["b is required", "a is required"]


def test_first_failing_rule_stops_checks_for_that_field():
    v = Validator().field("age").type(int).min(3).max(10)
    assert v.validate({"age": "x"}) == ["age must be int"]


def test_rule_methods_return_the_same_validator():
    v = Validator()
    assert v.field("x") is v
    assert v.required() is v
    assert v.min(1) is v


def test_required_reported_regardless_of_rule_position():
    v = Validator().field("x").type(int).min(3).required()
    assert v.validate({}) == ["x is required"]
    assert v.validate({"x": 5}) == []
    assert v.validate({"x": 1}) == ["x must be >= 3"]
```
