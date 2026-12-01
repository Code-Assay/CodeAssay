# task352: Query Result Pager with Total

## Description

Implement paginate(conn, sql: str, params: tuple = (), page: int = 1, per_page: int = 10) -> dict returning {'items': list of dict rows keyed by column name, 'page': page, 'per_page': per_page, 'total': number of rows the query yields, 'pages': ceil(total / per_page) or 1 when total is 0, 'has_next': page < pages, 'has_prev': page > 1}. sql must be a single SELECT statement: after stripping, it must start with SELECT (case-insensitive), must not end with a semicolon, must not contain a semicolon at all, and must not contain the word LIMIT or OFFSET as a whole word outside of string literals (a simple check that scans the text ignoring single-quoted segments); a violation raises ValueError. The total is computed with SELECT COUNT(*) FROM (<sql>) AS sub using the same params, and the items with the sql followed by LIMIT ? OFFSET ? with per_page and (page - 1) * per_page appended to the params. page and per_page must be ints (bool excluded) of at least 1 (ValueError otherwise); a page beyond the last returns an empty items list with has_next False. Non-str sql raises TypeError. Example: a table with 25 rows queried with 'SELECT id FROM t ORDER BY id', page 3, per_page 10 gives 5 items, total 25, pages 3, has_next False, has_prev True.

## Reference solution (src/solution.py)

```python
import math
import re

_WORD = re.compile(r"\b(LIMIT|OFFSET)\b", re.IGNORECASE)


def _strip_strings(sql: str) -> str:
    out, quoted = [], False
    for ch in sql:
        if ch == "'":
            quoted = not quoted
            continue
        if not quoted:
            out.append(ch)
    return "".join(out)


def _check_sql(sql: str) -> str:
    if not isinstance(sql, str):
        raise TypeError("sql must be a str")
    text = sql.strip()
    if not text.upper().startswith("SELECT"):
        raise ValueError("sql must be a SELECT statement")
    if ";" in text:
        raise ValueError("sql must not contain a semicolon")
    if _WORD.search(_strip_strings(text)):
        raise ValueError("sql must not contain LIMIT or OFFSET")
    return text


def paginate(conn, sql: str, params: tuple = (), page: int = 1, per_page: int = 10) -> dict:
    text = _check_sql(sql)
    for value, name in ((page, "page"), (per_page, "per_page")):
        if isinstance(value, bool) or not isinstance(value, int) or value < 1:
            raise ValueError(f"{name} must be an int >= 1")
    params = tuple(params)
    total = conn.execute(f"SELECT COUNT(*) FROM ({text}) AS sub", params).fetchone()[0]
    pages = max(1, math.ceil(total / per_page))
    cursor = conn.execute(f"{text} LIMIT ? OFFSET ?", params + (per_page, (page - 1) * per_page))
    names = [d[0] for d in cursor.description]
    items = [dict(zip(names, row)) for row in cursor.fetchall()]
    return {"items": items, "page": page, "per_page": per_page, "total": total, "pages": pages,
            "has_next": page < pages, "has_prev": page > 1}
```

## Full test suite (tests/test_solution.py)

```python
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


def test_first_page_defaults():
    result = paginate(make(), "SELECT id, name FROM t ORDER BY id")
    assert result["page"] == 1 and result["per_page"] == 10
    assert result["items"][:2] == [{"id": 1, "name": "n1"}, {"id": 2, "name": "n2"}]
    assert result["has_prev"] is False and result["has_next"] is True


def test_rejected_sql():
    conn = make()
    for bad in ("DELETE FROM t", "SELECT id FROM t;", "SELECT id FROM t LIMIT 5", "SELECT id FROM t offset 1", "SELECT 1; SELECT 2"):
        with pytest.raises(ValueError):
            paginate(conn, bad)
    with pytest.raises(TypeError):
        paginate(conn, None)


def test_params_are_bound_and_total_uses_them():
    result = paginate(make(), "SELECT id FROM t WHERE id > ? ORDER BY id", (20,), page=1, per_page=3)
    assert [r["id"] for r in result["items"]] == [21, 22, 23]
    assert result["total"] == 5 and result["pages"] == 2


def test_empty_result_has_one_page():
    result = paginate(make(0), "SELECT id FROM t")
    assert result == {"items": [], "page": 1, "per_page": 10, "total": 0, "pages": 1, "has_next": False, "has_prev": False}


def test_page_and_per_page_validation():
    conn = make()
    for page, per_page in ((0, 10), (1, 0), (True, 10), (1, 2.5), (-1, 1)):
        with pytest.raises(ValueError):
            paginate(conn, "SELECT id FROM t", page=page, per_page=per_page)


def test_page_beyond_last_is_empty_with_has_prev():
    result = paginate(make(), "SELECT id FROM t ORDER BY id", page=9, per_page=10)
    assert result["items"] == [] and result["has_next"] is False and result["has_prev"] is True
    assert result["pages"] == 3


def test_limit_word_inside_string_literal_is_allowed():
    conn = make(3)
    result = paginate(conn, "SELECT id, 'limit offset' AS label FROM t ORDER BY id", per_page=2)
    assert result["items"][0]["label"] == "limit offset"
    assert result["total"] == 3


def test_exact_multiple_of_per_page():
    result = paginate(make(20), "SELECT id FROM t ORDER BY id", page=2, per_page=10)
    assert result["pages"] == 2 and result["has_next"] is False and len(result["items"]) == 10


def test_lowercase_select_and_surrounding_whitespace():
    result = paginate(make(2), "  select id from t order by id  ", per_page=1)
    assert result["items"] == [{"id": 1}] and result["total"] == 2


def test_items_are_dicts_with_all_selected_columns():
    result = paginate(make(1), "SELECT id, name, id * 2 AS twice FROM t")
    assert result["items"] == [{"id": 1, "name": "n1", "twice": 2}]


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
```
