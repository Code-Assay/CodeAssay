import pytest

from src.solution import evaluate, explain, matches_pattern

RULES = [
    {"effect": "allow", "actions": ["read"], "resources": ["docs/*"]},
    {"effect": "deny", "actions": ["read"], "resources": ["docs/secret"]},
    {"effect": "allow", "actions": ["read"], "resources": ["docs/**"], "conditions": {"role": "admin"}},
]


def test_no_matching_rule_is_false():
    assert evaluate(RULES, "write", "docs/a", {}) is False
    assert evaluate([], "read", "docs/a", {}) is False


def test_explain_lists_matching_rules_in_order():
    assert explain(RULES, "read", "docs/secret", {"role": "admin"}) == [(0, "allow"), (1, "deny"), (2, "allow")]
    assert explain(RULES, "read", "other", {}) == []


def test_type_errors():
    with pytest.raises(TypeError):
        evaluate(RULES, 1, "docs/a", {})
    with pytest.raises(TypeError):
        evaluate(RULES, "read", "docs/a", [])
    with pytest.raises(TypeError):
        matches_pattern("a", None)


def test_partial_wildcards_raise_value_error():
    with pytest.raises(ValueError):
        matches_pattern("docs/a*", "docs/ab")
    with pytest.raises(ValueError):
        evaluate([{"effect": "allow", "actions": ["re*"], "resources": ["r"]}], "read", "r", {})


def test_conditions_require_presence_and_equality():
    rule = {"effect": "allow", "actions": ["read"], "resources": ["r"], "conditions": {"org": "x", "tier": 2}}
    assert evaluate([rule], "read", "r", {"org": "x", "tier": 2, "extra": 1}) is True
    assert evaluate([rule], "read", "r", {"org": "x"}) is False
    assert evaluate([rule], "read", "r", {"org": "x", "tier": "2"}) is False


def test_validation_happens_before_evaluation():
    rules = [{"effect": "allow", "actions": ["read"], "resources": ["r"]}, {"effect": "bad"}]
    with pytest.raises(ValueError):
        explain(rules, "read", "r", {})


def test_malformed_patterns_in_unreached_rules_still_raise():
    rules = [
        {"effect": "allow", "actions": ["read", "re*"], "resources": ["*"]},
        {"effect": "allow", "actions": ["write"], "resources": ["docs/sec*"]},
    ]
    with pytest.raises(ValueError):
        explain(rules, "read", "x", {})
    with pytest.raises(ValueError):
        evaluate(rules[1:], "read", "x", {})
