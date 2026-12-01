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
