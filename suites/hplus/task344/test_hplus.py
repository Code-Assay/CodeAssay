import pytest

from src.solution import SelectBuilder


def test_rule06_columns_without_names_renders_star():
    """Rule 6: columns() with no names renders *"""
    assert SelectBuilder("orders").columns().build() == ('SELECT * FROM "orders"', ())
    assert SelectBuilder("orders").columns("total").columns().build() == ('SELECT * FROM "orders"', ())


def test_rule08_operator_outside_the_list_raises_value_error():
    """Rule 8: op must be one of =, !=, <, <=, >, >=, LIKE, IN, otherwise where raises ValueError"""
    for op in ("<>", "IS", "NOT IN", "BETWEEN", ""):
        with pytest.raises(ValueError):
            SelectBuilder("users").where("age", op, 1)


def test_rule09_in_value_that_is_no_list_or_tuple_raises_value_error():
    """Rule 9: for IN the value must be a list or tuple [...] (ValueError otherwise)"""
    for value in ("ab", {1, 2}, {"a": 1}, 7.5):
        with pytest.raises(ValueError):
            SelectBuilder("users").where("id", "IN", value)


def test_rule10_in_without_elements_raises_value_error():
    """Rule 10: with at least one element"""
    with pytest.raises(ValueError):
        SelectBuilder("items").columns("sku").where("sku", "IN", [])
    with pytest.raises(ValueError):
        SelectBuilder("items").where("price", "IN", ())


def test_rule17_direction_that_is_not_asc_or_desc_raises_value_error():
    """Rule 17: direction must be 'asc' or 'desc' [...] (ValueError otherwise)"""
    for direction in ("ascending", "down", "", "asc desc"):
        with pytest.raises(ValueError):
            SelectBuilder("users").order_by("name", direction)


def test_rule21_negative_limit_and_offset_raise_value_error():
    """Rule 21: limit and offset must be non-negative [...] (ValueError)"""
    with pytest.raises(ValueError):
        SelectBuilder("users").limit(-5)
    with pytest.raises(ValueError):
        SelectBuilder("users").offset(-2)


def test_rule22_limit_and_offset_that_are_no_ints_raise_value_error():
    """Rule 22: limit and offset must be [...] ints [...] (ValueError)"""
    # The sentence names ValueError once, at its end, after the part on bool.
    # The type of the error for a value that is not an int is therefore not
    # asserted, only that the value is refused.
    for bad in (1.5, 4.0, "10"):
        with pytest.raises(Exception):
            SelectBuilder("users").limit(bad)
        with pytest.raises(Exception):
            SelectBuilder("users").offset(bad)


def test_rule23_bool_limit_and_offset_raise_value_error():
    """Rule 23: bool is rejected (ValueError)"""
    for bad in (True, False):
        with pytest.raises(ValueError):
            SelectBuilder("events").limit(bad)
        with pytest.raises(ValueError):
            SelectBuilder("events").offset(bad)


def test_rule24_build_with_offset_and_no_limit_raises_value_error():
    """Rule 24: build() raises ValueError when an offset was given without a limit"""
    builder = SelectBuilder("events").columns("id").where("kind", "=", "x").order_by("id").offset(20)
    with pytest.raises(ValueError):
        builder.build()
    with pytest.raises(ValueError):
        SelectBuilder("events").offset(0).build()


def test_rule27_offset_is_rendered_as_a_placeholder():
    """Rule 27: OFFSET ?"""
    sql, _ = SelectBuilder("events").columns("id").limit(25).offset(50).build()
    assert sql == 'SELECT "id" FROM "events" LIMIT ? OFFSET ?'


def test_rule30_limit_value_then_offset_value_end_the_params():
    """Rule 30: the limit and offset values are appended to params in that order"""
    _, params = SelectBuilder("events").where("kind", "=", "click").limit(7).offset(40).build()
    assert params == ("click", 7, 40)
    _, params = SelectBuilder("events").where("kind", "IN", ["a", "b"]).offset(3).limit(9).build()
    assert params == ("a", "b", 9, 3)
