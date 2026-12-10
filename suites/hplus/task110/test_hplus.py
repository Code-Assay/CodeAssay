from src.solution import deep_merge


def test_rule02_override_value_wins_for_plain_values():
    """Rule 2: override values take precedence"""
    assert deep_merge({"host": "local", "port": 80}, {"port": 8080}) == {"host": "local", "port": 8080}
    assert deep_merge({"cfg": {"debug": False}}, {"cfg": {"debug": True}}) == {"cfg": {"debug": True}}


def test_rule04_dict_against_other_value_is_replaced_outright():
    """Rule 4: When a key exists in both and either side is not a dict [...], the override value replaces the base value outright"""
    assert deep_merge({"opts": {"depth": 3}}, {"opts": 7}) == {"opts": 7}
    assert deep_merge({"opts": 7}, {"opts": {"depth": 3}}) == {"opts": {"depth": 3}}


def test_rule06_result_is_a_new_top_level_dict():
    """Rule 6: Returns a new top-level dict"""
    base = {"k": 1, "m": {"n": 2}}
    assert deep_merge(base, {}) is not base
    override = {"p": 5}
    assert deep_merge({}, override) is not override
