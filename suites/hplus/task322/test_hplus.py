import pytest

from src.solution import RuleEngine


def test_rule01_add_rule_returns_none():
    """Rule 1: add_rule(self, name: str, condition: Callable[[dict], bool], action: Callable[[dict], Any], priority: int = 0) -> None"""
    engine = RuleEngine()
    assert engine.add_rule("open", lambda f: True, lambda f: "ok") is None
    assert engine.add_rule("urgent", lambda f: False, lambda f: "no", priority=6) is None


def test_rule03_name_that_is_not_a_str_raises_type_error():
    """Rule 3: name must be str (TypeError)"""
    engine = RuleEngine()
    for name in (None, 7.5, b"vip", ("a", "b")):
        with pytest.raises(TypeError):
            engine.add_rule(name, lambda f: True, lambda f: "x")


def test_rule04_priority_that_is_not_an_int_raises_type_error():
    """Rule 4: priority must be int [...] (TypeError)"""
    engine = RuleEngine()
    for number, priority in enumerate((0.5, "5", None)):
        with pytest.raises(TypeError):
            engine.add_rule(f"rule{number}", lambda f: True, lambda f: "x", priority=priority)


def test_rule05_bool_priority_raises_type_error():
    """Rule 5: and not bool (TypeError)"""
    engine = RuleEngine()
    with pytest.raises(TypeError):
        engine.add_rule("off", lambda f: True, lambda f: "x", priority=False)
    with pytest.raises(TypeError):
        engine.add_rule("on", lambda f: True, lambda f: "x", priority=True)


def test_rule06_condition_or_action_that_is_not_callable_raises_type_error():
    """Rule 6: condition and action must be callable (TypeError)"""
    engine = RuleEngine()
    with pytest.raises(TypeError):
        engine.add_rule("c1", 1, lambda f: "x")
    with pytest.raises(TypeError):
        engine.add_rule("c2", "gold", lambda f: "x", priority=2)
    with pytest.raises(TypeError):
        engine.add_rule("a1", lambda f: True, 42)
    with pytest.raises(TypeError):
        engine.add_rule("a2", lambda f: True, {"lane": "vip"}, priority=2)


def test_rule07_registered_name_raises_value_error():
    """Rule 7: a name already registered raises ValueError"""
    engine = RuleEngine()
    engine.add_rule("audit", lambda f: False, lambda f: "first")
    engine.add_rule("notify", lambda f: True, lambda f: "second", priority=3)
    with pytest.raises(ValueError):
        engine.add_rule("audit", lambda f: True, lambda f: "again", priority=9)
    with pytest.raises(ValueError):
        engine.add_rule("notify", lambda f: True, lambda f: "second", priority=3)


def test_rule12_run_with_facts_that_are_not_a_dict_raises_type_error():
    """Rule 12: a non-dict facts raises TypeError"""
    engine = RuleEngine()
    engine.add_rule("always", lambda f: True, lambda f: "done")
    for facts in ([("tier", "gold")], "tier", None, 3):
        with pytest.raises(TypeError):
            engine.run(facts)
    with pytest.raises(TypeError):
        engine.run(("tier", "gold"), mode="all")


def test_rule13_unknown_mode_raises_value_error():
    """Rule 13: a mode other than 'first' or 'all' raises ValueError"""
    engine = RuleEngine()
    with pytest.raises(ValueError):
        engine.run({}, mode="every")
    engine.add_rule("always", lambda f: True, lambda f: "done")
    for mode in ("last", "ALL", ""):
        with pytest.raises(ValueError):
            engine.run({"k": 1}, mode=mode)


def test_rule14_bad_mode_and_bad_facts_are_rejected_before_any_rule_runs():
    """Rule 14: both before any rule runs"""
    engine = RuleEngine()
    log = []

    def condition(facts):
        log.append("condition")
        return True

    def action(facts):
        log.append("action")
        return "done"

    engine.add_rule("only", condition, action, priority=4)
    with pytest.raises(ValueError):
        engine.run({"k": 1}, mode="last")
    assert log == []
    with pytest.raises(TypeError):
        engine.run(("k", 1))
    assert log == []


def test_rule16_condition_result_is_taken_as_a_truth_value():
    """Rule 16: whose condition returns a true value"""
    engine = RuleEngine()
    engine.add_rule("note", lambda f: f.get("note"), lambda f: "note", priority=3)
    engine.add_rule("count", lambda f: len(f["items"]), lambda f: "count", priority=2)
    engine.add_rule("label", lambda f: f["label"], lambda f: "label", priority=1)
    assert engine.run({"items": ["a", "b"], "label": "new"}) == [("count", "count")]
    assert engine.run({"items": [], "label": "new"}) == [("label", "label")]
    assert engine.run({"items": [], "label": ""}) == []


def test_rule17_first_mode_calls_the_action_with_facts():
    """Rule 17: called with facts"""
    engine = RuleEngine()
    engine.add_rule("bulk", lambda f: f["qty"] >= 10, lambda f: f["qty"] * 2, priority=5)
    engine.add_rule("single", lambda f: True, lambda f: f["sku"])
    assert engine.run({"qty": 12, "sku": "A-1"}) == [("bulk", 24)]
    assert engine.run({"qty": 1, "sku": "B-7"}, mode="first") == [("single", "B-7")]


def test_rule18_first_mode_does_not_evaluate_conditions_after_the_match():
    """Rule 18: later conditions are not evaluated"""
    engine = RuleEngine()
    evaluated = []

    def watch(name, outcome):
        def condition(facts):
            evaluated.append(name)
            return outcome

        return condition

    engine.add_rule("late", watch("late", True), lambda f: "late", priority=-3)
    engine.add_rule("early", watch("early", True), lambda f: "early", priority=8)
    engine.add_rule("middle", watch("middle", False), lambda f: "middle", priority=1)
    assert engine.run({}, mode="first") == [("early", "early")]
    assert "middle" not in evaluated
    assert "late" not in evaluated


def test_rule23_removed_rule_is_no_longer_evaluated():
    """Rule 23: remove_rule(self, name: str) -> bool removes the rule"""
    engine = RuleEngine()
    engine.add_rule("block", lambda f: True, lambda f: "blocked", priority=4)
    engine.add_rule("allow", lambda f: True, lambda f: "allowed", priority=1)
    engine.add_rule("log", lambda f: True, lambda f: "logged", priority=-2)
    engine.remove_rule("allow")
    assert engine.run({}, mode="all") == [("block", "blocked"), ("log", "logged")]
    assert engine.explain({}) == [("block", True), ("log", True)]
    engine.remove_rule("block")
    assert engine.run({}) == [("log", "logged")]


def test_rule24_remove_rule_returns_true_for_a_registered_name():
    """Rule 24: and returns True"""
    engine = RuleEngine()
    engine.add_rule("block", lambda f: False, lambda f: "blocked", priority=4)
    engine.add_rule("log", lambda f: True, lambda f: "logged")
    assert engine.remove_rule("log") is True
    assert engine.remove_rule("block") is True


def test_rule25_remove_rule_returns_false_for_an_absent_name():
    """Rule 25: or False when absent"""
    engine = RuleEngine()
    assert engine.remove_rule("ghost") is False
    engine.add_rule("log", lambda f: True, lambda f: "logged")
    assert engine.remove_rule("logs") is False
    assert engine.remove_rule("ghost") is False
