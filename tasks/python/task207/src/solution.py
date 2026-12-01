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
