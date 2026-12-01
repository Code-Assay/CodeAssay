import pytest

from src.solution import Contains, Equals, GreaterThan, HasKey, Spec, filter_items

ITEMS = [{"name": "ann", "age": 40}, {"name": "bob", "age": 50}, {"name": "cy", "age": 20}, {"age": 35}]


def test_or_filter_and_describe():
    spec = Equals("x", 1) | HasKey("y")
    items = [{"x": 1}, {"x": 2}, {"y": None}, {"z": 0}]
    assert filter_items(spec, items) == [{"x": 1}, {"y": None}]
    assert spec.describe() == "(x == 1 OR has y)"


def test_greater_than_boundary():
    spec = GreaterThan("age", 30)
    assert spec.is_satisfied_by({"age": 31}) is True
    assert spec.is_satisfied_by({"age": 30}) is False
    assert spec.is_satisfied_by({"age": 29}) is False


def test_or_with_non_spec_raises_type_error():
    with pytest.raises(TypeError):
        Equals("a", 1) | "x"


def test_contains_substring_and_describe():
    spec = Contains("name", "ob")
    assert filter_items(spec, ITEMS) == [{"name": "bob", "age": 50}]
    assert spec.describe() == 'name contains "ob"'


def test_describe_quotes_only_strings():
    assert Equals("age", 30).describe() == "age == 30"
    assert Equals("name", "ann").describe() == 'name == "ann"'
    assert Equals("flag", True).describe() == "flag == True"
    assert GreaterThan("score", 1.5).describe() == "score > 1.5"


def test_non_spec_on_left_raises_type_error():
    with pytest.raises(TypeError):
        5 & Equals("a", 1)
    with pytest.raises(TypeError):
        None | HasKey("a")
