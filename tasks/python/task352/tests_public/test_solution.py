import sqlite3

import pytest

from src.solution import paginate


def make(n=25):
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE t (id INTEGER PRIMARY KEY, name TEXT)")
    conn.executemany("INSERT INTO t VALUES (?, ?)", [(i, f"n{i}") for i in range(1, n + 1)])
    conn.commit()
    return conn


def test_first_page_defaults():
    result = paginate(make(), "SELECT id, name FROM t ORDER BY id")
    assert result["page"] == 1 and result["per_page"] == 10
    assert result["items"][:2] == [{"id": 1, "name": "n1"}, {"id": 2, "name": "n2"}]
    assert result["has_prev"] is False and result["has_next"] is True


def test_params_are_bound_and_total_uses_them():
    result = paginate(make(), "SELECT id FROM t WHERE id > ? ORDER BY id", (20,), page=1, per_page=3)
    assert [r["id"] for r in result["items"]] == [21, 22, 23]
    assert result["total"] == 5 and result["pages"] == 2


def test_page_and_per_page_validation():
    conn = make()
    for page, per_page in ((0, 10), (1, 0), (True, 10), (1, 2.5), (-1, 1)):
        with pytest.raises(ValueError):
            paginate(conn, "SELECT id FROM t", page=page, per_page=per_page)


def test_limit_word_inside_string_literal_is_allowed():
    conn = make(3)
    result = paginate(conn, "SELECT id, 'limit offset' AS label FROM t ORDER BY id", per_page=2)
    assert result["items"][0]["label"] == "limit offset"
    assert result["total"] == 3


def test_lowercase_select_and_surrounding_whitespace():
    result = paginate(make(2), "  select id from t order by id  ", per_page=1)
    assert result["items"] == [{"id": 1}] and result["total"] == 2


def test_limit_after_a_string_literal_is_still_rejected_and_page_two_has_prev():
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE t (a TEXT)")
    conn.executemany("INSERT INTO t VALUES (?)", [("x",)] * 5)
    conn.commit()
    with pytest.raises(ValueError):
        paginate(conn, "SELECT * FROM t WHERE a = 'x' LIMIT 5")
    assert paginate(conn, "SELECT * FROM t WHERE a = 'limit'")["total"] == 0
    second = paginate(conn, "SELECT * FROM t", page=2, per_page=2)
    assert second["has_prev"] is True and second["has_next"] is True
    third = paginate(conn, "SELECT * FROM t", page=3, per_page=2)
    assert third["has_prev"] is True and third["has_next"] is False
