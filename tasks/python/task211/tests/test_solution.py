import pytest

from src.solution import Validator


def age_validator():
    return Validator().field("age").required().type(int).min(3).max(10)


def test_worked_example_from_description():
    v = age_validator()
    assert v.validate({"age": 12}) == ["age must be <= 10"]
    assert v.validate({"age": 5}) == []
    assert v.validate({}) == ["age is required"]


def test_type_mismatch_message_uses_type_name():
    v = Validator().field("age").type(int)
    assert v.validate({"age": "5"}) == ["age must be int"]


def test_rule_before_field_raises_runtime_error():
    with pytest.raises(RuntimeError):
        Validator().required()


def test_missing_optional_field_produces_no_messages():
    v = Validator().field("nick").type(str).min("a")
    assert v.validate({}) == []


def test_min_and_max_boundaries_inclusive():
    v = age_validator()
    assert v.validate({"age": 3}) == []
    assert v.validate({"age": 10}) == []
    assert v.validate({"age": 2}) == ["age must be >= 3"]
    assert v.validate({"age": 11}) == ["age must be <= 10"]


def test_non_dict_data_raises_type_error():
    with pytest.raises(TypeError):
        age_validator().validate(["age"])


def test_bool_is_rejected_for_int_type():
    v = Validator().field("flag").type(int)
    assert v.validate({"flag": True}) == ["flag must be int"]
    assert v.validate({"flag": 1}) == []


def test_empty_field_name_raises_value_error():
    with pytest.raises(ValueError):
        Validator().field("")


def test_matches_uses_fullmatch_and_requires_str():
    v = Validator().field("code").matches(r"[A-Z]{3}")
    assert v.validate({"code": "ABC"}) == []
    assert v.validate({"code": "ABCD"}) == ["code must match [A-Z]{3}"]
    assert v.validate({"code": 123}) == ["code must match [A-Z]{3}"]


def test_custom_rule_uses_given_message():
    v = Validator().field("n").custom(lambda x: x % 2 == 0, "n must be even")
    assert v.validate({"n": 3}) == ["n must be even"]
    assert v.validate({"n": 4}) == []


def test_messages_follow_declaration_order_across_fields():
    v = Validator().field("b").required().field("a").required()
    assert v.validate({}) == ["b is required", "a is required"]


def test_first_failing_rule_stops_checks_for_that_field():
    v = Validator().field("age").type(int).min(3).max(10)
    assert v.validate({"age": "x"}) == ["age must be int"]


def test_rule_methods_return_the_same_validator():
    v = Validator()
    assert v.field("x") is v
    assert v.required() is v
    assert v.min(1) is v


def test_required_reported_regardless_of_rule_position():
    v = Validator().field("x").type(int).min(3).required()
    assert v.validate({}) == ["x is required"]
    assert v.validate({"x": 5}) == []
    assert v.validate({"x": 1}) == ["x must be >= 3"]


def test_repeated_field_declarations_are_reported_separately():
    v = Validator().field("x").min(10).field("x").max(1)
    assert v.validate({"x": 5}) == ["x must be >= 10", "x must be <= 1"]
