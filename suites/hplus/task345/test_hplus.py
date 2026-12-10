import hashlib
import sqlite3

import pytest

from src.solution import ChecksumMismatch, MigrationRunner


def tables(conn):
    return sorted(r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'"))


def test_rule06_ledger_table_has_the_stated_columns():
    """Rule 6: (name TEXT PRIMARY KEY, checksum TEXT NOT NULL, applied_at INTEGER NOT NULL)"""
    conn = sqlite3.connect(":memory:")
    MigrationRunner(conn, [("mk_t", "CREATE TABLE t (x INTEGER);")]).apply(9)
    info = {row[1]: row for row in conn.execute("PRAGMA table_info(schema_migrations)")}
    assert set(info) == {"name", "checksum", "applied_at"}
    assert info["name"][2].upper() == "TEXT" and info["name"][5] == 1
    assert info["checksum"][2].upper() == "TEXT" and info["checksum"][3] == 1 and info["checksum"][5] == 0
    assert info["applied_at"][2].upper() == "INTEGER" and info["applied_at"][3] == 1 and info["applied_at"][5] == 0


def test_rule08_stored_checksum_is_sha256_hex_of_the_utf8_sql():
    """Rule 8: The checksum of a migration is hashlib.sha256 of the UTF-8 encoded sql, as hex."""
    conn = sqlite3.connect(":memory:")
    migrations = [
        ("mk_plain", "CREATE TABLE plain (id INTEGER);"),
        ("mk_cafe", "CREATE TABLE cafe (label TEXT DEFAULT 'café');"),
    ]
    MigrationRunner(conn, migrations).apply(2)
    stored = dict(conn.execute("SELECT name, checksum FROM schema_migrations"))
    for name, sql in migrations:
        assert stored[name].lower() == hashlib.sha256(sql.encode("utf-8")).hexdigest()


def test_rule10_recorded_migration_removed_from_the_list_is_not_compared():
    """Rule 10: that is still in the list"""
    conn = sqlite3.connect(":memory:")
    first = [("mk_p", "CREATE TABLE p (x);"), ("mk_q", "CREATE TABLE q (x);"), ("mk_r", "CREATE TABLE r (x);")]
    MigrationRunner(conn, first).apply(1)
    runner = MigrationRunner(conn, [first[2], ("mk_s", "CREATE TABLE s (x);")])
    assert runner.apply(2) == ["mk_s"]


def test_rule12_first_mismatch_in_list_order_is_named():
    """Rule 12: the first mismatching migration in list order"""
    alpha = ("alpha_tbl", "CREATE TABLE alpha (x);")
    beta = ("beta_tbl", "CREATE TABLE beta (x);")
    alpha_edited = ("alpha_tbl", "CREATE TABLE alpha (x, y);")
    beta_edited = ("beta_tbl", "CREATE TABLE beta (x, y);")
    for edited, first_name in (([alpha_edited, beta_edited], "alpha_tbl"), ([beta_edited, alpha_edited], "beta_tbl")):
        conn = sqlite3.connect(":memory:")
        MigrationRunner(conn, [alpha, beta]).apply(1)
        runner = MigrationRunner(conn, edited)
        with pytest.raises(ChecksumMismatch) as info:
            runner.apply(2)
        assert first_name in str(info.value)


def test_rule13_no_unrecorded_migration_runs_when_a_later_one_mismatches():
    """Rule 13: before applying anything"""
    conn = sqlite3.connect(":memory:")
    MigrationRunner(conn, [("mk_late", "CREATE TABLE late (x);")]).apply(1)
    runner = MigrationRunner(conn, [("mk_early", "CREATE TABLE early (x);"), ("mk_late", "CREATE TABLE late (x, y);")])
    with pytest.raises(ChecksumMismatch):
        runner.apply(2)
    assert "early" not in tables(conn)


def test_rule16_migration_with_several_statements_runs_as_a_script():
    """Rule 16: runs the migration sql as a script"""
    conn = sqlite3.connect(":memory:")
    sql = "CREATE TABLE colors (name TEXT);\nINSERT INTO colors VALUES ('red');\nINSERT INTO colors VALUES ('blue');"
    assert MigrationRunner(conn, [("seed_colors", sql)]).apply(4) == ["seed_colors"]
    assert sorted(conn.execute("SELECT name FROM colors").fetchall()) == [("blue",), ("red",)]


def test_rule18_applied_migrations_are_committed(tmp_path):
    """Rule 18: and commits"""
    path = str(tmp_path / "ledger.db")
    conn = sqlite3.connect(path)
    other = sqlite3.connect(path)
    try:
        MigrationRunner(conn, [("mk_u", "CREATE TABLE u (x);"), ("mk_v", "CREATE TABLE v (x);")]).apply(3)
        assert {"u", "v"} <= set(tables(other))
    finally:
        other.close()
        conn.close()
    mem = sqlite3.connect(":memory:")
    MigrationRunner(mem, [("mk_w", "CREATE TABLE w (x);")]).apply(3)
    mem.rollback()
    assert "w" in tables(mem)


def test_rule19_failing_migration_leaves_no_table_and_no_row():
    """Rule 19: each one runs inside its own transaction that starts with BEGIN [...] so a failing migration is rolled back completely including any table it created"""
    conn = sqlite3.connect(":memory:")
    good = ("mk_items", "CREATE TABLE items (n INTEGER);")
    bad = ("fill_items", "INSERT INTO items VALUES (7);\nCREATE TABLE extra (x TEXT);\nINSERT INTO missing_tbl VALUES (1);")
    runner = MigrationRunner(conn, [good, bad])
    with pytest.raises(sqlite3.Error):
        runner.apply(8)
    assert "extra" not in tables(conn)
    assert conn.execute("SELECT COUNT(*) FROM items").fetchone()[0] == 0


def test_rule20_sqlite_error_of_a_failing_migration_propagates():
    """Rule 20: the sqlite3 error propagates"""
    scripts = (
        "CREATE TABLE twice (x);\nCREATE TABLE twice (x);",
        "CREAT TABLE oops (x);",
        "CREATE TABLE uq (k INTEGER PRIMARY KEY);\nINSERT INTO uq VALUES (1);\nINSERT INTO uq VALUES (1);",
    )
    for sql in scripts:
        conn = sqlite3.connect(":memory:")
        runner = MigrationRunner(conn, [("broken", sql)])
        with pytest.raises(sqlite3.Error):
            runner.apply(6)


def test_rule21_migrations_before_the_failing_one_stay_applied_and_recorded():
    """Rule 21: and earlier migrations of the same call stay applied and recorded"""
    conn = sqlite3.connect(":memory:")
    one = ("mk_one", "CREATE TABLE one (x);")
    two = ("mk_two", "CREATE TABLE two (x);")
    bad = ("mk_bad", "CREATE TABLE three (x);\nINSERT INTO nowhere VALUES (1);")
    last = ("mk_last", "CREATE TABLE last_one (x);")
    runner = MigrationRunner(conn, [one, two, bad, last])
    with pytest.raises(sqlite3.Error):
        runner.apply(11)
    assert {"one", "two"} <= set(tables(conn))
    assert MigrationRunner(conn, [one, two]).status() == [("mk_one", True), ("mk_two", True)]


def test_rule23_pending_lists_only_unrecorded_names():
    """Rule 23: pending() -> list of unrecorded names"""
    conn = sqlite3.connect(":memory:")
    done = ("mk_done", "CREATE TABLE done (x);")
    MigrationRunner(conn, [done]).apply(1)
    runner = MigrationRunner(conn, [done, ("mk_next", "CREATE TABLE next_t (x);"), ("mk_then", "CREATE TABLE then_t (x);")])
    assert runner.pending() == ["mk_next", "mk_then"]


def test_rule24_pending_keeps_the_order_of_the_list():
    """Rule 24: unrecorded names in list order"""
    conn = sqlite3.connect(":memory:")
    runner = MigrationRunner(conn, [("zeta", "CREATE TABLE z (x);"), ("alpha", "CREATE TABLE a (x);"), ("mid", "CREATE TABLE m (x);")])
    assert runner.pending() == ["zeta", "alpha", "mid"]


def test_rule26_status_keeps_the_order_of_the_list():
    """Rule 26: (name, applied: bool) in list order"""
    conn = sqlite3.connect(":memory:")
    zeta = ("zeta", "CREATE TABLE z (x);")
    MigrationRunner(conn, [zeta]).apply(1)
    runner = MigrationRunner(conn, [zeta, ("alpha", "CREATE TABLE a (x);"), ("mid", "CREATE TABLE m (x);")])
    assert runner.status() == [("zeta", True), ("alpha", False), ("mid", False)]


def test_rule27_applied_at_returns_the_now_of_the_apply_call():
    """Rule 27: applied_at(name) -> int"""
    conn = sqlite3.connect(":memory:")
    first = ("mk_f", "CREATE TABLE f (x);")
    MigrationRunner(conn, [first]).apply(17)
    runner = MigrationRunner(conn, [first, ("mk_g", "CREATE TABLE g (x);")])
    runner.apply(29)
    assert runner.applied_at("mk_f") == 17
    assert runner.applied_at("mk_g") == 29


def test_rule28_applied_at_of_an_unrecorded_name_raises_key_error():
    """Rule 28: or KeyError"""
    conn = sqlite3.connect(":memory:")
    first = ("mk_h", "CREATE TABLE h (x);")
    MigrationRunner(conn, [first]).apply(1)
    runner = MigrationRunner(conn, [first, ("mk_i", "CREATE TABLE i (x);")])
    with pytest.raises(KeyError):
        runner.applied_at("mk_i")
    with pytest.raises(KeyError):
        runner.applied_at("never_listed")
