# task361: Authorization Policy Evaluator

## Description

Implement evaluate(policies: list[dict], action: str, resource: str, context: dict) -> bool, explain(policies: list[dict], action: str, resource: str, context: dict) -> list[tuple[int, str]], and matches_pattern(pattern: str, value: str) -> bool. A policy rule is a dict with keys effect ('allow' or 'deny'), actions (a list of str patterns), resources (a list of str patterns), and an optional conditions dict; any other effect, a missing actions or resources key, or actions or resources that are not lists of str raise ValueError, and the rules, including the wildcard syntax of every action and resource pattern, are validated before evaluation, so a malformed pattern raises ValueError even in a rule that would not have been reached. Patterns and values are split into segments on '/'. In a pattern segment, '*' matches any single whole segment and '**' as a whole segment matches one or more segments; a segment without a wildcard must equal the value segment exactly; partial wildcards inside a segment are not supported (a segment containing '*' that is not exactly '*' or '**' raises ValueError). A rule matches when at least one of its action patterns matches action, at least one of its resource patterns matches resource, and every conditions key is present in context with an equal value. explain returns (rule index, effect) for every matching rule in order. evaluate returns False when any matching rule denies, True when no rule denies and at least one allows, and False otherwise. Non-str action or resource, or a non-dict context, raises TypeError. Example: rules [allow read on docs/*, deny read on docs/secret]: read docs/a is True, read docs/secret is False, read docs/x/y is False, and with a third rule allow read on docs/** with conditions {'role': 'admin'}, read docs/x/y is True only when context is {'role': 'admin'}.

## Reference solution (src/solution.py)

```python
def _segments(text: str) -> list:
    return text.split("/")


def matches_pattern(pattern: str, value: str) -> bool:
    if not isinstance(pattern, str) or not isinstance(value, str):
        raise TypeError("pattern and value must be str")
    pats = _segments(pattern)
    for seg in pats:
        if "*" in seg and seg not in ("*", "**"):
            raise ValueError(f"unsupported wildcard segment: {seg!r}")
    vals = _segments(value)

    def match(pi: int, vi: int) -> bool:
        if pi == len(pats):
            return vi == len(vals)
        seg = pats[pi]
        if seg == "**":
            return any(match(pi + 1, k) for k in range(vi + 1, len(vals) + 1))
        if vi == len(vals):
            return False
        if seg == "*" or seg == vals[vi]:
            return match(pi + 1, vi + 1)
        return False

    return match(0, 0)


def _check_pattern(pattern: str) -> None:
    for seg in _segments(pattern):
        if "*" in seg and seg not in ("*", "**"):
            raise ValueError(f"unsupported wildcard segment: {seg!r}")


def _validate(policies: list) -> None:
    for rule in policies:
        if not isinstance(rule, dict) or rule.get("effect") not in ("allow", "deny"):
            raise ValueError("rule must have effect allow or deny")
        for key in ("actions", "resources"):
            value = rule.get(key)
            if not isinstance(value, list) or not all(isinstance(p, str) for p in value):
                raise ValueError(f"{key} must be a list of str")
            for pattern in value:
                _check_pattern(pattern)
        if "conditions" in rule and not isinstance(rule["conditions"], dict):
            raise ValueError("conditions must be a dict")


def explain(policies: list, action: str, resource: str, context: dict) -> list:
    if not isinstance(action, str) or not isinstance(resource, str):
        raise TypeError("action and resource must be str")
    if not isinstance(context, dict):
        raise TypeError("context must be a dict")
    _validate(policies)
    matched = []
    for index, rule in enumerate(policies):
        if not any(matches_pattern(p, action) for p in rule["actions"]):
            continue
        if not any(matches_pattern(p, resource) for p in rule["resources"]):
            continue
        conditions = rule.get("conditions", {})
        if all(key in context and context[key] == expected for key, expected in conditions.items()):
            matched.append((index, rule["effect"]))
    return matched


def evaluate(policies: list, action: str, resource: str, context: dict) -> bool:
    effects = [effect for _, effect in explain(policies, action, resource, context)]
    if "deny" in effects:
        return False
    return "allow" in effects
```

## Full test suite (tests/test_solution.py)

```python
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
```
