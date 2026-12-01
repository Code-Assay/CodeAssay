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
