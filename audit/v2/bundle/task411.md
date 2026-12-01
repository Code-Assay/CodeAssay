# task411: Contingency Table and Chi-Square

## Description

Implement contingency(rows: list[tuple[str, str]]) -> dict and chi_square(table: dict) -> tuple[float, int]. contingency takes (row_category, column_category) pairs of str (TypeError for anything else; ValueError for an empty list) and returns a dict with keys 'rows' (sorted distinct row categories), 'cols' (sorted distinct column categories), 'table' (dict mapping each row category to a dict mapping every column category to its count, 0 where absent), 'row_totals', 'col_totals' (dicts of counts), and 'total'. chi_square accepts a dict of that shape (only 'rows', 'cols' and 'table' are read; a missing key raises KeyError) and returns (statistic, degrees_of_freedom): with expected count E_ij = row_total_i * col_total_j / total, the statistic is the sum over all cells of (O_ij - E_ij) ** 2 / E_ij and the degrees of freedom are (number of rows - 1) * (number of columns - 1). Every expected count must be positive, which fails when some row or column total is 0 (ValueError), and a table with a single row or a single column raises ValueError. Example: rows [('a', 'x')] * 10 + [('a', 'y')] * 20 + [('b', 'x')] * 30 + [('b', 'y')] * 40 give totals {'a': 30, 'b': 70}, {'x': 40, 'y': 60}, total 100, and chi_square gives (statistic approx 0.7937, 1).

## Reference solution (src/solution.py)

```python
def contingency(rows: list) -> dict:
    if not isinstance(rows, list):
        raise TypeError("rows must be a list of pairs")
    for pair in rows:
        if (not isinstance(pair, tuple) or len(pair) != 2
                or not all(isinstance(x, str) for x in pair)):
            raise TypeError("each row must be a (row_category, column_category) pair of str")
    if not rows:
        raise ValueError("rows must not be empty")
    row_cats = sorted({r for r, _ in rows})
    col_cats = sorted({c for _, c in rows})
    table = {r: {c: 0 for c in col_cats} for r in row_cats}
    for r, c in rows:
        table[r][c] += 1
    row_totals = {r: sum(table[r].values()) for r in row_cats}
    col_totals = {c: sum(table[r][c] for r in row_cats) for c in col_cats}
    return {
        "rows": row_cats,
        "cols": col_cats,
        "table": table,
        "row_totals": row_totals,
        "col_totals": col_totals,
        "total": len(rows),
    }


def chi_square(table: dict) -> tuple:
    row_cats, col_cats, counts = table["rows"], table["cols"], table["table"]
    if len(row_cats) < 2 or len(col_cats) < 2:
        raise ValueError("chi-square needs at least two rows and two columns")
    row_totals = {r: sum(counts[r][c] for c in col_cats) for r in row_cats}
    col_totals = {c: sum(counts[r][c] for r in row_cats) for c in col_cats}
    total = sum(row_totals.values())
    if any(v <= 0 for v in row_totals.values()) or any(v <= 0 for v in col_totals.values()):
        raise ValueError("every expected count must be positive")
    statistic = 0.0
    for r in row_cats:
        for c in col_cats:
            expected = row_totals[r] * col_totals[c] / total
            statistic += (counts[r][c] - expected) ** 2 / expected
    return statistic, (len(row_cats) - 1) * (len(col_cats) - 1)
```

## Full test suite (tests/test_solution.py)

```python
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
```
