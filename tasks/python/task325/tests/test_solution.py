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
