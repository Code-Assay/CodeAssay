import pytest

from src.solution import CsvReport, ReportRenderer, TextReport

ROWS = [{"name": "ann", "age": 30}, {"name": "bob"}]


def test_worked_example_csv():
    assert CsvReport().render(ROWS) == "age,name\n30,ann\n,bob"


def test_csv_empty_rows_is_empty_string():
    assert CsvReport().render([]) == ""


def test_subclass_missing_hook_cannot_be_instantiated():
    class Partial(ReportRenderer):
        def header(self, columns):
            return "H"

    with pytest.raises(TypeError):
        Partial()


def test_csv_single_row_all_columns():
    assert CsvReport().render([{"b": 2, "a": 1}]) == "a,b\n1,2"


def test_text_sorts_keys_and_stringifies_values():
    out = TextReport().render([{"z": True, "a": 1.5, "m": None}])
    assert out == "REPORT\na=1.5; m=None; z=True\n1 rows"


def test_csv_ignores_row_key_insertion_order():
    rows = [{"b": "y", "a": "x"}, {"a": "p", "b": "q"}]
    assert CsvReport().render(rows) == "a,b\nx,y\np,q"
