# task203: Template Method (Report Renderer)

## Description

Implement the Template Method pattern for rendering a list of row dicts as text. ReportRenderer is an abstract base class (abc.ABC) whose template method render(rows: list[dict]) -> str must not be overridden. render first computes columns, the sorted list of all keys that appear in any row, then builds the output lines: it calls self.header(columns) once, then self.format_row(row, columns) once per row in the given order, then self.footer(len(rows)); if footer returns None no footer line is added. The lines are joined with a single newline and there is no trailing newline. The three hooks header(columns: list[str]) -> str, format_row(row: dict, columns: list[str]) -> str, and footer(count: int) -> str | None are abstract, so instantiating ReportRenderer directly, or a subclass that leaves any hook unimplemented, raises TypeError. Two subclasses are provided. TextReport has header 'REPORT', formats each row as the row's own key=value pairs sorted by key and joined by '; ' using str(value), and has footer str(count) + ' rows' (so one row gives '1 rows'). CsvReport has header equal to the columns joined by ',', formats each row as the values for every column in columns order joined by ',' with the empty string for a key the row lacks, and returns None from footer. An empty rows list renders the header and footer only, so TextReport().render([]) == 'REPORT\n0 rows' and CsvReport().render([]) == ''. For example, with rows = [{'name': 'ann', 'age': 30}, {'name': 'bob'}], TextReport().render(rows) == 'REPORT\nage=30; name=ann\nname=bob\n2 rows' and CsvReport().render(rows) == 'age,name\n30,ann\n,bob'.

## Reference solution (src/solution.py)

```python
from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Optional


class ReportRenderer(ABC):
    """Template method: render() fixes the algorithm, subclasses fill the hooks."""

    def render(self, rows: list[dict]) -> str:
        columns = sorted({key for row in rows for key in row})
        lines = [self.header(columns)]
        for row in rows:
            lines.append(self.format_row(row, columns))
        footer = self.footer(len(rows))
        if footer is not None:
            lines.append(footer)
        return "\n".join(lines)

    @abstractmethod
    def header(self, columns: list[str]) -> str:
        """Return the first line of the report."""

    @abstractmethod
    def format_row(self, row: dict, columns: list[str]) -> str:
        """Return one line for a row."""

    @abstractmethod
    def footer(self, count: int) -> Optional[str]:
        """Return the last line, or None to omit it."""


class TextReport(ReportRenderer):
    def header(self, columns: list[str]) -> str:
        return "REPORT"

    def format_row(self, row: dict, columns: list[str]) -> str:
        return "; ".join(f"{key}={row[key]}" for key in sorted(row))

    def footer(self, count: int) -> Optional[str]:
        return f"{count} rows"


class CsvReport(ReportRenderer):
    def header(self, columns: list[str]) -> str:
        return ",".join(columns)

    def format_row(self, row: dict, columns: list[str]) -> str:
        return ",".join(str(row[key]) if key in row else "" for key in columns)

    def footer(self, count: int) -> Optional[str]:
        return None
```

## Full test suite (tests/test_solution.py)

```python
import pytest

from src.solution import CsvReport, ReportRenderer, TextReport

ROWS = [{"name": "ann", "age": 30}, {"name": "bob"}]


def test_worked_example_text():
    assert TextReport().render(ROWS) == "REPORT\nage=30; name=ann\nname=bob\n2 rows"


def test_worked_example_csv():
    assert CsvReport().render(ROWS) == "age,name\n30,ann\n,bob"


def test_text_empty_rows_header_and_footer_only():
    assert TextReport().render([]) == "REPORT\n0 rows"


def test_csv_empty_rows_is_empty_string():
    assert CsvReport().render([]) == ""


def test_abstract_base_cannot_be_instantiated():
    with pytest.raises(TypeError):
        ReportRenderer()


def test_subclass_missing_hook_cannot_be_instantiated():
    class Partial(ReportRenderer):
        def header(self, columns):
            return "H"

    with pytest.raises(TypeError):
        Partial()


def test_text_single_row_footer_says_1_rows():
    assert TextReport().render([{"x": 1}]) == "REPORT\nx=1\n1 rows"


def test_csv_single_row_all_columns():
    assert CsvReport().render([{"b": 2, "a": 1}]) == "a,b\n1,2"


def test_render_calls_hooks_in_template_order():
    calls = []

    class Spy(ReportRenderer):
        def header(self, columns):
            calls.append(("header", tuple(columns)))
            return "H"

        def format_row(self, row, columns):
            calls.append(("row", row["id"]))
            return f"R{row['id']}"

        def footer(self, count):
            calls.append(("footer", count))
            return f"F{count}"

    out = Spy().render([{"id": 1}, {"id": 2, "z": 0}])
    assert out == "H\nR1\nR2\nF2"
    assert calls == [("header", ("id", "z")), ("row", 1), ("row", 2), ("footer", 2)]


def test_text_sorts_keys_and_stringifies_values():
    out = TextReport().render([{"z": True, "a": 1.5, "m": None}])
    assert out == "REPORT\na=1.5; m=None; z=True\n1 rows"


def test_csv_column_only_in_later_row_leaves_earlier_cell_empty():
    rows = [{"a": 1}, {"a": 2, "b": 3}, {"b": 4}]
    assert CsvReport().render(rows) == "a,b\n1,\n2,3\n,4"


def test_csv_ignores_row_key_insertion_order():
    rows = [{"b": "y", "a": "x"}, {"a": "p", "b": "q"}]
    assert CsvReport().render(rows) == "a,b\nx,y\np,q"
```
