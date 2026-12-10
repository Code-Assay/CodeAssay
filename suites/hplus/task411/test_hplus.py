import pytest

from src.solution import chi_square, contingency


def test_rule06_row_categories_are_sorted_whatever_the_order_of_the_pairs():
    """Rule 6: 'rows' (sorted"""
    t = contingency([("pear", "s"), ("apple", "s"), ("mango", "t"), ("apple", "t")])
    assert list(t["rows"]) == ["apple", "mango", "pear"]
    t = contingency([("d", "s"), ("c", "s"), ("d", "s")])
    assert list(t["rows"]) == ["c", "d"]


def test_rule08_column_categories_are_sorted_whatever_the_order_of_the_pairs():
    """Rule 8: 'cols' (sorted"""
    t = contingency([("r", "zeta"), ("s", "alpha"), ("r", "mid"), ("s", "zeta")])
    assert list(t["cols"]) == ["alpha", "mid", "zeta"]
    t = contingency([("r", "n"), ("r", "m"), ("r", "n")])
    assert list(t["cols"]) == ["m", "n"]


def test_rule15_dict_without_rows_or_without_cols_raises_key_error():
    """Rule 15: a missing key raises KeyError"""
    pairs = [("u", "p")] * 4 + [("u", "q")] * 6 + [("v", "p")] * 7 + [("v", "q")] * 3
    without_rows = contingency(pairs)
    del without_rows["rows"]
    with pytest.raises(KeyError):
        chi_square(without_rows)
    without_cols = contingency(pairs)
    del without_cols["cols"]
    with pytest.raises(KeyError):
        chi_square(without_cols)
    with pytest.raises(KeyError):
        chi_square({})
