import pytest

from src.solution import And, Const, Not, Or, Var


def test_rule02_var_name_must_be_a_str():
    """Rule 02: a non-str name raises TypeError"""
    for name in (3.5, b"p", ["p"], True):
        with pytest.raises(TypeError):
            Var(name)


def test_rule03_const_value_must_be_a_bool():
    """Rule 03: a non-bool value [...] raises TypeError"""
    for value in ("false", None, 2.5, [True]):
        with pytest.raises(TypeError):
            Const(value)


def test_rule04_const_rejects_zero_and_one():
    """Rule 04: including 0 and 1"""
    with pytest.raises(TypeError):
        Const(0)
    with pytest.raises(TypeError):
        Const(1)


def test_rule06_evaluate_returns_the_value_of_the_expression():
    """Rule 06: Implement an interpreter for boolean expressions [...] Every node has evaluate(self, env: dict[str, bool])"""
    p, q = Var("p"), Var("q")
    for vp in (True, False):
        assert Const(vp).evaluate({}) == vp
        assert p.evaluate({"p": vp}) == vp
        assert Not(p).evaluate({"p": vp}) == (not vp)
        for vq in (True, False):
            env = {"p": vp, "q": vq}
            assert And(p, q).evaluate(env) == (vp and vq)
            assert Or(p, q).evaluate(env) == (vp or vq)
            assert Not(Or(p, And(q, Const(True)))).evaluate(env) == (not (vp or vq))


def test_rule07_evaluate_returns_a_bool():
    """Rule 07: evaluate(self, env: dict[str, bool]) -> bool"""
    p, q = Var("p"), Var("q")
    env = {"p": True, "q": False}
    for expr in (p, Const(False), Not(q), And(p, q), Or(p, q), And(p, Not(q))):
        assert isinstance(expr.evaluate(env), bool)


def test_rule08_missing_variable_raises_key_error():
    """Rule 08: a variable missing from env raises KeyError"""
    with pytest.raises(KeyError):
        Var("p").evaluate({"q": True})
    with pytest.raises(KeyError):
        Not(Var("p")).evaluate({})
    with pytest.raises(KeyError):
        Or(Var("p"), Var("q")).evaluate({"p": False})


def test_rule09_env_value_that_is_not_a_bool_raises_type_error():
    """Rule 09: an env value that is not a bool raises TypeError"""
    for value in (0, None, "False", 1.0):
        with pytest.raises(TypeError):
            Var("p").evaluate({"p": value})
    with pytest.raises(TypeError):
        Not(Var("p")).evaluate({"p": 0})
    with pytest.raises(TypeError):
        And(Var("p"), Var("q")).evaluate({"p": True, "q": "no"})


def test_rule20_simplify_does_not_change_the_original():
    """Rule 20: returns a new expression without changing the original"""
    inner = And(Not(Not(Var("p"))), Const(True))
    original = Or(inner, Not(Not(Var("q"))))
    negation = Not(Or(Const(False), Not(Not(Var("p")))))
    original.simplify()
    negation.simplify()
    assert inner == And(Not(Not(Var("p"))), Const(True))
    assert original == Or(And(Not(Not(Var("p"))), Const(True)), Not(Not(Var("q"))))
    assert negation == Not(Or(Const(False), Not(Not(Var("p")))))


def test_rule21_rules_apply_to_the_simplified_children():
    """Rule 21: the children are simplified first"""
    p, q = Var("p"), Var("q")
    assert And(Or(p, Const(True)), q).simplify() == q
    assert Or(q, Not(Const(True))).simplify() == q
    assert Not(Or(p, Const(True))).simplify() == Const(False)
    assert Or(And(p, Const(False)), And(Const(True), q)).simplify() == q


def test_rule26_not_of_a_constant_becomes_the_opposite_constant():
    """Rule 26: Not(Const(x)) becomes Const(not x)"""
    assert Not(Const(True)).simplify() == Const(False)
    assert Not(Const(False)).simplify() == Const(True)


def test_rule27_double_negation_is_removed():
    """Rule 27: Not(Not(e)) becomes e"""
    p, q = Var("p"), Var("q")
    assert Not(Not(p)).simplify() == p
    assert Not(Not(And(p, q))).simplify() == And(p, q)
    assert Not(Not(Or(q, Not(p)))).simplify() == Or(q, Not(p))


def test_rule28_node_is_rebuilt_from_simplified_children():
    """Rule 28: otherwise the node is rebuilt from the simplified children"""
    p, q = Var("p"), Var("q")
    assert Or(Not(Not(p)), And(q, Const(True))).simplify() == Or(p, q)
    assert And(Or(p, Const(False)), Not(q)).simplify() == And(p, Not(q))
    assert Not(And(Not(Not(p)), q)).simplify() == Not(And(p, q))
