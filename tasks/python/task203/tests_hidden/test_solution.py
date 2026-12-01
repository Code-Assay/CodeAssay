import pytest

from src.solution import CsvReport, ReportRenderer, TextReport

ROWS = [{"name": "ann", "age": 30}, {"name": "bob"}]


def test_worked_example_text():
    assert TextReport().render(ROWS) == "REPORT\nage=30; name=ann\nname=bob\n2 rows"


def test_text_empty_rows_header_and_footer_only():
    assert TextReport().render([]) == "REPORT\n0 rows"


def test_abstract_base_cannot_be_instantiated():
    with pytest.raises(TypeError):
        ReportRenderer()


def test_text_single_row_footer_says_1_rows():
    assert TextReport().render([{"x": 1}]) == "REPORT\nx=1\n1 rows"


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


def test_csv_column_only_in_later_row_leaves_earlier_cell_empty():
    rows = [{"a": 1}, {"a": 2, "b": 3}, {"b": 4}]
    assert CsvReport().render(rows) == "a,b\n1,\n2,3\n,4"
