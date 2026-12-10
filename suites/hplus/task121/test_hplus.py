import sqlite3

import pytest
from src.solution import paginate


def _make_events(tmp_path, n):
    db = str(tmp_path / "events.sqlite")
    with sqlite3.connect(db) as conn:
        conn.execute("CREATE TABLE events (code TEXT, amount INTEGER)")
        conn.executemany(
            "INSERT INTO events VALUES (?, ?)",
            [(f"e{i}", 10 * i) for i in range(1, n + 1)],
        )
    return db


def test_rule05_page_past_the_end_is_an_empty_list(tmp_path):
    """Rule 5: (empty list when the page is past the end)"""
    db = _make_events(tmp_path, 4)
    assert paginate(db, "events", 2, 4) == []
    assert paginate(db, "events", 3, 2) == []
    assert paginate(db, "events", 50, 1) == []


def test_rule07_page_below_one_raises_value_error(tmp_path):
    """Rule 7: or page [...] < 1"""
    db = _make_events(tmp_path, 4)
    for page in (-1, -5):
        with pytest.raises(ValueError):
            paginate(db, "events", page, 3)
    with pytest.raises(ValueError):
        paginate(db, "events", 0, 1)
