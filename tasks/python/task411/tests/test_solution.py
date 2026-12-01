import pytest

from src.solution import chi_square, contingency


def rows_2x2():
    return [("a", "x")] * 10 + [("a", "y")] * 20 + [("b", "x")] * 30 + [("b", "y")] * 40


def test_worked_example():
    t = contingency(rows_2x2())
    assert t["row_totals"] == {"a": 30, "b": 70}
    assert t["col_totals"] == {"x": 40, "y": 60}
    assert t["total"] == 100
    stat, dof = chi_square(t)
    assert stat == pytest.approx(0.7937, abs=1e-4)
    assert dof == 1


def test_table_shape_and_zero_fill():
    t = contingency([("b", "y"), ("a", "x"), ("a", "x")])
    assert t["rows"] == ["a", "b"] and t["cols"] == ["x", "y"]
    assert t["table"] == {"a": {"x": 2, "y": 0}, "b": {"x": 0, "y": 1}}
    assert t["row_totals"] == {"a": 2, "b": 1}
    assert t["col_totals"] == {"x": 2, "y": 1}
    assert t["total"] == 3


def test_contingency_errors():
    with pytest.raises(ValueError):
        contingency([])
    for bad in ([("a", 1)], [["a", "x"]], [("a", "x", "z")], "ax", None):
        with pytest.raises(TypeError):
            contingency(bad)


def test_perfect_independence_gives_zero():
    rows = [("a", "x")] * 5 + [("a", "y")] * 5 + [("b", "x")] * 5 + [("b", "y")] * 5
    stat, dof = chi_square(contingency(rows))
    assert stat == 0.0 and dof == 1


def test_perfect_association_2x2():
    rows = [("a", "x")] * 10 + [("b", "y")] * 10
    stat, dof = chi_square(contingency(rows))
    assert stat == pytest.approx(20.0)
    assert dof == 1


def test_three_by_two_hand_computed():
    rows = [("r1", "c1")] * 20 + [("r1", "c2")] * 10 + [("r2", "c1")] * 15 + [("r2", "c2")] * 15 + [("r3", "c1")] * 5 + [("r3", "c2")] * 35
    stat, dof = chi_square(contingency(rows))
    # totals: r1 30, r2 30, r3 40; c1 40, c2 60; total 100
    expected = {("r1", "c1"): 12, ("r1", "c2"): 18, ("r2", "c1"): 12, ("r2", "c2"): 18, ("r3", "c1"): 16, ("r3", "c2"): 24}
    observed = {("r1", "c1"): 20, ("r1", "c2"): 10, ("r2", "c1"): 15, ("r2", "c2"): 15, ("r3", "c1"): 5, ("r3", "c2"): 35}
    manual = sum((observed[k] - expected[k]) ** 2 / expected[k] for k in expected)
    assert stat == pytest.approx(manual)
    assert dof == 2


def test_chi_square_rejects_degenerate_tables():
    with pytest.raises(ValueError):
        chi_square(contingency([("a", "x"), ("a", "y")]))
    with pytest.raises(ValueError):
        chi_square(contingency([("a", "x"), ("b", "x")]))
    zero_col = {"rows": ["a", "b"], "cols": ["x", "y"],
                "table": {"a": {"x": 1, "y": 0}, "b": {"x": 2, "y": 0}}}
    with pytest.raises(ValueError):
        chi_square(zero_col)
    zero_row = {"rows": ["a", "b"], "cols": ["x", "y"],
                "table": {"a": {"x": 0, "y": 0}, "b": {"x": 2, "y": 3}}}
    with pytest.raises(ValueError):
        chi_square(zero_row)


def test_chi_square_reads_only_the_table_keys():
    minimal = {"rows": ["a", "b"], "cols": ["x", "y"],
               "table": {"a": {"x": 10, "y": 20}, "b": {"x": 30, "y": 40}}}
    assert chi_square(minimal)[0] == pytest.approx(0.7937, abs=1e-4)
    with pytest.raises(KeyError):
        chi_square({"rows": ["a", "b"], "cols": ["x", "y"]})


def test_result_types():
    stat, dof = chi_square(contingency(rows_2x2()))
    assert isinstance(stat, float) and isinstance(dof, int)


def test_larger_table_degrees_of_freedom():
    rows = [(r, c) for r in "abcd" for c in "wxyz"] + [("a", "w")] * 3
    stat, dof = chi_square(contingency(rows))
    assert dof == 9 and stat > 0


def test_row_or_column_total_of_one_is_allowed():
    rows = [("a", "x")] + [("b", "x")] * 3 + [("b", "y")] * 2
    stat, dof = chi_square(contingency(rows))
    assert dof == 1 and stat >= 0
    cols = [("a", "x")] + [("a", "y")] * 3 + [("b", "y")] * 2
    stat, dof = chi_square(contingency(cols))
    assert dof == 1 and stat >= 0
