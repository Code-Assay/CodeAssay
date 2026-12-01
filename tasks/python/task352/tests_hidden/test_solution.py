import sqlite3

import pytest

from src.solution import paginate


def make(n=25):
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE t (id INTEGER PRIMARY KEY, name TEXT)")
    conn.executemany("INSERT INTO t VALUES (?, ?)", [(i, f"n{i}") for i in range(1, n + 1)])
    conn.commit()
    return conn


def test_worked_example():
    result = paginate(make(), "SELECT id FROM t ORDER BY id", page=3, per_page=10)
    assert len(result["items"]) == 5 and result["items"][0] == {"id": 21}
    assert (result["total"], result["pages"], result["has_next"], result["has_prev"]) == (25, 3, False, True)


def test_rejected_sql():
    conn = make()
    for bad in ("DELETE FROM t", "SELECT id FROM t;", "SELECT id FROM t LIMIT 5", "SELECT id FROM t offset 1", "SELECT 1; SELECT 2"):
        with pytest.raises(ValueError):
            paginate(conn, bad)
    with pytest.raises(TypeError):
        paginate(conn, None)


def test_empty_result_has_one_page():
    result = paginate(make(0), "SELECT id FROM t")
    assert result == {"items": [], "page": 1, "per_page": 10, "total": 0, "pages": 1, "has_next": False, "has_prev": False}


def test_page_beyond_last_is_empty_with_has_prev():
    result = paginate(make(), "SELECT id FROM t ORDER BY id", page=9, per_page=10)
    assert result["items"] == [] and result["has_next"] is False and result["has_prev"] is True
    assert result["pages"] == 3


def test_exact_multiple_of_per_page():
    result = paginate(make(20), "SELECT id FROM t ORDER BY id", page=2, per_page=10)
    assert result["pages"] == 2 and result["has_next"] is False and len(result["items"]) == 10


def test_items_are_dicts_with_all_selected_columns():
    result = paginate(make(1), "SELECT id, name, id * 2 AS twice FROM t")
    assert result["items"] == [{"id": 1, "name": "n1", "twice": 2}]
