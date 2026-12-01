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


def test_invalid_rules_raise_value_error():
    for bad in ({"effect": "maybe", "actions": ["a"], "resources": ["r"]},
                {"effect": "allow", "resources": ["r"]},
                {"effect": "allow", "actions": "a", "resources": ["r"]},
                {"effect": "allow", "actions": [1], "resources": ["r"]},
                {"effect": "allow", "actions": ["a"], "resources": ["r"], "conditions": []}):
        with pytest.raises(ValueError):
            evaluate([bad], "a", "r", {})


def test_single_star_matches_exactly_one_segment():
    assert matches_pattern("docs/*", "docs/a") is True
    assert matches_pattern("docs/*", "docs") is False
    assert matches_pattern("docs/*", "docs/a/b") is False
    assert matches_pattern("*/*", "a/b") is True


def test_double_star_matches_one_or_more_segments():
    assert matches_pattern("docs/**", "docs/a") is True
    assert matches_pattern("docs/**", "docs/a/b/c") is True
    assert matches_pattern("docs/**", "docs") is False
    assert matches_pattern("**/end", "a/b/end") is True
    assert matches_pattern("**/end", "end") is False


def test_deny_wins_over_allow_regardless_of_order():
    rules = [{"effect": "deny", "actions": ["*"], "resources": ["**"]},
             {"effect": "allow", "actions": ["read"], "resources": ["docs/a"]}]
    assert evaluate(rules, "read", "docs/a", {}) is False


def test_exact_segments_are_case_sensitive():
    assert matches_pattern("Docs/a", "docs/a") is False
    assert matches_pattern("docs/a", "docs/a") is True
    assert matches_pattern("", "") is True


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
