# task325: Boolean Expression Interpreter

## Description

Implement an interpreter for boolean expressions built from node classes that share a base class Expr. Var(name: str) is a variable (a non-str name raises TypeError); Const(value: bool) is a constant (a non-bool value, including 0 and 1, raises TypeError); Not(expr), And(left, right), and Or(left, right) take child nodes, and a child that is not an Expr raises TypeError. Every node has evaluate(self, env: dict[str, bool]) -> bool, where a variable missing from env raises KeyError and an env value that is not a bool raises TypeError; variables(self) -> list[str] returns the distinct variable names in the expression sorted in ascending order; to_string(self) -> str renders Var as its name, Const as 'true' or 'false', Not as '!' followed directly by the child, And as '(' + left + ' & ' + right + ')', and Or as '(' + left + ' | ' + right + ')', with parentheses around every And and Or. simplify(self) -> Expr returns a new expression without changing the original: the children are simplified first, then And with a Const(False) side becomes Const(False) and with a Const(True) side becomes the other side; Or with a Const(True) side becomes Const(True) and with a Const(False) side becomes the other side; Not(Const(x)) becomes Const(not x); Not(Not(e)) becomes e; otherwise the node is rebuilt from the simplified children. Var and Const simplify to themselves. Nodes compare equal when they have the same class and structurally equal fields, and equal nodes have equal hashes. Example: And(Var('a'), Const(True)).simplify() == Var('a') and Or(Var('a'), Const(True)).to_string() == '(a | true)'.

## Reference solution (src/solution.py)

```python
class Expr:
    _fields: tuple[str, ...] = ()

    def _key(self) -> tuple: return (type(self).__name__,) + tuple(getattr(self, f) for f in self._fields)
    def __eq__(self, other: object) -> bool: return isinstance(other, Expr) and self._key() == other._key()
    def __hash__(self) -> int: return hash(self._key())
    def simplify(self) -> "Expr": return self

    def variables(self) -> list[str]:
        names: set[str] = set()
        for child in (getattr(self, f) for f in self._fields):
            names.update(child.variables() if isinstance(child, Expr) else ())
        return sorted(names)


def _child(value: object) -> Expr:
    if not isinstance(value, Expr):
        raise TypeError("child must be an Expr")
    return value


class _Leaf(Expr):
    _type: type = object

    def __init__(self, value: object) -> None:
        if not isinstance(value, self._type):
            raise TypeError(f"{self._fields[0]} must be {self._type.__name__}")
        setattr(self, self._fields[0], value)


class Var(_Leaf):
    _fields, _type = ("name",), str

    def evaluate(self, env: dict[str, bool]) -> bool:
        value = env[self.name]
        if not isinstance(value, bool):
            raise TypeError(f"value of {self.name!r} must be bool")
        return value

    def variables(self) -> list[str]: return [self.name]
    def to_string(self) -> str: return self.name


class Const(_Leaf):
    _fields, _type = ("value",), bool

    def evaluate(self, env: dict[str, bool]) -> bool: return self.value
    def to_string(self) -> str: return "true" if self.value else "false"


class Not(Expr):
    _fields = ("expr",)

    def __init__(self, expr: Expr) -> None: self.expr = _child(expr)
    def evaluate(self, env: dict[str, bool]) -> bool: return not self.expr.evaluate(env)
    def to_string(self) -> str: return "!" + self.expr.to_string()

    def simplify(self) -> Expr:
        inner = self.expr.simplify()
        if isinstance(inner, Const):
            return Const(not inner.value)
        return inner.expr if isinstance(inner, Not) else Not(inner)


class _Binary(Expr):
    _fields = ("left", "right")
    _symbol, _absorb = "", False  # _absorb is the constant that fixes the result alone

    def __init__(self, left: Expr, right: Expr) -> None: self.left, self.right = _child(left), _child(right)
    def to_string(self) -> str: return f"({self.left.to_string()} {self._symbol} {self.right.to_string()})"

    def evaluate(self, env: dict[str, bool]) -> bool:
        left, right = self.left.evaluate(env), self.right.evaluate(env)
        return (left or right) if self._absorb else (left and right)

    def simplify(self) -> Expr:
        left, right = self.left.simplify(), self.right.simplify()
        for side, other in ((left, right), (right, left)):
            if isinstance(side, Const):
                return side if side.value == self._absorb else other
        return type(self)(left, right)


class And(_Binary):
    _symbol, _absorb = "&", False


class Or(_Binary):
    _symbol, _absorb = "|", True
```

## Full test suite (tests/test_solution.py)

```python
import pytest

from src.solution import And, Const, Expr, Not, Or, Var

A, B, C = Var("a"), Var("b"), Var("c")


def test_worked_example():
    assert And(Var("a"), Const(True)).simplify() == Var("a")
    assert Or(Var("a"), Const(True)).to_string() == "(a | true)"


def test_evaluate_nested_expression():
    expr = Or(And(A, Not(B)), C)
    assert expr.evaluate({"a": True, "b": False, "c": False}) is True
    assert expr.evaluate({"a": True, "b": True, "c": False}) is False
    assert expr.evaluate({"a": False, "b": True, "c": True}) is True
    assert Const(False).evaluate({}) is False
    assert Not(Const(False)).evaluate({}) is True


def test_variables_sorted_and_distinct():
    expr = Or(And(Var("z"), Var("a")), And(Not(Var("m")), Var("a")))
    assert expr.variables() == ["a", "m", "z"]
    assert Const(True).variables() == []
    assert Not(Var("q")).variables() == ["q"]


def test_missing_variable_raises_key_error():
    with pytest.raises(KeyError):
        And(A, B).evaluate({"a": True})
    with pytest.raises(KeyError):
        Var("x").evaluate({})


def test_simplify_constant_folding_for_and_and_or():
    assert And(A, Const(False)).simplify() == Const(False)
    assert And(Const(False), A).simplify() == Const(False)
    assert And(Const(True), A).simplify() == A
    assert Or(Const(True), A).simplify() == Const(True)
    assert Or(A, Const(False)).simplify() == A
    assert Or(Const(False), A).simplify() == A
    assert And(Const(True), Const(False)).simplify() == Const(False)


def test_non_bool_env_value_raises_type_error():
    with pytest.raises(TypeError):
        A.evaluate({"a": 1})
    with pytest.raises(TypeError):
        Or(A, B).evaluate({"a": False, "b": "yes"})


def test_to_string_with_nesting_and_not():
    expr = And(Not(Or(A, B)), Not(Not(Const(False))))
    assert expr.to_string() == "(!(a | b) & !!false)"
    assert Or(And(A, B), C).to_string() == "((a & b) | c)"
    assert Const(True).to_string() == "true"
    assert Not(A).to_string() == "!a"


def test_const_and_var_reject_wrong_types():
    with pytest.raises(TypeError):
        Const(1)
    with pytest.raises(TypeError):
        Const(0)
    with pytest.raises(TypeError):
        Const("true")
    with pytest.raises(TypeError):
        Var(5)
    with pytest.raises(TypeError):
        Var(None)


def test_non_expr_children_raise_type_error():
    with pytest.raises(TypeError):
        Not(True)
    with pytest.raises(TypeError):
        And(A, "b")
    with pytest.raises(TypeError):
        Or(None, A)


def test_simplify_not_rules():
    assert Not(Const(True)).simplify() == Const(False)
    assert Not(Const(False)).simplify() == Const(True)
    assert Not(Not(A)).simplify() == A
    assert Not(A).simplify() == Not(A)
    assert Not(Not(Not(A))).simplify() == Not(A)
    assert Not(And(A, Const(False))).simplify() == Const(True)


def test_structural_equality_and_hash():
    assert And(A, B) == And(Var("a"), Var("b"))
    assert And(A, B) != And(B, A)
    assert And(A, B) != Or(A, B)
    assert Var("a") != Const(True)
    assert Const(True) != Const(False)
    assert hash(And(A, B)) == hash(And(Var("a"), Var("b")))
    assert len({Var("a"), Var("a"), Var("b")}) == 2
    assert isinstance(And(A, B), Expr)


def test_simplify_rebuilds_from_children_and_keeps_original():
    original = And(Not(Not(A)), Or(B, Const(False)))
    simplified = original.simplify()
    assert simplified == And(A, B)
    assert original == And(Not(Not(A)), Or(B, Const(False)))
    assert original.to_string() == "(!!a & (b | false))"
    assert A.simplify() == A
    assert Const(True).simplify() == Const(True)
    assert Or(A, B).simplify() == Or(A, B)
```
