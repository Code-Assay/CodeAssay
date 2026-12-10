import pytest

from src.solution import pivot, to_table


def test_rule02_unknown_aggfunc_is_reported_before_the_values_are_inspected():
    """Rule 2: pivot first checks aggfunc"""
    with pytest.raises(ValueError):
        pivot([{"k": "n", "g": "p", "amount": "text"}], "k", "g", "amount", "median")
    with pytest.raises(ValueError):
        pivot([{"k": "n", "g": "p", "amount": True}], "k", "g", "amount", "total")


def test_rule04_record_without_the_index_field_is_skipped():
    """Rule 4: A record that lacks the index field [...] is skipped"""
    rows = [
        {"city": "Oslo", "year": 2020, "n": 3},
        {"year": 2020, "n": 50},
        {"city": "Oslo", "year": 2020, "n": 4},
    ]
    assert pivot(rows, "city", "year", "n") == {"Oslo": {2020: 7}}
    assert pivot(rows, "city", "year", "n", "count") == {"Oslo": {2020: 2}}


def test_rule05_record_without_the_columns_field_is_skipped():
    """Rule 5: or the columns field"""
    rows = [
        {"city": "Rome", "year": 2021, "n": 1.5},
        {"city": "Rome", "n": 100},
        {"city": "Rome", "year": 2021, "n": 2.5},
    ]
    assert pivot(rows, "city", "year", "n") == {"Rome": {2021: 4.0}}
    assert pivot(rows, "city", "year", "n", "max") == {"Rome": {2021: 2.5}}


def test_rule06_skipped_record_adds_no_row_key_and_no_column_key():
    """Rule 6: entirely"""
    rows = [
        {"team": "red", "day": "mon", "pts": 2},
        {"day": "tue", "pts": 9},
        {"team": "blue", "pts": 9},
        {"team": "red", "day": "mon", "pts": 5},
    ]
    assert pivot(rows, "team", "day", "pts") == {"red": {"mon": 7}}
    assert pivot(rows, "team", "day", "pts", "count") == {"red": {"mon": 2}}


def test_rule10_bool_value_raises_type_error():
    """Rule 10: every value that is used must be an int or a float, and a bool [...] raises TypeError"""
    rows = [{"k": "a", "g": "x", "n": 2}, {"k": "a", "g": "x", "n": False}]
    with pytest.raises(TypeError):
        pivot(rows, "k", "g", "n", "mean")
    with pytest.raises(TypeError):
        pivot(rows, "k", "g", "n", "max")


def test_rule11_value_of_another_type_raises_type_error():
    """Rule 11: or any other type raises TypeError"""
    with pytest.raises(TypeError):
        pivot([{"k": "a", "g": "x", "n": "7"}], "k", "g", "n", "min")
    with pytest.raises(TypeError):
        pivot([{"k": "a", "g": "x", "n": (1, 2)}, {"k": "a", "g": "x", "n": (3,)}], "k", "g", "n", "max")


def test_rule12_count_accepts_values_of_any_type():
    """Rule 12: 'count' never inspects the values"""
    rows = [
        {"k": "a", "g": "x", "n": None},
        {"k": "a", "g": "x", "n": False},
        {"k": "a", "g": "y", "n": {"deep": 1}},
        {"k": "a", "g": "y", "n": "7"},
    ]
    assert pivot(rows, "k", "g", "n", "count") == {"a": {"x": 2, "y": 2}}


def test_rule19_mean_of_ints_is_a_float():
    """Rule 19: as a float"""
    rows = [{"k": "a", "g": "x", "n": 2}, {"k": "a", "g": "x", "n": 6}, {"k": "b", "g": "x", "n": 9}]
    result = pivot(rows, "k", "g", "n", "mean")
    assert isinstance(result["a"]["x"], float)
    assert isinstance(result["b"]["x"], float)


def test_rule25_header_holds_the_column_keys_in_sorted_order():
    """Rule 25: followed by the sorted column keys"""
    assert to_table({"r1": {"b": 1, "a": 2, "c": 3}})[0] == ["index", "a", "b", "c"]
    assert to_table({"n": {"z": 1, "y": 2}, "m": {"z": 3, "y": 4}})[0] == ["index", "y", "z"]


def test_rule27_rows_follow_the_order_of_pivoted():
    """Rule 27: in the same order as pivoted"""
    table = to_table({"pear": {"x": 1}, "apple": {"x": 2}, "fig": {"x": 3}})
    assert [row[0] for row in table[1:]] == ["pear", "apple", "fig"]


def test_rule28_cell_values_follow_the_order_of_the_header():
    """Rule 28: in column order"""
    for pivoted in ({"k": {"b": 10, "a": 20}}, {"k1": {"n": 1, "m": 2}, "k2": {"m": 3, "n": 4}}):
        table = to_table(pivoted)
        header = table[0]
        assert len(table) == len(pivoted) + 1
        for row in table[1:]:
            assert row[1:] == [pivoted[row[0]][column] for column in header[1:]]
