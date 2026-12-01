import sqlite3

import pytest

from src.solution import ReplicaReader


def db(tag):
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE t (tag TEXT)")
    conn.execute("INSERT INTO t VALUES (?)", (tag,))
    conn.commit()
    return conn


def test_worked_example():
    reader = ReplicaReader(db("p"), [db("r0"), db("r1")], lambda c: True)
    for _ in range(4):
        reader.query("SELECT tag FROM t")
    assert reader.stats() == {"replica0": 2, "replica1": 2}
    down = ReplicaReader(db("p"), [db("r0"), db("r1")], lambda c: False)
    for _ in range(4):
        assert down.query("SELECT tag FROM t") == [("p",)]
    assert down.stats() == {"primary": 4}


def test_rejected_sql_and_types():
    reader = ReplicaReader(db("p"), [db("r0")], lambda c: True)
    for bad in ("DELETE FROM t", "SELECT 1; SELECT 2", "  update t set tag = 'x'"):
        with pytest.raises(ValueError):
            reader.query(bad)
    with pytest.raises(TypeError):
        reader.query(None)
    with pytest.raises(TypeError):
        ReplicaReader(db("p"), [], "not callable")


def test_no_replicas_means_primary_serves():
    reader = ReplicaReader(db("p"), [], lambda c: True)
    assert reader.query("SELECT tag FROM t") == [("p",)]
    assert reader.stats() == {"primary": 1}


def test_all_replicas_broken_falls_back_to_primary_and_primary_error_propagates():
    reader = ReplicaReader(db("p"), [sqlite3.connect(":memory:")], lambda c: True)
    assert reader.query("SELECT tag FROM t") == [("p",)]
    assert reader.stats() == {"primary": 1}
    empty_primary = ReplicaReader(sqlite3.connect(":memory:"), [], lambda c: True)
    with pytest.raises(sqlite3.Error):
        empty_primary.query("SELECT tag FROM t")


def test_params_are_bound():
    conn = db("p")
    conn.execute("INSERT INTO t VALUES ('q')")
    conn.commit()
    reader = ReplicaReader(conn, [], lambda c: True)
    assert reader.query("SELECT tag FROM t WHERE tag = ?", ("q",)) == [("q",)]


def test_lowercase_select_with_leading_whitespace_is_allowed():
    reader = ReplicaReader(db("p"), [], lambda c: True)
    assert reader.query("   select tag from t") == [("p",)]
