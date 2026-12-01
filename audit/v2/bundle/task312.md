# task312: Text Table Formatter

## Description

Implement format_table(rows: list[list], headers: list[str] | None = None, max_width: int | None = None) -> str. Every row must be a list of the same length, and when headers is given its length must equal the row length; otherwise ValueError. A cell is rendered as '' for None, repr(value) for a float, str(value) for anything else, and when max_width is given a rendered cell longer than max_width is cut to its first max_width - 1 characters followed by the ellipsis character U+2026 (max_width must be an int >= 2, bool excluded, else ValueError). Each column is as wide as its widest rendered cell, including the header. Cells whose original value is an int or a float (bool excluded) are right-aligned; every other cell is left-aligned; headers are left-aligned. Columns are joined by two spaces. When headers is given, the second line consists of hyphens, one run per column of that column's width, joined by two spaces. Trailing spaces are removed from every line, and lines are joined with newline characters. With no rows and no headers the result is ''; with headers and no rows the result is the header line and the hyphen line. Example: format_table([['a', 1], ['bbb', 22]], ['k', 'v']) == 'k    v\n---  --\na     1\nbbb  22' and format_table([[1.5, None]], max_width=3) == '1.5'.

## Reference solution (src/solution.py)

```python
def _render(value, max_width) -> str:
    if value is None:
        text = ""
    elif isinstance(value, float):
        text = repr(value)
    else:
        text = str(value)
    if max_width is not None and len(text) > max_width:
        text = text[:max_width - 1] + "…"
    return text


def _numeric(value) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def format_table(rows: list, headers=None, max_width=None) -> str:
    if max_width is not None and (isinstance(max_width, bool) or not isinstance(max_width, int) or max_width < 2):
        raise ValueError("max_width must be an int >= 2")
    if not rows and headers is None:
        return ""
    if headers is None and not isinstance(rows[0], list):
        raise ValueError("rows must be lists of equal length")
    ncols = len(headers) if headers is not None else len(rows[0])
    for row in rows:
        if not isinstance(row, list) or len(row) != ncols:
            raise ValueError("rows must be lists of equal length")
    rendered = [[_render(cell, max_width) for cell in row] for row in rows]
    header_cells = [_render(h, max_width) for h in headers] if headers is not None else None
    widths = [0] * ncols
    for line in rendered + ([header_cells] if header_cells else []):
        for i, cell in enumerate(line):
            widths[i] = max(widths[i], len(cell))
    lines = []
    if header_cells is not None:
        lines.append("  ".join(cell.ljust(widths[i]) for i, cell in enumerate(header_cells)))
        lines.append("  ".join("-" * w for w in widths))
    for row, cells in zip(rows, rendered):
        parts = []
        for i, (value, cell) in enumerate(zip(row, cells)):
            parts.append(cell.rjust(widths[i]) if _numeric(value) else cell.ljust(widths[i]))
        lines.append("  ".join(parts))
    return "\n".join(line.rstrip() for line in lines)
```

## Full test suite (tests/test_solution.py)

```python
import pytest

from src.solution import format_table


def test_worked_examples():
    assert format_table([["a", 1], ["bbb", 22]], ["k", "v"]) == "k    v\n---  --\na     1\nbbb  22"
    assert format_table([[1.5, None]], max_width=3) == "1.5"


def test_numbers_right_aligned_and_strings_left():
    assert format_table([["x", 5], ["yy", 123]]) == "x     5\nyy  123"


def test_unequal_rows_and_header_mismatch_raise():
    with pytest.raises(ValueError):
        format_table([[1, 2], [3]])
    with pytest.raises(ValueError):
        format_table([[1, 2]], ["only"])


def test_none_and_bool_rendering():
    assert format_table([[None, True], ["a", False]]) == "   True\na  False"


def test_empty_inputs():
    assert format_table([]) == ""
    assert format_table([], ["a", "bb"]) == "a  bb\n-  --"


def test_max_width_validation_and_truncation():
    with pytest.raises(ValueError):
        format_table([["a"]], max_width=1)
    with pytest.raises(ValueError):
        format_table([["a"]], max_width=True)
    assert format_table([["abcdef"]], max_width=4) == "abc…"
    assert format_table([["abcd"]], max_width=4) == "abcd"


def test_float_uses_repr_and_int_alignment():
    assert format_table([[1.0], [2.25], [10]]) == " 1.0\n2.25\n  10"


def test_header_widens_column_and_is_left_aligned():
    assert format_table([[7]], ["number"]) == "number\n------\n     7"


def test_trailing_spaces_removed():
    out = format_table([["a", "b"], ["ccc", None]])
    assert out == "a    b\nccc"
    assert all(not line.endswith(" ") for line in out.split("\n"))


def test_truncation_applies_to_headers_too():
    assert format_table([[1]], ["longheader"], max_width=5) == "long…\n-----\n    1"


def test_non_list_row_raises_value_error():
    with pytest.raises(ValueError):
        format_table([(1, 2)])


def test_mixed_column_types_align_per_cell():
    assert format_table([[1, "a"], ["x", 2]]) == "1  a\nx  2"


def test_max_width_two_non_int_max_width_and_empty_column():
    assert format_table([["abc"]], max_width=2) == "a…"
    with pytest.raises(ValueError):
        format_table([["abc"]], max_width=2.5)
    assert format_table([[None, 1], [None, 22]]) == "   1\n  22"


def test_non_list_first_row_raises_value_error():
    with pytest.raises(ValueError):
        format_table([1])
    with pytest.raises(ValueError):
        format_table(["ab", ["a", "b"]])
```
