import pytest

from src.solution import evaluate, explain, matches_pattern

RULES = [
    {"effect": "allow", "actions": ["read"], "resources": ["docs/*"]},
    {"effect": "deny", "actions": ["read"], "resources": ["docs/secret"]},
    {"effect": "allow", "actions": ["read"], "resources": ["docs/**"], "conditions": {"role": "admin"}},
]


def test_worked_examples():
    assert evaluate(RULES[:2], "read", "docs/a", {}) is True
    assert evaluate(RULES[:2], "read", "docs/secret", {}) is False
    assert evaluate(RULES[:2], "read", "docs/x/y", {}) is False
    assert evaluate(RULES, "read", "docs/x/y", {"role": "admin"}) is True
    assert evaluate(RULES, "read", "docs/x/y", {"role": "user"}) is False


def test_no_matching_rule_is_false():
    assert evaluate(RULES, "write", "docs/a", {}) is False
    assert evaluate([], "read", "docs/a", {}) is False


def test_invalid_rules_raise_value_error():
    for bad in ({"effect": "maybe", "actions": ["a"], "resources": ["r"]},
                {"effect": "allow", "resources": ["r"]},
                {"effect": "allow", "actions": "a", "resources": ["r"]},
                {"effect": "allow", "actions": [1], "resources": ["r"]},
                {"effect": "allow", "actions": ["a"], "resources": ["r"], "conditions": []}):
        with pytest.raises(ValueError):
            evaluate([bad], "a", "r", {})


def test_explain_lists_matching_rules_in_order():
    assert explain(RULES, "read", "docs/secret", {"role": "admin"}) == [(0, "allow"), (1, "deny"), (2, "allow")]
    assert explain(RULES, "read", "other", {}) == []


def test_single_star_matches_exactly_one_segment():
    assert matches_pattern("docs/*", "docs/a") is True
    assert matches_pattern("docs/*", "docs") is False
    assert matches_pattern("docs/*", "docs/a/b") is False
    assert matches_pattern("*/*", "a/b") is True


def test_type_errors():
    with pytest.raises(TypeError):
        evaluate(RULES, 1, "docs/a", {})
    with pytest.raises(TypeError):
        evaluate(RULES, "read", "docs/a", [])
    with pytest.raises(TypeError):
        matches_pattern("a", None)


def test_double_star_matches_one_or_more_segments():
    assert matches_pattern("docs/**", "docs/a") is True
    assert matches_pattern("docs/**", "docs/a/b/c") is True
    assert matches_pattern("docs/**", "docs") is False
    assert matches_pattern("**/end", "a/b/end") is True
    assert matches_pattern("**/end", "end") is False


def test_partial_wildcards_raise_value_error():
    with pytest.raises(ValueError):
        matches_pattern("docs/a*", "docs/ab")
    with pytest.raises(ValueError):
        evaluate([{"effect": "allow", "actions": ["re*"], "resources": ["r"]}], "read", "r", {})


def test_deny_wins_over_allow_regardless_of_order():
    rules = [{"effect": "deny", "actions": ["*"], "resources": ["**"]},
             {"effect": "allow", "actions": ["read"], "resources": ["docs/a"]}]
    assert evaluate(rules, "read", "docs/a", {}) is False


def test_conditions_require_presence_and_equality():
    rule = {"effect": "allow", "actions": ["read"], "resources": ["r"], "conditions": {"org": "x", "tier": 2}}
    assert evaluate([rule], "read", "r", {"org": "x", "tier": 2, "extra": 1}) is True
    assert evaluate([rule], "read", "r", {"org": "x"}) is False
    assert evaluate([rule], "read", "r", {"org": "x", "tier": "2"}) is False


def test_exact_segments_are_case_sensitive():
    assert matches_pattern("Docs/a", "docs/a") is False
    assert matches_pattern("docs/a", "docs/a") is True
    assert matches_pattern("", "") is True


def test_validation_happens_before_evaluation():
    rules = [{"effect": "allow", "actions": ["read"], "resources": ["r"]}, {"effect": "bad"}]
    with pytest.raises(ValueError):
        explain(rules, "read", "r", {})


def test_explain_type_checks_each_argument_and_keeps_scanning_after_a_miss():
    with pytest.raises(TypeError):
        explain(RULES, 3, "docs/a", {})
    with pytest.raises(TypeError):
        explain(RULES, "read", None, {})
    rules = [
        {"effect": "deny", "actions": ["write"], "resources": ["*"]},
        {"effect": "allow", "actions": ["read"], "resources": ["docs/*"]},
    ]
    assert explain(rules, "read", "docs/a", {}) == [(1, "allow")]


def test_malformed_patterns_in_unreached_rules_still_raise():
    rules = [
        {"effect": "allow", "actions": ["read", "re*"], "resources": ["*"]},
        {"effect": "allow", "actions": ["write"], "resources": ["docs/sec*"]},
    ]
    with pytest.raises(ValueError):
        explain(rules, "read", "x", {})
    with pytest.raises(ValueError):
        evaluate(rules[1:], "read", "x", {})
