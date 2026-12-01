# task322: Priority Rule Engine

## Description

Implement class RuleEngine, a rule engine that orders rules by priority. add_rule(self, name: str, condition: Callable[[dict], bool], action: Callable[[dict], Any], priority: int = 0) -> None registers a rule; name must be str (TypeError), priority must be int and not bool (TypeError), condition and action must be callable (TypeError), and a name already registered raises ValueError. Evaluation order is descending priority, and for equal priority the order in which the rules were added. run(self, facts: dict, mode: str = 'first') -> list[tuple[str, Any]] evaluates conditions in that order with facts as the only argument; a non-dict facts raises TypeError and a mode other than 'first' or 'all' raises ValueError, both before any rule runs. In mode 'first' the first rule whose condition returns a true value has its action called with facts, and run returns [(name, result)]; later conditions are not evaluated; when no rule matches run returns []. In mode 'all' every rule is evaluated in order and each matching rule's action runs right after its condition, so a rule may change facts and later conditions see the change; run returns the (name, result) pairs in order. remove_rule(self, name: str) -> bool removes the rule and returns True, or False when absent. explain(self, facts: dict) -> list[tuple[str, bool]] returns (name, matched) for every rule in evaluation order by calling only the conditions, never the actions. Example: engine with rule 'vip' (priority 10, condition lambda f: f['tier'] == 'gold', action lambda f: 'vip lane') and rule 'default' (priority 0, condition lambda f: True, action lambda f: 'normal lane'); engine.run({'tier': 'gold'}) == [('vip', 'vip lane')] and engine.run({'tier': 'gold'}, mode='all') == [('vip', 'vip lane'), ('default', 'normal lane')].

## Reference solution (src/solution.py)

```python
from typing import Any, Callable


class RuleEngine:
    def __init__(self) -> None:
        self._rules: dict[str, tuple[int, int, Callable[[dict], bool], Callable[[dict], Any]]] = {}
        self._order = 0

    def add_rule(
        self,
        name: str,
        condition: Callable[[dict], bool],
        action: Callable[[dict], Any],
        priority: int = 0,
    ) -> None:
        if not isinstance(name, str):
            raise TypeError("name must be str")
        if isinstance(priority, bool) or not isinstance(priority, int):
            raise TypeError("priority must be int")
        if not callable(condition) or not callable(action):
            raise TypeError("condition and action must be callable")
        if name in self._rules:
            raise ValueError(f"duplicate rule: {name}")
        self._rules[name] = (priority, self._order, condition, action)
        self._order += 1

    def remove_rule(self, name: str) -> bool:
        return self._rules.pop(name, None) is not None

    def _ordered(self) -> list[tuple[str, Callable[[dict], bool], Callable[[dict], Any]]]:
        items = sorted(self._rules.items(), key=lambda item: (-item[1][0], item[1][1]))
        return [(name, rule[2], rule[3]) for name, rule in items]

    def run(self, facts: dict, mode: str = "first") -> list[tuple[str, Any]]:
        if not isinstance(facts, dict):
            raise TypeError("facts must be a dict")
        if mode not in ("first", "all"):
            raise ValueError(f"unknown mode: {mode!r}")
        results: list[tuple[str, Any]] = []
        for name, condition, action in self._ordered():
            if condition(facts):
                results.append((name, action(facts)))
                if mode == "first":
                    break
        return results

    def explain(self, facts: dict) -> list[tuple[str, bool]]:
        if not isinstance(facts, dict):
            raise TypeError("facts must be a dict")
        return [(name, bool(condition(facts))) for name, condition, _ in self._ordered()]
```

## Full test suite (tests/test_solution.py)

```python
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
```
