import pytest

from src.solution import Validator


def age_validator():
    return Validator().field("age").required().type(int).min(3).max(10)


def test_type_mismatch_message_uses_type_name():
    v = Validator().field("age").type(int)
    assert v.validate({"age": "5"}) == ["age must be int"]


def test_missing_optional_field_produces_no_messages():
    v = Validator().field("nick").type(str).min("a")
    assert v.validate({}) == []


def test_non_dict_data_raises_type_error():
    with pytest.raises(TypeError):
        age_validator().validate(["age"])


def test_empty_field_name_raises_value_error():
    with pytest.raises(ValueError):
        Validator().field("")


def test_custom_rule_uses_given_message():
    v = Validator().field("n").custom(lambda x: x % 2 == 0, "n must be even")
    assert v.validate({"n": 3}) == ["n must be even"]
    assert v.validate({"n": 4}) == []


def test_first_failing_rule_stops_checks_for_that_field():
    v = Validator().field("age").type(int).min(3).max(10)
    assert v.validate({"age": "x"}) == ["age must be int"]


def test_required_reported_regardless_of_rule_position():
    v = Validator().field("x").type(int).min(3).required()
    assert v.validate({}) == ["x is required"]
    assert v.validate({"x": 5}) == []
    assert v.validate({"x": 1}) == ["x must be >= 3"]
