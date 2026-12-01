import pytest

from src.solution import And, Const, Expr, Not, Or, Var

A, B, C = Var("a"), Var("b"), Var("c")


def test_evaluate_nested_expression():
    expr = Or(And(A, Not(B)), C)
    assert expr.evaluate({"a": True, "b": False, "c": False}) is True
    assert expr.evaluate({"a": True, "b": True, "c": False}) is False
    assert expr.evaluate({"a": False, "b": True, "c": True}) is True
    assert Const(False).evaluate({}) is False
    assert Not(Const(False)).evaluate({}) is True


def test_missing_variable_raises_key_error():
    with pytest.raises(KeyError):
        And(A, B).evaluate({"a": True})
    with pytest.raises(KeyError):
        Var("x").evaluate({})


def test_non_bool_env_value_raises_type_error():
    with pytest.raises(TypeError):
        A.evaluate({"a": 1})
    with pytest.raises(TypeError):
        Or(A, B).evaluate({"a": False, "b": "yes"})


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


def test_simplify_not_rules():
    assert Not(Const(True)).simplify() == Const(False)
    assert Not(Const(False)).simplify() == Const(True)
    assert Not(Not(A)).simplify() == A
    assert Not(A).simplify() == Not(A)
    assert Not(Not(Not(A))).simplify() == Not(A)
    assert Not(And(A, Const(False))).simplify() == Const(True)


def test_simplify_rebuilds_from_children_and_keeps_original():
    original = And(Not(Not(A)), Or(B, Const(False)))
    simplified = original.simplify()
    assert simplified == And(A, B)
    assert original == And(Not(Not(A)), Or(B, Const(False)))
    assert original.to_string() == "(!!a & (b | false))"
    assert A.simplify() == A
    assert Const(True).simplify() == Const(True)
    assert Or(A, B).simplify() == Or(A, B)
