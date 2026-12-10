import pytest

from src.solution import join


def test_rule05_repeated_key_values_give_every_pair():
    """Rule 5: including every pair when a key value repeats on either side"""
    left = [{"k": "x", "a": 1}]
    right = [{"k": "x", "b": 10}, {"k": "x", "b": 20}, {"k": "x", "b": 30}]
    assert sorted(r["b"] for r in join(left, right, "k")) == [10, 20, 30]
    left = [{"k": 7, "a": 1}, {"k": 7, "a": 2}, {"k": 7, "a": 3}]
    right = [{"k": 7, "b": 10}]
    assert sorted(r["a"] for r in join(left, right, "k")) == [1, 2, 3]
    left = [{"k": 7, "a": 1}, {"k": 7, "a": 2}]
    right = [{"k": 7, "b": 10}, {"k": 7, "b": 20}]
    assert sorted((r["a"], r["b"]) for r in join(left, right, "k")) == [(1, 10), (1, 20), (2, 10), (2, 20)]


def test_rule06_left_join_keeps_left_rows_without_match():
    """Rule 6: 'left' additionally keeps left rows with no match"""
    left = [{"k": 1, "a": "p"}, {"k": 2, "a": "q"}, {"k": 3, "a": "r"}]
    right = [{"k": 2, "b": "x"}]
    rows = join(left, right, "k", "left")
    assert sorted(r["k"] for r in rows) == [1, 2, 3]
    assert sorted(r["a"] for r in rows) == ["p", "q", "r"]
    rows = join([{"k": 9, "a": 0}], [], "k", "left")
    assert len(rows) == 1 and rows[0]["k"] == 9 and rows[0]["a"] == 0


def test_rule07_left_row_without_match_has_none_for_right_only_fields():
    """Rule 7: with every right-only field set to None"""
    left = [{"k": 1, "name": "n1"}, {"k": 2, "name": "n2"}]
    right = [{"k": 2, "score": 5, "rank": 1}]
    unmatched = [r for r in join(left, right, "k", "left") if r["k"] == 1]
    assert len(unmatched) == 1
    assert unmatched[0]["score"] is None
    assert unmatched[0]["rank"] is None


def test_rule13_matches_of_a_left_row_come_in_right_input_order():
    """Rule 13: each followed by its matches in right input order"""
    left = [{"k": "a", "n": 1}]
    right = [{"k": "a", "m": 30}, {"k": "b", "m": 0}, {"k": "a", "m": 10}, {"k": "a", "m": 20}]
    assert [r["m"] for r in join(left, right, "k")] == [30, 10, 20]
    left = [{"k": 1, "n": "x"}, {"k": 2, "n": "y"}]
    right = [{"k": 2, "m": "d"}, {"k": 1, "m": "c"}, {"k": 2, "m": "b"}, {"k": 1, "m": "a"}]
    assert [(r["n"], r["m"]) for r in join(left, right, "k")] == [("x", "c"), ("x", "a"), ("y", "d"), ("y", "b")]


def test_rule15_unmatched_right_rows_keep_input_order():
    """Rule 15: unmatched right rows in input order"""
    left = [{"k": 5, "a": 1}]
    right = [{"k": 9, "b": "z"}, {"k": 5, "b": "m"}, {"k": 2, "b": "y"}, {"k": 7, "b": "x"}]
    for how in ("right", "outer"):
        rows = join(left, right, "k", how)
        assert [r["b"] for r in rows if r["k"] != 5] == ["z", "y", "x"]


def test_rule19_every_dict_has_every_field_with_none_for_a_lacking_field():
    """Rule 19: Every output dict has the same keys [...] with None for a field the source row lacks"""
    left = [{"k": 1, "x": 10}, {"k": 2, "y": 20}]
    right = [{"k": 1, "p": "a"}, {"k": 2, "q": "b"}]
    rows = {r["k"]: r for r in join(left, right, "k")}
    assert rows[1] == {"k": 1, "x": 10, "y": None, "p": "a", "q": None}
    assert rows[2] == {"k": 2, "x": None, "y": 20, "p": None, "q": "b"}


def test_rule20_key_field_is_the_first_key_of_every_dict():
    """Rule 20: on first"""
    left = [{"a": 1, "k": 1}, {"b": 2, "a": 3, "k": 2}]
    right = [{"c": 3, "k": 1}, {"c": 4, "k": 8}]
    for how in ("inner", "left", "right", "outer"):
        rows = join(left, right, "k", how)
        assert rows
        for r in rows:
            assert list(r)[0] == "k"


def test_rule21_left_field_names_in_first_appearance_order():
    """Rule 21: then every field name that appears in any left row in first-appearance order"""
    names = {"zeta", "alpha", "mid"}
    left = [{"k": 1, "zeta": 1, "alpha": 2}, {"k": 2, "mid": 3, "alpha": 4}]
    rows = join(left, [], "k", "left")
    assert len(rows) == 2
    for r in rows:
        assert [n for n in r if n in names] == ["zeta", "alpha", "mid"]
    rows = join(left, [{"k": 2, "w": 0}], "k")
    assert len(rows) == 1
    assert [n for n in rows[0] if n in names] == ["zeta", "alpha", "mid"]


def test_rule22_right_field_names_come_after_left_field_names():
    """Rule 22: then every field name that appears in any right row"""
    left = [{"k": 1, "n": "x"}, {"k": 2, "m": "y"}]
    right = [{"k": 1, "b": 1}, {"k": 3, "a": 2}]
    for how in ("inner", "outer"):
        rows = join(left, right, "k", how)
        assert rows
        for r in rows:
            order = list(r)
            assert max(order.index("n"), order.index("m")) < min(order.index("b"), order.index("a"))


def test_rule23_right_field_names_in_first_appearance_order():
    """Rule 23: any right row in the same order"""
    names = {"zeta", "alpha", "mid"}
    left = [{"k": 1, "w": 0}]
    right = [{"k": 1, "zeta": 1, "alpha": 2}, {"k": 2, "mid": 3, "alpha": 4}]
    for how in ("inner", "right"):
        rows = join(left, right, "k", how)
        assert rows
        for r in rows:
            assert [n for n in r if n in names] == ["zeta", "alpha", "mid"]


def test_rule25_name_in_later_rows_of_both_inputs_is_shared():
    """Rule 25: (a name is shared when it appears in any left row and any right row)"""
    left = [{"k": 1, "u": 0}, {"k": 2, "t": "L"}]
    right = [{"k": 3, "w": 0}, {"k": 4, "t": "R"}]
    rows = {r["k"]: r for r in join(left, right, "k", "outer")}
    assert "t" not in rows[2] and rows[2]["t_l"] == "L" and rows[2]["t_r"] is None
    assert "t" not in rows[4] and rows[4]["t_l"] is None and rows[4]["t_r"] == "R"


def test_rule27_equal_suffixes_raise_value_error():
    """Rule 27: suffixes that are equal raises ValueError"""
    with pytest.raises(ValueError):
        join([{"k": 1, "a": 1}], [{"k": 1, "a": 2}], "k", suffixes=("_s", "_s"))
    with pytest.raises(ValueError):
        join([{"k": 1, "a": 1}], [{"k": 1, "a": 2}], "k", "outer", ("", ""))


def test_rule28_row_that_is_not_a_dict_raises_type_error():
    """Rule 28: a row that is not a dict raises TypeError"""
    good = [{"k": 1, "a": 1}]
    for bad in ("abc", [("k", 1), ("a", 2)], {"x", "y"}):
        with pytest.raises(TypeError):
            join([bad], good, "k")
        with pytest.raises(TypeError):
            join(good, [bad], "k")
