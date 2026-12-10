import pytest

from src.solution import Validator


def test_rule02_field_name_that_is_not_a_str_raises_value_error():
    """Rule 2: name must be a [...] str else ValueError"""
    for bad in (5, 2.5, None, b"age"):
        with pytest.raises(ValueError):
            Validator().field(bad)


def test_rule03_empty_field_name_raises_value_error():
    """Rule 3: non-empty"""
    with pytest.raises(ValueError):
        Validator().field("")
    v = Validator().field("age").required()
    with pytest.raises(ValueError):
        v.field("")


def test_rule09_first_failing_rule_is_the_one_added_first():
    """Rule 9: rules in the order added"""
    low_first = Validator().field("n").min(10).max(1)
    assert low_first.validate({"n": 5}) == ["n must be >= 10"]
    high_first = Validator().field("n").max(1).min(10)
    assert high_first.validate({"n": 5}) == ["n must be <= 1"]
    v = Validator().field("word").custom(lambda s: False, "word rejected").matches("[a-z]+")
    assert v.validate({"word": "ABC"}) == ["word rejected"]


def test_rule11_data_that_is_not_a_dict_raises_type_error():
    """Rule 11: data that is not a dict raises TypeError"""
    v = Validator().field("age").required().type(int)
    for bad in ([], [("age", 5)], (), "age", None, 7):
        with pytest.raises(TypeError):
            v.validate(bad)


def test_rule13_value_of_another_type_gives_the_type_message():
    """Rule 13: '<field> must be <t.__name__>' when isinstance(value, t) is false"""
    assert Validator().field("name").type(str).validate({"name": 7}) == ["name must be str"]
    assert Validator().field("ratio").type(float).validate({"ratio": "0.5"}) == ["ratio must be float"]
    assert Validator().field("tags").type(list).validate({"tags": ("a", "b")}) == ["tags must be list"]
    assert Validator().field("name").type(str).validate({"name": "Ann"}) == []


def test_rule19_custom_message_when_fn_returns_a_falsy_value():
    """Rule 19: the custom message when fn(value) returns a falsy value"""

    def returns_zero(value):
        return 0

    def returns_none(value):
        return None

    def returns_empty_text(value):
        return ""

    v = Validator().field("size").custom(lambda x: x > 100, "size too small")
    assert v.validate({"size": 7}) == ["size too small"]
    assert v.validate({"size": 500}) == []
    for fn in (returns_zero, returns_none, returns_empty_text):
        w = Validator().field("tag").custom(fn, "tag rejected")
        assert w.validate({"tag": "abc"}) == ["tag rejected"]


def test_rule20_absent_field_without_required_gives_no_message():
    """Rule 20: A field that is absent from data and has no required() rule produces no messages"""
    v = Validator().field("nick").type(str)
    v.field("age").min(18).max(65)
    v.field("code").matches("[a-z]+")
    v.field("count").custom(lambda x: x % 2 == 0, "count must be even")
    assert v.validate({}) == []
    assert v.validate({"other": 1}) == []
    assert v.validate({"age": 30}) == []


def test_rule21_only_the_first_failing_rule_of_a_declaration_is_reported():
    """Rule 21: For one field declaration, checking stops at the first failing rule, so a declaration contributes at most one message"""
    v = Validator().field("n").min(10).max(1)
    assert v.validate({"n": 5}) == ["n must be >= 10"]
    w = Validator().field("qty").type(int).max(5)
    assert w.validate({"qty": "many"}) == ["qty must be int"]
    calls = []

    def record(value):
        calls.append(value)
        return False

    x = Validator().field("word").matches("[a-z]+").custom(record, "word rejected")
    assert x.validate({"word": "ABC"}) == ["word must match [a-z]+"]
    assert calls == []
