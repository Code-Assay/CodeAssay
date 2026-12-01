# task207: Specification Pattern (Composable Predicates)

## Description

Implement the Specification pattern for dict items. Spec is the base class with is_satisfied_by(item: dict) -> bool and describe() -> str, and it supports the operators spec & other (both must hold), spec | other (either holds), and ~spec (negation). Combining a Spec with anything that is not a Spec through & or | raises TypeError. The concrete specs are Equals(field, value), true when field is in item and item[field] == value; GreaterThan(field, value), true when field is in item and item[field] > value (so a value equal to the threshold is not greater); Contains(field, substring), true when field is in item and substring in item[field]; and HasKey(field), true when field is in item. A missing field makes Equals, GreaterThan, and Contains return False and never raises. filter_items(spec: Spec, items: list[dict]) -> list[dict] returns the item objects for which spec holds, in their original order. describe() renders a value as '"' + value + '"' when it is a str and as str(value) otherwise, and renders Equals as field + ' == ' + value, GreaterThan as field + ' > ' + value, Contains as field + ' contains ' + value, HasKey as 'has ' + field, an and as '(' + left + ' AND ' + right + ')', an or as '(' + left + ' OR ' + right + ')', and a negation as 'NOT (' + inner + ')' where inner is the full description of the negated spec, so negating a combined spec gives 'NOT ((a == 1 AND has b))'. For example, spec = GreaterThan('age', 30) & ~Equals('name', 'bob') and items = [{'name': 'ann', 'age': 40}, {'name': 'bob', 'age': 50}, {'name': 'cy', 'age': 20}, {'age': 35}] give filter_items(spec, items) == [{'name': 'ann', 'age': 40}, {'age': 35}] and spec.describe() == '(age > 30 AND NOT (name == "bob"))'.

## Reference solution (src/solution.py)

```python
from __future__ import annotations


def _render(value) -> str:
    return f'"{value}"' if isinstance(value, str) else str(value)


class Spec:
    def is_satisfied_by(self, item: dict) -> bool:
        raise NotImplementedError

    def describe(self) -> str:
        raise NotImplementedError

    def __and__(self, other: "Spec") -> "Spec":
        return _Binary(self, other, "AND", lambda a, b: a and b)

    def __or__(self, other: "Spec") -> "Spec":
        return _Binary(self, other, "OR", lambda a, b: a or b)

    def __invert__(self) -> "Spec":
        return _Not(self)


class _Binary(Spec):
    def __init__(self, left: Spec, right: Spec, word: str, op) -> None:
        if not isinstance(left, Spec) or not isinstance(right, Spec):
            raise TypeError("can only combine Spec with Spec")
        self.left, self.right, self.word, self.op = left, right, word, op

    def is_satisfied_by(self, item: dict) -> bool:
        return self.op(self.left.is_satisfied_by(item), self.right.is_satisfied_by(item))

    def describe(self) -> str:
        return f"({self.left.describe()} {self.word} {self.right.describe()})"


class _Not(Spec):
    def __init__(self, inner: Spec) -> None:
        self.inner = inner

    def is_satisfied_by(self, item: dict) -> bool:
        return not self.inner.is_satisfied_by(item)

    def describe(self) -> str:
        return f"NOT ({self.inner.describe()})"


class _FieldSpec(Spec):
    symbol = ""

    def __init__(self, field: str, value=None) -> None:
        self.field, self.value = field, value

    def test(self, actual) -> bool:
        raise NotImplementedError

    def is_satisfied_by(self, item: dict) -> bool:
        return self.field in item and self.test(item[self.field])

    def describe(self) -> str:
        return f"{self.field} {self.symbol} {_render(self.value)}"


class Equals(_FieldSpec):
    symbol = "=="

    def test(self, actual) -> bool:
        return actual == self.value


class GreaterThan(_FieldSpec):
    symbol = ">"

    def test(self, actual) -> bool:
        return actual > self.value


class Contains(_FieldSpec):
    symbol = "contains"

    def test(self, actual) -> bool:
        return self.value in actual


class HasKey(_FieldSpec):
    def test(self, actual) -> bool:
        return True

    def describe(self) -> str:
        return f"has {self.field}"


def filter_items(spec: Spec, items: list[dict]) -> list[dict]:
    return [item for item in items if spec.is_satisfied_by(item)]
```

## Full test suite (tests/test_solution.py)

```python
import pytest

from src.solution import Contains, Equals, GreaterThan, HasKey, Spec, filter_items

ITEMS = [{"name": "ann", "age": 40}, {"name": "bob", "age": 50}, {"name": "cy", "age": 20}, {"age": 35}]


def test_worked_example():
    spec = GreaterThan("age", 30) & ~Equals("name", "bob")
    assert filter_items(spec, ITEMS) == [{"name": "ann", "age": 40}, {"age": 35}]
    assert spec.describe() == '(age > 30 AND NOT (name == "bob"))'


def test_or_filter_and_describe():
    spec = Equals("x", 1) | HasKey("y")
    items = [{"x": 1}, {"x": 2}, {"y": None}, {"z": 0}]
    assert filter_items(spec, items) == [{"x": 1}, {"y": None}]
    assert spec.describe() == "(x == 1 OR has y)"


def test_empty_items_gives_empty_list():
    assert filter_items(HasKey("a"), []) == []
    assert filter_items(~HasKey("a"), []) == []


def test_greater_than_boundary():
    spec = GreaterThan("age", 30)
    assert spec.is_satisfied_by({"age": 31}) is True
    assert spec.is_satisfied_by({"age": 30}) is False
    assert spec.is_satisfied_by({"age": 29}) is False


def test_and_with_non_spec_raises_type_error():
    with pytest.raises(TypeError):
        Equals("a", 1) & 5


def test_or_with_non_spec_raises_type_error():
    with pytest.raises(TypeError):
        Equals("a", 1) | "x"


def test_missing_field_is_false_never_raises():
    item = {"other": 1}
    assert Equals("name", "ann").is_satisfied_by(item) is False
    assert GreaterThan("age", 0).is_satisfied_by(item) is False
    assert Contains("name", "a").is_satisfied_by(item) is False
    assert HasKey("name").is_satisfied_by(item) is False
    assert HasKey("other").is_satisfied_by(item) is True
    assert (~Equals("name", "ann")).is_satisfied_by(item) is True


def test_contains_substring_and_describe():
    spec = Contains("name", "ob")
    assert filter_items(spec, ITEMS) == [{"name": "bob", "age": 50}]
    assert spec.describe() == 'name contains "ob"'


def test_filter_preserves_order_and_identity():
    items = [{"v": 3}, {"v": 1}, {"v": 2}, {"v": 5}]
    out = filter_items(GreaterThan("v", 1), items)
    assert out == [{"v": 3}, {"v": 2}, {"v": 5}]
    assert out[0] is items[0]
    assert out[2] is items[3]


def test_describe_quotes_only_strings():
    assert Equals("age", 30).describe() == "age == 30"
    assert Equals("name", "ann").describe() == 'name == "ann"'
    assert Equals("flag", True).describe() == "flag == True"
    assert GreaterThan("score", 1.5).describe() == "score > 1.5"


def test_negating_combined_spec():
    spec = ~(Equals("a", 1) & HasKey("b"))
    assert spec.describe() == "NOT ((a == 1 AND has b))"
    assert spec.is_satisfied_by({"a": 1, "b": 0}) is False
    assert spec.is_satisfied_by({"a": 1}) is True
    assert isinstance(spec, Spec)


def test_non_spec_on_left_raises_type_error():
    with pytest.raises(TypeError):
        5 & Equals("a", 1)
    with pytest.raises(TypeError):
        None | HasKey("a")
```
