import pytest

from src.solution import Contains, Equals, GreaterThan, HasKey, Spec, filter_items

ITEMS = [{"name": "ann", "age": 40}, {"name": "bob", "age": 50}, {"name": "cy", "age": 20}, {"age": 35}]


def test_worked_example():
    spec = GreaterThan("age", 30) & ~Equals("name", "bob")
    assert filter_items(spec, ITEMS) == [{"name": "ann", "age": 40}, {"age": 35}]
    assert spec.describe() == '(age > 30 AND NOT (name == "bob"))'


def test_or_filter_and_describe():
    spec = Equals("x", 1) | HasKey("y")
    items = [{"x": 1}, {"x": 2}, {"y": None}, {"z": 0}]
    assert filter_items(spec, items) == [{"x": 1}, {"y": None}]
    assert spec.describe() == "(x == 1 OR has y)"


def test_empty_items_gives_empty_list():
    assert filter_items(HasKey("a"), []) == []
    assert filter_items(~HasKey("a"), []) == []


def test_greater_than_boundary():
    spec = GreaterThan("age", 30)
    assert spec.is_satisfied_by({"age": 31}) is True
    assert spec.is_satisfied_by({"age": 30}) is False
    assert spec.is_satisfied_by({"age": 29}) is False


def test_and_with_non_spec_raises_type_error():
    with pytest.raises(TypeError):
        Equals("a", 1) & 5


def test_or_with_non_spec_raises_type_error():
    with pytest.raises(TypeError):
        Equals("a", 1) | "x"


def test_missing_field_is_false_never_raises():
    item = {"other": 1}
    assert Equals("name", "ann").is_satisfied_by(item) is False
    assert GreaterThan("age", 0).is_satisfied_by(item) is False
    assert Contains("name", "a").is_satisfied_by(item) is False
    assert HasKey("name").is_satisfied_by(item) is False
    assert HasKey("other").is_satisfied_by(item) is True
    assert (~Equals("name", "ann")).is_satisfied_by(item) is True


def test_contains_substring_and_describe():
    spec = Contains("name", "ob")
    assert filter_items(spec, ITEMS) == [{"name": "bob", "age": 50}]
    assert spec.describe() == 'name contains "ob"'


def test_filter_preserves_order_and_identity():
    items = [{"v": 3}, {"v": 1}, {"v": 2}, {"v": 5}]
    out = filter_items(GreaterThan("v", 1), items)
    assert out == [{"v": 3}, {"v": 2}, {"v": 5}]
    assert out[0] is items[0]
    assert out[2] is items[3]


def test_describe_quotes_only_strings():
    assert Equals("age", 30).describe() == "age == 30"
    assert Equals("name", "ann").describe() == 'name == "ann"'
    assert Equals("flag", True).describe() == "flag == True"
    assert GreaterThan("score", 1.5).describe() == "score > 1.5"


def test_negating_combined_spec():
    spec = ~(Equals("a", 1) & HasKey("b"))
    assert spec.describe() == "NOT ((a == 1 AND has b))"
    assert spec.is_satisfied_by({"a": 1, "b": 0}) is False
    assert spec.is_satisfied_by({"a": 1}) is True
    assert isinstance(spec, Spec)


def test_non_spec_on_left_raises_type_error():
    with pytest.raises(TypeError):
        5 & Equals("a", 1)
    with pytest.raises(TypeError):
        None | HasKey("a")
