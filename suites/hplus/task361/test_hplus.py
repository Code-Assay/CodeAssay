import pytest

from src.solution import evaluate, explain, matches_pattern


def test_rule07_rule_that_does_not_match_is_still_validated():
    """Rule 7: the rules [...] are validated before evaluation"""
    good = {"effect": "allow", "actions": ["list"], "resources": ["files/*"]}
    other_action = {"effect": "permit", "actions": ["delete"], "resources": ["files/*"]}
    other_resource = {"effect": "permit", "actions": ["list"], "resources": ["archive"]}
    for policies in ([good, other_action], [other_action, good], [good, other_resource]):
        with pytest.raises(ValueError):
            evaluate(policies, "list", "files/a", {})
        with pytest.raises(ValueError):
            explain(policies, "list", "files/a", {})


def test_rule08_malformed_pattern_that_is_not_reached_raises_value_error():
    """Rule 8: including the wildcard syntax of every action and resource pattern [...] so a malformed pattern raises ValueError even in a rule that would not have been reached"""
    policies = [
        {"effect": "allow", "actions": ["get"], "resources": ["img/*"]},
        {"effect": "deny", "actions": ["put"], "resources": ["img/th*mb"]},
    ]
    with pytest.raises(ValueError):
        evaluate(policies, "get", "img/a", {})
    policies = [{"effect": "allow", "actions": ["get", "g*t"], "resources": ["img/*"]}]
    with pytest.raises(ValueError):
        explain(policies, "get", "img/a", {})


def test_rule13_partial_wildcard_segment_raises_value_error():
    """Rule 13: partial wildcards inside a segment are not supported (a segment containing '*' that is not exactly '*' or '**' raises ValueError)"""
    for pattern, value in (("img/*.png", "img/a.png"), ("lo*", "log"), ("a/b*/c", "a/bb/c"), ("x/***", "x/y")):
        with pytest.raises(ValueError):
            matches_pattern(pattern, value)


def test_rule14_rule_does_not_match_a_request_with_another_action():
    """Rule 14: A rule matches when [...] its action patterns matches action"""
    policies = [{"effect": "allow", "actions": ["download"], "resources": ["files/*"]}]
    assert evaluate(policies, "download", "files/a", {}) is True
    assert evaluate(policies, "upload", "files/a", {}) is False
    assert list(explain(policies, "upload", "files/a", {})) == []


def test_rule15_one_matching_action_pattern_is_enough():
    """Rule 15: at least one of its action patterns"""
    policies = [{"effect": "allow", "actions": ["create", "update", "remove"], "resources": ["items/*"]}]
    assert evaluate(policies, "update", "items/7", {}) is True
    assert evaluate(policies, "remove", "items/7", {}) is True
    assert evaluate(policies, "create", "items/7", {}) is True


def test_rule17_one_matching_resource_pattern_is_enough():
    """Rule 17: at least one of its resource patterns"""
    policies = [{"effect": "allow", "actions": ["view"], "resources": ["img/*", "video/**", "index"]}]
    assert evaluate(policies, "view", "video/2024/clip", {}) is True
    assert evaluate(policies, "view", "index", {}) is True
    assert evaluate(policies, "view", "img/a", {}) is True


def test_rule18_condition_key_missing_from_context_prevents_the_match():
    """Rule 18: every conditions key is present in context"""
    one = [{"effect": "allow", "actions": ["open"], "resources": ["door"], "conditions": {"badge": "staff"}}]
    assert evaluate(one, "open", "door", {}) is False
    assert evaluate(one, "open", "door", {"shift": "night"}) is False
    two = [{"effect": "allow", "actions": ["open"], "resources": ["door"],
            "conditions": {"badge": "staff", "floor": 3}}]
    assert evaluate(two, "open", "door", {"floor": 3}) is False
    assert evaluate(two, "open", "door", {"badge": "staff", "floor": 3}) is True


def test_rule20_explain_lists_every_matching_rule():
    """Rule 20: explain returns (rule index, effect) for every matching rule"""
    policies = [
        {"effect": "deny", "actions": ["push"], "resources": ["repo/main"]},
        {"effect": "allow", "actions": ["pull"], "resources": ["repo/*"]},
        {"effect": "allow", "actions": ["*"], "resources": ["repo/*"]},
        {"effect": "allow", "actions": ["push"], "resources": ["repo/**"]},
    ]
    result = explain(policies, "push", "repo/main", {})
    assert sorted(tuple(item) for item in result) == [(0, "deny"), (2, "allow"), (3, "allow")]


def test_rule21_explain_keeps_the_order_of_the_rules():
    """Rule 21: in order"""
    policies = [
        {"effect": "allow", "actions": ["send"], "resources": ["mail/**"]},
        {"effect": "allow", "actions": ["recv"], "resources": ["mail/**"]},
        {"effect": "deny", "actions": ["send"], "resources": ["mail/out/*"]},
        {"effect": "allow", "actions": ["*"], "resources": ["mail/out/x"]},
    ]
    result = explain(policies, "send", "mail/out/x", {})
    assert [tuple(item) for item in result] == [(0, "allow"), (2, "deny"), (3, "allow")]


def test_rule25_non_str_action_or_resource_raises_type_error_when_no_pattern_is_compared():
    """Rule 25: Non-str action or resource [...] raises TypeError"""
    with pytest.raises(TypeError):
        evaluate([], 7, "docs/a", {})
    with pytest.raises(TypeError):
        explain([], "read", ["docs", "a"], {})
    policies = [{"effect": "allow", "actions": ["read"], "resources": ["docs/*"]}]
    with pytest.raises(TypeError):
        evaluate(policies, "write", None, {})


def test_rule26_non_dict_context_raises_type_error():
    """Rule 26: or a non-dict context, raises TypeError"""
    policies = [{"effect": "allow", "actions": ["read"], "resources": ["docs/*"]}]
    for context in (None, [("role", "admin")], "role=admin", 0):
        with pytest.raises(TypeError):
            evaluate(policies, "read", "docs/a", context)
        with pytest.raises(TypeError):
            explain(policies, "read", "docs/a", context)
