import pytest

from src.solution import CsvReport, ReportRenderer


def test_rule02_columns_are_sorted():
    """Rule 2: columns, the sorted list"""
    seen = []

    class Spy(ReportRenderer):
        def header(self, columns):
            seen.append(list(columns))
            return "h"

        def format_row(self, row, columns):
            seen.append(list(columns))
            return "r"

        def footer(self, count):
            return None

    rows = [{"q": 1, "c": 2}, {"m": 3}]
    Spy().render(rows)
    assert seen and all(columns == ["c", "m", "q"] for columns in seen)
    assert CsvReport().render(rows) == "c,m,q\n2,,1\n,3,"


def test_rule10_lines_that_are_all_empty_are_still_joined():
    r"""Rule 10: when every line is empty the result is the empty lines joined, so a header line and one row line that are both empty give '\n'"""

    class Blank(ReportRenderer):
        def header(self, columns):
            return ""

        def format_row(self, row, columns):
            return ""

        def footer(self, count):
            return None

    assert Blank().render([{"k": 1}]) == "\n"
    assert Blank().render([{"k": 1}, {"k": 2}]) == "\n\n"
    # a row without keys: no columns, so the header line and the row line of CsvReport are empty
    assert CsvReport().render([{}]) == "\n"


def test_rule12_subclass_without_one_hook_cannot_be_instantiated():
    """Rule 12: or a subclass that leaves any hook unimplemented, raises TypeError"""

    class NoHeader(ReportRenderer):
        def format_row(self, row, columns):
            return "r"

        def footer(self, count):
            return None

    class NoFormatRow(ReportRenderer):
        def header(self, columns):
            return "h"

        def footer(self, count):
            return None

    class NoFooter(ReportRenderer):
        def header(self, columns):
            return "h"

        def format_row(self, row, columns):
            return "r"

    for cls in (NoHeader, NoFormatRow, NoFooter):
        with pytest.raises(TypeError):
            cls()
