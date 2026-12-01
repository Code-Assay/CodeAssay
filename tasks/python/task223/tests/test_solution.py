import sqlite3

import pytest

from src.solution import SoftDeleteRepo

T1 = "2024-01-01T00:00:00"
T2 = "2024-01-02T00:00:00"


def make_conn(rows=((1, "a", None), (2, "b", None))):
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE notes (id INTEGER PRIMARY KEY, body TEXT, deleted_at TEXT)")
    conn.executemany("INSERT INTO notes VALUES (?, ?, ?)", list(rows))
    conn.commit()
    return conn


def test_worked_example():
    conn = make_conn()
    repo = SoftDeleteRepo(conn, "notes", now=lambda: T2)
    assert repo.delete(1) == T2
    assert repo.list_all() == [{"id": 2, "body": "b", "deleted_at": None}]
    assert repo.list_deleted() == [{"id": 1, "body": "a", "deleted_at": T2}]
    assert repo.get(1) is None
    assert repo.purge(T1) == 0
    assert repo.purge(T2) == 1
    assert repo.list_deleted() == []


def test_restore_makes_row_live_again():
    conn = make_conn()
    repo = SoftDeleteRepo(conn, "notes", now=lambda: T1)
    repo.delete(2)
    assert repo.get(2) is None
    repo.restore(2)
    assert repo.get(2) == {"id": 2, "body": "b", "deleted_at": None}
    assert [r["id"] for r in repo.list_all()] == [1, 2]
    assert repo.list_deleted() == []


def test_empty_table_lists_and_purge():
    conn = make_conn(rows=())
    repo = SoftDeleteRepo(conn, "notes")
    assert repo.list_all() == []
    assert repo.list_deleted() == []
    assert repo.purge("2999-01-01T00:00:00") == 0
    assert repo.get(1) is None


def test_purge_boundary_is_inclusive():
    conn = make_conn(rows=((1, "a", None), (2, "b", None), (3, "c", None)))
    stamps = iter(["2024-01-01T00:00:00", "2024-01-01T00:00:01", "2024-01-01T00:00:02"])
    repo = SoftDeleteRepo(conn, "notes", now=lambda: next(stamps))
    repo.delete(1)
    repo.delete(2)
    repo.delete(3)
    assert repo.purge("2024-01-01T00:00:01") == 2
    assert [r["id"] for r in repo.list_deleted()] == [3]


def test_delete_missing_id_raises_key_error():
    conn = make_conn()
    repo = SoftDeleteRepo(conn, "notes")
    with pytest.raises(KeyError):
        repo.delete(99)
    assert len(repo.list_all()) == 2


def test_delete_already_deleted_raises_key_error():
    conn = make_conn()
    repo = SoftDeleteRepo(conn, "notes", now=lambda: T1)
    repo.delete(1)
    with pytest.raises(KeyError):
        repo.delete(1)
    assert repo.list_deleted()[0]["deleted_at"] == T1


def test_restore_live_row_raises_value_error():
    conn = make_conn()
    repo = SoftDeleteRepo(conn, "notes")
    with pytest.raises(ValueError):
        repo.restore(1)
    assert repo.get(1) == {"id": 1, "body": "a", "deleted_at": None}


def test_injection_in_table_name_raises():
    conn = make_conn()
    with pytest.raises(ValueError):
        SoftDeleteRepo(conn, "notes; DROP TABLE notes")
    with pytest.raises(ValueError):
        SoftDeleteRepo(conn, 'notes" WHERE 1=1 --')
    assert conn.execute("SELECT COUNT(*) FROM notes").fetchone()[0] == 2


def test_default_clock_is_fixed():
    conn = make_conn()
    repo = SoftDeleteRepo(conn, "notes")
    assert repo.delete(1) == "2000-01-01T00:00:00"
    assert repo.list_deleted() == [{"id": 1, "body": "a", "deleted_at": "2000-01-01T00:00:00"}]


def test_get_returns_none_for_deleted_and_row_for_live():
    conn = make_conn()
    repo = SoftDeleteRepo(conn, "notes", now=lambda: T1)
    assert repo.get(1) == {"id": 1, "body": "a", "deleted_at": None}
    repo.delete(1)
    assert repo.get(1) is None
    assert repo.get(2) == {"id": 2, "body": "b", "deleted_at": None}


def test_purge_never_touches_live_rows():
    conn = make_conn()
    repo = SoftDeleteRepo(conn, "notes", now=lambda: T1)
    repo.delete(1)
    assert repo.purge("2999-12-31T23:59:59") == 1
    assert repo.list_all() == [{"id": 2, "body": "b", "deleted_at": None}]
    assert conn.execute("SELECT COUNT(*) FROM notes").fetchone()[0] == 1


def test_restore_missing_id_raises_key_error():
    conn = make_conn()
    repo = SoftDeleteRepo(conn, "notes")
    with pytest.raises(KeyError):
        repo.restore(42)


def test_purge_compares_timestamps_as_plain_strings():
    conn = make_conn(rows=((1, "a", None), (2, "b", None)))
    stamps = iter(["2024-01-01T00:00:00.000", "2024-01-01T00:00:00"])
    repo = SoftDeleteRepo(conn, "notes", now=lambda: next(stamps))
    repo.delete(1)
    repo.delete(2)
    assert repo.purge("2024-01-01T00:00:00") == 1
    assert [r["id"] for r in repo.list_deleted()] == [1]


def test_writes_are_committed_and_leave_no_open_transaction():
    conn = make_conn()
    repo = SoftDeleteRepo(conn, "notes", now=lambda: T1)
    repo.delete(1)
    assert conn.in_transaction is False
    repo.restore(1)
    assert conn.in_transaction is False
    repo.delete(2)
    repo.purge(T1)
    assert conn.in_transaction is False
    assert conn.execute("SELECT COUNT(*) FROM notes").fetchone()[0] == 1
