import sqlite3

import pytest

from src.solution import paginate


def make_books(n=12):
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE books (id INTEGER PRIMARY KEY, title TEXT, year INTEGER)")
    conn.executemany("INSERT INTO books VALUES (?, ?, ?)", [(i, f"book{i}", 1990 + i) for i in range(1, n + 1)])
    conn.commit()
    return conn


def test_rule01_result_is_a_dict():
    """Rule 1: -> dict"""
    assert isinstance(paginate(make_books(3), "SELECT id FROM books ORDER BY id", page=1, per_page=2), dict)
    assert isinstance(paginate(make_books(0), "SELECT id FROM books"), dict)


def test_rule10_whitespace_around_the_sql_is_stripped_before_the_check():
    """Rule 10: after stripping"""
    result = paginate(make_books(4), "\n    SELECT id FROM books ORDER BY id\n")
    assert result["total"] == 4


def test_rule12_select_in_other_case_is_accepted():
    """Rule 12: (case-insensitive)"""
    assert paginate(make_books(3), "Select id FROM books ORDER BY id")["total"] == 3
    assert paginate(make_books(5), "sElEcT title FROM books")["total"] == 5


def test_rule16_limit_and_offset_inside_a_longer_word_are_allowed():
    """Rule 16: as a whole word"""
    assert paginate(make_books(3), "SELECT id AS unlimited FROM books ORDER BY id")["total"] == 3
    assert paginate(make_books(2), "SELECT id AS OFFSETS FROM books ORDER BY id")["total"] == 2


def test_rule17_limit_and_offset_inside_a_string_literal_are_allowed():
    """Rule 17: outside of string literals (a simple check that scans the text ignoring single-quoted segments)"""
    assert paginate(make_books(4), "SELECT id, 'LIMIT' AS word FROM books ORDER BY id")["total"] == 4
    assert paginate(make_books(3), "SELECT id FROM books WHERE title <> 'no OFFSET here' ORDER BY id")["total"] == 3


def test_rule18_total_counts_the_rows_of_the_query_with_its_params():
    """Rule 18: The total is computed with SELECT COUNT(*) FROM (<sql>) AS sub using the same params"""
    conn = make_books(12)
    result = paginate(conn, "SELECT id FROM books WHERE year BETWEEN ? AND ? ORDER BY id", (1995, 2000), page=1, per_page=4)
    assert result["total"] == 6


def test_rule19_a_page_holds_per_page_rows():
    """Rule 19: the items with the sql followed by LIMIT ? OFFSET ? with per_page"""
    conn = make_books(7)
    first = paginate(conn, "SELECT id FROM books ORDER BY id", page=1, per_page=3)
    assert [row["id"] for row in first["items"]] == [1, 2, 3]
    second = paginate(conn, "SELECT id FROM books ORDER BY id", page=2, per_page=3)
    assert [row["id"] for row in second["items"]] == [4, 5, 6]


def test_rule21_limit_and_offset_follow_the_params_of_the_caller():
    """Rule 21: appended to the params"""
    conn = make_books(12)
    first = paginate(conn, "SELECT id FROM books WHERE id > ? ORDER BY id", (6,), page=1, per_page=2)
    assert [row["id"] for row in first["items"]] == [7, 8]
    third = paginate(conn, "SELECT id FROM books WHERE id > ? ORDER BY id", (6,), page=3, per_page=2)
    assert [row["id"] for row in third["items"]] == [11, 12]


def test_rule22_page_and_per_page_that_are_no_ints_raise_value_error():
    """Rule 22: page and per_page must be ints [...] (ValueError otherwise)"""
    conn = make_books(5)
    for page, per_page in (("2", 10), (1, 3.0), (1, None), (1.5, 4)):
        with pytest.raises(ValueError):
            paginate(conn, "SELECT id FROM books", page=page, per_page=per_page)


def test_rule23_bool_page_or_per_page_raises_value_error():
    """Rule 23: (bool excluded)"""
    conn = make_books(5)
    with pytest.raises(ValueError):
        paginate(conn, "SELECT id FROM books", page=1, per_page=True)
    with pytest.raises(ValueError):
        paginate(conn, "SELECT id FROM books", page=True, per_page=5)


def test_rule24_page_or_per_page_below_one_raises_value_error():
    """Rule 24: of at least 1 (ValueError otherwise)"""
    conn = make_books(5)
    for page, per_page in ((0, 4), (2, 0), (-5, 3), (1, -2)):
        with pytest.raises(ValueError):
            paginate(conn, "SELECT id FROM books", page=page, per_page=per_page)
