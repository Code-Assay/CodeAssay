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


def test_invalid_migration_lists_raise_value_error():
    conn = sqlite3.connect(":memory:")
    for bad in ([M1, M1], [("", "x")], [("n", 1)], ["n"]):
        with pytest.raises(ValueError):
            MigrationRunner(conn, bad)


def test_new_migration_added_later_is_applied_alone():
    conn = sqlite3.connect(":memory:")
    MigrationRunner(conn, [M1]).apply(1)
    runner = MigrationRunner(conn, [M1, M2])
    assert runner.status() == [("create_a", True), ("create_b", False)]
    assert runner.apply(2) == ["create_b"]


def test_checksum_mismatch_is_raised_before_any_apply():
    conn = sqlite3.connect(":memory:")
    MigrationRunner(conn, [M1]).apply(1)
    runner = MigrationRunner(conn, [("create_a", "CREATE TABLE a (id INTEGER);"), M2])
    with pytest.raises(ChecksumMismatch) as info:
        runner.apply(2)
    assert "create_a" in str(info.value)
    assert "b" not in tables(conn)


def test_checksum_mismatch_is_a_runtime_error():
    assert issubclass(ChecksumMismatch, RuntimeError)


def test_empty_migration_list():
    conn = sqlite3.connect(":memory:")
    runner = MigrationRunner(conn, [])
    assert runner.apply(1) == [] and runner.pending() == [] and runner.status() == []
    assert tables(conn) == ["schema_migrations"]
