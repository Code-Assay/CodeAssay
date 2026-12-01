# task223: Soft Delete Repository

## Description

SoftDeleteRepo(conn: sqlite3.Connection, table: str, now: Callable[[], str] | None = None) wraps an existing sqlite3 table that has an integer primary key column named id and a TEXT column named deleted_at, where a live row has deleted_at NULL and a soft-deleted row holds an ISO 8601 timestamp string. now is a zero-argument callable returning the current time as an ISO 8601 string; when it is None the repository uses a fixed clock that always returns '2000-01-01T00:00:00'. delete(row_id: int) -> str sets deleted_at of that row to now() and returns the timestamp it wrote; it raises KeyError when no row has that id or when the row is already soft-deleted. restore(row_id: int) -> None sets deleted_at back to NULL; it raises ValueError when the row is live (deleted_at NULL) and KeyError when no row has that id. purge(older_than_iso: str) -> int hard-deletes every soft-deleted row whose deleted_at is less than or equal to older_than_iso (plain string comparison, which orders the timestamps chronologically only when every timestamp uses the same format, offset, and precision, as the fixed clock and the example do; the repository does not parse or normalize timestamps) and returns the number of rows removed; live rows are never purged. get(row_id: int) -> dict | None returns the row as a dict of column name to value when it exists and is live, and None otherwise. list_all() -> list[dict] returns all live rows ordered by id ascending, and list_deleted() -> list[dict] returns all soft-deleted rows ordered by id ascending. The table name must match ^[A-Za-z_][A-Za-z0-9_]*$, otherwise the constructor raises ValueError; ids and timestamps are always passed as bound parameters. delete, restore, and purge each commit the connection after writing, so no transaction is left open. Example: table notes(id INTEGER PRIMARY KEY, body TEXT, deleted_at TEXT) holds (1, 'a', NULL) and (2, 'b', NULL); repo = SoftDeleteRepo(conn, 'notes', now=lambda: '2024-01-02T00:00:00'); repo.delete(1) returns '2024-01-02T00:00:00'; repo.list_all() returns [{'id': 2, 'body': 'b', 'deleted_at': None}]; repo.list_deleted() returns [{'id': 1, 'body': 'a', 'deleted_at': '2024-01-02T00:00:00'}]; repo.get(1) returns None; repo.purge('2024-01-01T00:00:00') returns 0; repo.purge('2024-01-02T00:00:00') returns 1 and afterwards repo.list_deleted() returns [].

## Reference solution (src/solution.py)

```python
import re
import sqlite3

_IDENT_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")


def _fixed_clock():
    return "2000-01-01T00:00:00"


class SoftDeleteRepo:
    def __init__(self, conn, table, now=None):
        if not isinstance(table, str) or not _IDENT_RE.match(table):
            raise ValueError(f"invalid SQL identifier: {table!r}")
        self._conn = conn
        self._table = '"' + table + '"'
        self._now = now if now is not None else _fixed_clock

    def _row(self, row_id):
        cur = self._conn.execute(f"SELECT * FROM {self._table} WHERE id = ?", (row_id,))
        found = cur.fetchone()
        if found is None:
            return None
        return dict(zip([d[0] for d in cur.description], found))

    def _rows(self, where):
        cur = self._conn.execute(f"SELECT * FROM {self._table} WHERE {where} ORDER BY id ASC")
        names = [d[0] for d in cur.description]
        return [dict(zip(names, r)) for r in cur.fetchall()]

    def delete(self, row_id):
        row = self._row(row_id)
        if row is None or row["deleted_at"] is not None:
            raise KeyError(row_id)
        stamp = self._now()
        self._conn.execute(
            f"UPDATE {self._table} SET deleted_at = ? WHERE id = ?", (stamp, row_id)
        )
        self._conn.commit()
        return stamp

    def restore(self, row_id):
        row = self._row(row_id)
        if row is None:
            raise KeyError(row_id)
        if row["deleted_at"] is None:
            raise ValueError(f"row {row_id} is not deleted")
        self._conn.execute(f"UPDATE {self._table} SET deleted_at = NULL WHERE id = ?", (row_id,))
        self._conn.commit()

    def purge(self, older_than_iso):
        cur = self._conn.execute(
            f"DELETE FROM {self._table} WHERE deleted_at IS NOT NULL AND deleted_at <= ?",
            (older_than_iso,),
        )
        self._conn.commit()
        return cur.rowcount

    def get(self, row_id):
        row = self._row(row_id)
        if row is None or row["deleted_at"] is not None:
            return None
        return row

    def list_all(self):
        return self._rows("deleted_at IS NULL")

    def list_deleted(self):
        return self._rows("deleted_at IS NOT NULL")
```

## Full test suite (tests/test_solution.py)

```python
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
```
