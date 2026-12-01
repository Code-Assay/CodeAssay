# task345: Migration Ledger with Checksums

## Description

Implement class ChecksumMismatch(RuntimeError) and class MigrationRunner(conn, migrations: list[tuple[str, str]]) where each migration is a (name, sql) pair; duplicate names, empty names, or non-str entries raise ValueError at construction. The runner creates the table schema_migrations(name TEXT PRIMARY KEY, checksum TEXT NOT NULL, applied_at INTEGER NOT NULL) if it does not exist. The checksum of a migration is hashlib.sha256 of the UTF-8 encoded sql, as hex. apply(now: int) -> list[str] first compares every already recorded migration that is still in the list against its current sql and raises ChecksumMismatch naming the first mismatching migration in list order before applying anything; then it applies, in list order, every migration whose name is not recorded: each one runs inside its own transaction that starts with BEGIN, runs the migration sql as a script, inserts the ledger row, and commits (note that sqlite3.Connection.executescript commits any pending transaction before running, so the BEGIN has to be the first statement of the script), so a failing migration is rolled back completely including any table it created, the sqlite3 error propagates, and earlier migrations of the same call stay applied and recorded. It returns the names applied in this call. pending() -> list of unrecorded names in list order; status() -> list of (name, applied: bool) in list order; applied_at(name) -> int or KeyError. Example: two migrations creating tables a and b are applied at now=5 returning ['create_a', 'create_b']; a second apply returns []; after the sql of create_a is edited in a new runner over the same connection, apply raises ChecksumMismatch.

## Reference solution (src/solution.py)

```python
import hashlib


class ChecksumMismatch(RuntimeError):
    """A recorded migration's sql no longer matches its stored checksum."""


def _checksum(sql: str) -> str:
    return hashlib.sha256(sql.encode("utf-8")).hexdigest()


class MigrationRunner:
    def __init__(self, conn, migrations: list) -> None:
        seen = set()
        for item in migrations:
            if (not isinstance(item, tuple) or len(item) != 2 or not isinstance(item[0], str)
                    or not isinstance(item[1], str) or not item[0]):
                raise ValueError("each migration must be a (name, sql) pair of non-empty str")
            if item[0] in seen:
                raise ValueError(f"duplicate migration name {item[0]!r}")
            seen.add(item[0])
        self._conn = conn
        self._migrations = list(migrations)
        conn.execute("CREATE TABLE IF NOT EXISTS schema_migrations "
                     "(name TEXT PRIMARY KEY, checksum TEXT NOT NULL, applied_at INTEGER NOT NULL)")
        conn.commit()

    def _recorded(self) -> dict:
        rows = self._conn.execute("SELECT name, checksum, applied_at FROM schema_migrations").fetchall()
        return {name: (checksum, applied_at) for name, checksum, applied_at in rows}

    def apply(self, now: int) -> list:
        recorded = self._recorded()
        for name, sql in self._migrations:
            if name in recorded and recorded[name][0] != _checksum(sql):
                raise ChecksumMismatch(name)
        applied = []
        for name, sql in self._migrations:
            if name in recorded:
                continue
            try:
                # executescript commits any open transaction first, so the BEGIN
                # must be part of the script itself; the ledger insert then joins
                # that open transaction and commit() closes it.
                self._conn.executescript("BEGIN;\n" + sql)
                self._conn.execute("INSERT INTO schema_migrations VALUES (?, ?, ?)", (name, _checksum(sql), now))
                self._conn.commit()
            except Exception:
                self._conn.rollback()
                raise
            applied.append(name)
        return applied

    def pending(self) -> list:
        recorded = self._recorded()
        return [name for name, _ in self._migrations if name not in recorded]

    def status(self) -> list:
        recorded = self._recorded()
        return [(name, name in recorded) for name, _ in self._migrations]

    def applied_at(self, name: str) -> int:
        recorded = self._recorded()
        if name not in recorded:
            raise KeyError(name)
        return recorded[name][1]
```

## Full test suite (tests/test_solution.py)

```python
import sqlite3

import pytest

from src.solution import ChecksumMismatch, MigrationRunner

M1 = ("create_a", "CREATE TABLE a (id INTEGER PRIMARY KEY);")
M2 = ("create_b", "CREATE TABLE b (id INTEGER PRIMARY KEY);")


def tables(conn):
    return sorted(r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'"))


def test_worked_example():
    conn = sqlite3.connect(":memory:")
    runner = MigrationRunner(conn, [M1, M2])
    assert runner.apply(5) == ["create_a", "create_b"]
    assert runner.apply(6) == []
    edited = MigrationRunner(conn, [("create_a", "CREATE TABLE a (id INTEGER PRIMARY KEY, x TEXT);"), M2])
    with pytest.raises(ChecksumMismatch):
        edited.apply(7)


def test_ledger_rows_and_applied_at():
    conn = sqlite3.connect(":memory:")
    runner = MigrationRunner(conn, [M1])
    runner.apply(42)
    assert runner.applied_at("create_a") == 42
    assert tables(conn) == ["a", "schema_migrations"]


def test_invalid_migration_lists_raise_value_error():
    conn = sqlite3.connect(":memory:")
    for bad in ([M1, M1], [("", "x")], [("n", 1)], ["n"]):
        with pytest.raises(ValueError):
            MigrationRunner(conn, bad)


def test_pending_and_status():
    conn = sqlite3.connect(":memory:")
    runner = MigrationRunner(conn, [M1, M2])
    assert runner.pending() == ["create_a", "create_b"]
    runner.apply(1)
    assert runner.pending() == []
    assert runner.status() == [("create_a", True), ("create_b", True)]


def test_new_migration_added_later_is_applied_alone():
    conn = sqlite3.connect(":memory:")
    MigrationRunner(conn, [M1]).apply(1)
    runner = MigrationRunner(conn, [M1, M2])
    assert runner.status() == [("create_a", True), ("create_b", False)]
    assert runner.apply(2) == ["create_b"]


def test_failing_migration_is_rolled_back_and_earlier_ones_stay(tmp_path):
    conn = sqlite3.connect(str(tmp_path / "m.db"))
    bad = ("bad", "CREATE TABLE c (id INTEGER); INSERT INTO nope VALUES (1);")
    runner = MigrationRunner(conn, [M1, bad, M2])
    with pytest.raises(sqlite3.Error):
        runner.apply(3)
    other = sqlite3.connect(str(tmp_path / "m.db"))
    assert tables(other) == ["a", "schema_migrations"]
    assert runner.status() == [("create_a", True), ("bad", False), ("create_b", False)]


def test_checksum_mismatch_is_raised_before_any_apply():
    conn = sqlite3.connect(":memory:")
    MigrationRunner(conn, [M1]).apply(1)
    runner = MigrationRunner(conn, [("create_a", "CREATE TABLE a (id INTEGER);"), M2])
    with pytest.raises(ChecksumMismatch) as info:
        runner.apply(2)
    assert "create_a" in str(info.value)
    assert "b" not in tables(conn)


def test_applied_at_unknown_raises_key_error():
    conn = sqlite3.connect(":memory:")
    runner = MigrationRunner(conn, [M1])
    with pytest.raises(KeyError):
        runner.applied_at("create_a")


def test_checksum_mismatch_is_a_runtime_error():
    assert issubclass(ChecksumMismatch, RuntimeError)


def test_migration_removed_from_list_is_ignored_by_status():
    conn = sqlite3.connect(":memory:")
    MigrationRunner(conn, [M1, M2]).apply(1)
    runner = MigrationRunner(conn, [M2])
    assert runner.status() == [("create_b", True)]
    assert runner.apply(2) == []


def test_empty_migration_list():
    conn = sqlite3.connect(":memory:")
    runner = MigrationRunner(conn, [])
    assert runner.apply(1) == [] and runner.pending() == [] and runner.status() == []
    assert tables(conn) == ["schema_migrations"]


def test_migration_shape_is_checked_strictly():
    conn = sqlite3.connect(":memory:")
    for bad in ([(1, "CREATE TABLE a (x)")], [["a", "CREATE TABLE a (x)"]], [("a", "CREATE TABLE a (x)", "extra")]):
        with pytest.raises(ValueError):
            MigrationRunner(conn, bad)
```
