import itertools
import sqlite3

import pytest

from src.solution import SoftDeleteRepo


def make_items(rows):
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE items (id INTEGER PRIMARY KEY, title TEXT, deleted_at TEXT)")
    conn.executemany("INSERT INTO items VALUES (?, ?, ?)", list(rows))
    conn.commit()
    return conn


def stored_deleted_at(conn, row_id):
    return conn.execute("SELECT deleted_at FROM items WHERE id = ?", (row_id,)).fetchone()[0]


def test_rule05_delete_of_a_soft_deleted_row_raises_key_error():
    """Rule 5: or when the row is already soft-deleted"""
    conn = make_items([(3, "x", "2023-05-05T10:00:00"), (8, "y", None)])
    repo = SoftDeleteRepo(conn, "items", now=lambda: "2023-06-01T08:00:00")
    with pytest.raises(KeyError):
        repo.delete(3)
    repo.delete(8)
    with pytest.raises(KeyError):
        repo.delete(8)


def test_rule06_restore_sets_deleted_at_back_to_null():
    """Rule 6: restore(row_id: int) -> None sets deleted_at back to NULL"""
    conn = make_items([(4, "d", "2023-03-03T00:00:00"), (9, "e", None)])
    repo = SoftDeleteRepo(conn, "items")
    repo.restore(4)
    assert stored_deleted_at(conn, 4) is None
    assert repo.get(4) == {"id": 4, "title": "d", "deleted_at": None}
    repo.delete(9)
    repo.restore(9)
    assert stored_deleted_at(conn, 9) is None


def test_rule08_restore_of_an_unknown_id_raises_key_error():
    """Rule 8: and KeyError when no row has that id"""
    conn = make_items([(4, "d", "2023-03-03T00:00:00"), (9, "e", None)])
    repo = SoftDeleteRepo(conn, "items")
    with pytest.raises(KeyError):
        repo.restore(5)
    repo.purge("2023-12-31T00:00:00")
    with pytest.raises(KeyError):
        repo.restore(4)
    with pytest.raises(KeyError):
        SoftDeleteRepo(make_items([]), "items").restore(1)


def test_rule18_list_all_is_ordered_by_id():
    """Rule 18: ordered by id ascending"""
    conn = make_items([(30, "c", None), (4, "a", None), (17, "b", None), (11, "gone", "2023-01-01T00:00:00")])
    repo = SoftDeleteRepo(conn, "items")
    assert [row["id"] for row in repo.list_all()] == [4, 17, 30]


def test_rule20_list_deleted_is_ordered_by_id():
    """Rule 20: list_deleted() [...] ordered by id ascending"""
    conn = make_items([(30, "c", None), (4, "a", None), (17, "b", None), (21, "live", None)])
    days = itertools.count(1)
    repo = SoftDeleteRepo(conn, "items", now=lambda: f"2023-02-{next(days):02d}T00:00:00")
    repo.delete(30)
    repo.delete(4)
    repo.delete(17)
    assert [row["id"] for row in repo.list_deleted()] == [4, 17, 30]


def test_rule21_table_name_outside_the_pattern_raises_value_error():
    """Rule 21: The table name must match ^[A-Za-z_][A-Za-z0-9_]*$, otherwise the constructor raises ValueError"""
    conn = make_items([(1, "a", None)])
    for name in ("1items", "my-items", "items x", "", "items.title"):
        with pytest.raises(ValueError):
            SoftDeleteRepo(conn, name)


def test_rule22_each_write_is_committed():
    """Rule 22: delete, restore, and purge each commit the connection after writing, so no transaction is left open"""
    conn = make_items([(12, "p", None), (5, "q", None)])
    repo = SoftDeleteRepo(conn, "items", now=lambda: "2023-06-01T08:00:00")
    repo.delete(12)
    assert conn.in_transaction is False
    conn.rollback()
    assert stored_deleted_at(conn, 12) == "2023-06-01T08:00:00"
    repo.restore(12)
    assert conn.in_transaction is False
    conn.rollback()
    assert stored_deleted_at(conn, 12) is None
    repo.delete(5)
    repo.purge("2023-06-01T08:00:00")
    assert conn.in_transaction is False
    conn.rollback()
    assert conn.execute("SELECT COUNT(*) FROM items WHERE id = 5").fetchone()[0] == 0
