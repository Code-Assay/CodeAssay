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


def test_contingency_errors():
    with pytest.raises(ValueError):
        contingency([])
    for bad in ([("a", 1)], [["a", "x"]], [("a", "x", "z")], "ax", None):
        with pytest.raises(TypeError):
            contingency(bad)


def test_perfect_association_2x2():
    rows = [("a", "x")] * 10 + [("b", "y")] * 10
    stat, dof = chi_square(contingency(rows))
    assert stat == pytest.approx(20.0)
    assert dof == 1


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


def test_result_types():
    stat, dof = chi_square(contingency(rows_2x2()))
    assert isinstance(stat, float) and isinstance(dof, int)


def test_row_or_column_total_of_one_is_allowed():
    rows = [("a", "x")] + [("b", "x")] * 3 + [("b", "y")] * 2
    stat, dof = chi_square(contingency(rows))
    assert dof == 1 and stat >= 0
    cols = [("a", "x")] + [("a", "y")] * 3 + [("b", "y")] * 2
    stat, dof = chi_square(contingency(cols))
    assert dof == 1 and stat >= 0
