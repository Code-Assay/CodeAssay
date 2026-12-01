import pytest

from src.solution import RuleEngine


def build():
    engine = RuleEngine()
    engine.add_rule("vip", lambda f: f["tier"] == "gold", lambda f: "vip lane", priority=10)
    engine.add_rule("default", lambda f: True, lambda f: "normal lane", priority=0)
    return engine


def test_worked_example():
    engine = build()
    assert engine.run({"tier": "gold"}) == [("vip", "vip lane")]
    assert engine.run({"tier": "gold"}, mode="all") == [("vip", "vip lane"), ("default", "normal lane")]


def test_priority_order_regardless_of_insertion():
    engine = RuleEngine()
    engine.add_rule("low", lambda f: True, lambda f: 1, priority=-5)
    engine.add_rule("high", lambda f: True, lambda f: 3, priority=7)
    engine.add_rule("mid", lambda f: True, lambda f: 2, priority=0)
    assert engine.run({}, mode="all") == [("high", 3), ("mid", 2), ("low", 1)]
    assert engine.run({}) == [("high", 3)]


def test_equal_priority_uses_insertion_order():
    engine = RuleEngine()
    engine.add_rule("b", lambda f: True, lambda f: "b", priority=1)
    engine.add_rule("a", lambda f: True, lambda f: "a", priority=1)
    engine.add_rule("c", lambda f: True, lambda f: "c", priority=1)
    assert engine.run({}, mode="all") == [("b", "b"), ("a", "a"), ("c", "c")]
    assert engine.explain({}) == [("b", True), ("a", True), ("c", True)]


def test_unknown_mode_raises_value_error_before_running():
    engine = RuleEngine()
    calls = []
    engine.add_rule("r", lambda f: calls.append("c") or True, lambda f: calls.append("a"))
    with pytest.raises(ValueError):
        engine.run({}, mode="any")
    with pytest.raises(ValueError):
        engine.run({}, mode="FIRST")
    assert calls == []


def test_actions_modify_facts_and_later_rules_see_it():
    engine = RuleEngine()

    def promote(f):
        f["tier"] = "gold"
        return "promoted"

    engine.add_rule("promote", lambda f: f["spend"] > 100, promote, priority=5)
    engine.add_rule("vip", lambda f: f["tier"] == "gold", lambda f: "vip", priority=1)
    facts = {"spend": 150, "tier": "basic"}
    assert engine.run(facts, mode="all") == [("promote", "promoted"), ("vip", "vip")]
    assert facts["tier"] == "gold"
    assert engine.run({"spend": 50, "tier": "basic"}, mode="all") == []


def test_duplicate_name_raises_value_error():
    engine = build()
    with pytest.raises(ValueError):
        engine.add_rule("vip", lambda f: True, lambda f: None)
    assert engine.run({"tier": "gold"}) == [("vip", "vip lane")]


def test_explain_reports_matches_without_running_actions():
    engine = build()
    ran = []
    engine.add_rule("side", lambda f: True, lambda f: ran.append(1), priority=3)
    assert engine.explain({"tier": "silver"}) == [("vip", False), ("side", True), ("default", True)]
    assert ran == []


def test_non_callable_condition_or_action_raises_type_error():
    engine = RuleEngine()
    with pytest.raises(TypeError):
        engine.add_rule("a", True, lambda f: None)
    with pytest.raises(TypeError):
        engine.add_rule("b", lambda f: True, "result")
    assert engine.explain({}) == []


def test_no_match_and_empty_engine_return_empty_list():
    engine = RuleEngine()
    assert engine.run({}) == []
    assert engine.run({}, mode="all") == []
    assert engine.explain({}) == []
    engine.add_rule("never", lambda f: False, lambda f: 1)
    assert engine.run({}) == []
    assert engine.run({}, mode="all") == []
    assert engine.explain({}) == [("never", False)]


def test_remove_rule_returns_bool_and_takes_effect():
    engine = build()
    assert engine.remove_rule("vip") is True
    assert engine.remove_rule("vip") is False
    assert engine.run({"tier": "gold"}) == [("default", "normal lane")]
    engine.add_rule("vip", lambda f: True, lambda f: "back", priority=10)
    assert engine.run({"tier": "gold"}) == [("vip", "back")]


def test_default_mode_is_first_and_default_priority_is_zero():
    engine = RuleEngine()
    engine.add_rule("plain", lambda f: True, lambda f: "plain")
    engine.add_rule("neg", lambda f: True, lambda f: "neg", priority=-1)
    engine.add_rule("pos", lambda f: True, lambda f: "pos", priority=1)
    assert engine.run({}) == [("pos", "pos")]
    assert engine.run({}, mode="all") == [("pos", "pos"), ("plain", "plain"), ("neg", "neg")]


def test_bool_priority_and_non_str_name_raise_type_error():
    engine = RuleEngine()
    with pytest.raises(TypeError):
        engine.add_rule("a", lambda f: True, lambda f: None, priority=True)
    with pytest.raises(TypeError):
        engine.add_rule("b", lambda f: True, lambda f: None, priority=1.5)
    with pytest.raises(TypeError):
        engine.add_rule(3, lambda f: True, lambda f: None)
    assert engine.explain({}) == []


def test_non_dict_facts_raises_type_error():
    engine = build()
    with pytest.raises(TypeError):
        engine.run(["tier"])
    with pytest.raises(TypeError):
        engine.explain(None)


def test_first_mode_stops_evaluating_after_match():
    engine = RuleEngine()
    seen = []
    engine.add_rule("a", lambda f: seen.append("a") or False, lambda f: "a", priority=2)
    engine.add_rule("b", lambda f: seen.append("b") or True, lambda f: "b", priority=1)
    engine.add_rule("c", lambda f: seen.append("c") or True, lambda f: "c", priority=0)
    assert engine.run({}) == [("b", "b")]
    assert seen == ["a", "b"]
