import sqlite3

import pytest

from src.solution import RowCache


def make_items(rows=((1, "pen", 5), (2, "ink", 7), (3, "pad", 9), (4, "cap", 2))):
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE items (id INTEGER PRIMARY KEY, label TEXT, qty INTEGER)")
    conn.executemany("INSERT INTO items VALUES (?, ?, ?)", list(rows))
    conn.commit()
    return conn


def test_rule03_changing_the_dict_of_a_miss_does_not_change_a_later_get():
    """Rule 3: a copy of the row [...] so mutating a dict returned by get never changes what a later get returns"""
    c = RowCache(make_items(), "items", 3)
    first = c.get(2)
    first["label"] = "changed"
    del first["qty"]
    assert c.get(2) == {"id": 2, "label": "ink", "qty": 7}


def test_rule09_changing_the_dict_of_a_hit_does_not_change_a_later_get():
    """Rule 9: returns a fresh copy of the cached dict, so mutating a dict returned by get never changes what a later get returns"""
    c = RowCache(make_items(), "items", 3)
    c.get(3)
    hit = c.get(3)
    hit["label"] = "changed"
    hit["extra"] = 1
    assert c.get(3) == {"id": 3, "label": "pad", "qty": 9}


def test_rule13_a_hit_makes_the_row_the_most_recently_used():
    """Rule 13: every get that hits [...] makes that row the most recently used"""
    c = RowCache(make_items(), "items", 3)
    c.get(1)
    c.get(2)
    c.get(3)
    c.get(1)
    c.get(4)
    hits = c.hits
    c.get(1)
    assert c.hits == hits + 1


def test_rule15_update_returns_none():
    """Rule 15: update(row_id: int, changes: dict) -> None"""
    c = RowCache(make_items(), "items", 2)
    assert c.update(1, {"label": "quill"}) is None


def test_rule16_update_sets_all_given_columns():
    """Rule 16: runs an UPDATE that sets the given columns to their values"""
    conn = make_items()
    c = RowCache(conn, "items", 2)
    c.update(2, {"qty": 11, "label": "blue ink"})
    assert conn.execute("SELECT label, qty FROM items WHERE id = 2").fetchone() == ("blue ink", 11)


def test_rule20_update_leaves_the_transaction_of_the_caller_open():
    """Rule 20: inside a caller transaction it leaves that transaction open"""
    conn = make_items()
    c = RowCache(conn, "items", 2)
    conn.execute("BEGIN")
    conn.execute("DELETE FROM items WHERE id = 4")
    c.update(1, {"label": "quill"})
    assert conn.in_transaction
    with pytest.raises(KeyError):
        c.update(77, {"label": "none"})
    assert conn.in_transaction


def test_rule23_update_of_a_missing_row_keeps_earlier_changes_of_the_caller():
    """Rule 23: it never undoes changes the caller made earlier in an open transaction"""
    conn = make_items()
    c = RowCache(conn, "items", 2)
    conn.execute("BEGIN")
    conn.execute("UPDATE items SET qty = 100 WHERE id = 3")
    conn.execute("DELETE FROM items WHERE id = 4")
    with pytest.raises(KeyError):
        c.update(77, {"label": "none"})
    assert conn.execute("SELECT qty FROM items WHERE id = 3").fetchone() == (100,)
    assert conn.execute("SELECT COUNT(*) FROM items WHERE id = 4").fetchone() == (0,)


def test_rule24_invalidate_all_returns_none():
    """Rule 24: invalidate_all() -> None"""
    c = RowCache(make_items(), "items", 2)
    assert c.invalidate_all() is None
    c.get(1)
    c.get(2)
    assert c.invalidate_all() is None


def test_rule25_invalidate_all_empties_the_cache():
    """Rule 25: empties the cache"""
    conn = make_items()
    c = RowCache(conn, "items", 3)
    c.get(1)
    c.get(2)
    conn.execute("UPDATE items SET label = 'new' WHERE id = 1")
    conn.commit()
    c.invalidate_all()
    assert c.get(1) == {"id": 1, "label": "new", "qty": 5}
    assert c.misses == 3


def test_rule27_invalidate_all_keeps_the_counters():
    """Rule 27: and are never reset by invalidation"""
    c = RowCache(make_items(), "items", 1)
    c.get(1)
    c.get(1)
    c.get(2)
    c.invalidate_all()
    assert (c.hits, c.misses, c.evictions) == (1, 2, 1)


def test_rule29_table_name_that_is_no_identifier_raises_value_error():
    """Rule 29: table [...] must match ^[A-Za-z_][A-Za-z0-9_]*$, otherwise ValueError is raised"""
    conn = make_items()
    for name in ("it ems", "9items", "items-x"):
        with pytest.raises(ValueError):
            RowCache(conn, name, 2).get(1)


def test_rule30_key_of_changes_that_is_no_identifier_raises_value_error():
    """Rule 30: every key of changes must match ^[A-Za-z_][A-Za-z0-9_]*$, otherwise ValueError is raised"""
    c = RowCache(make_items(), "items", 2)
    for changes in ({"bad-key": 1}, {"1x": 1}, {"label": "ok", "qty!": 3}):
        with pytest.raises(ValueError):
            c.update(1, changes)


def test_rule31_empty_changes_raises_value_error():
    """Rule 31: an empty changes dict raises ValueError"""
    c = RowCache(make_items(), "items", 2)
    with pytest.raises(ValueError):
        c.update(3, {})
