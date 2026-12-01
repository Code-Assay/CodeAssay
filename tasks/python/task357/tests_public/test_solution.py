import sqlite3

import pytest

from src.solution import ReplicaReader


def db(tag):
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE t (tag TEXT)")
    conn.execute("INSERT INTO t VALUES (?)", (tag,))
    conn.commit()
    return conn


def test_results_come_from_the_serving_replica_in_order():
    reader = ReplicaReader(db("p"), [db("r0"), db("r1")], lambda c: True)
    assert [reader.query("SELECT tag FROM t")[0][0] for _ in range(3)] == ["r0", "r1", "r0"]


def test_unhealthy_replica_is_skipped_without_recording_a_failure():
    r0, r1 = db("r0"), db("r1")
    reader = ReplicaReader(db("p"), [r0, r1], lambda c: c is not r0)
    assert reader.query("SELECT tag FROM t") == [("r1",)]
    assert reader.query("SELECT tag FROM t") == [("r1",)]
    assert reader.stats() == {"replica1": 2} and reader.failures == []


def test_replica_error_is_recorded_and_next_replica_serves():
    broken = sqlite3.connect(":memory:")
    reader = ReplicaReader(db("p"), [broken, db("r1")], lambda c: True)
    assert reader.query("SELECT tag FROM t") == [("r1",)]
    assert len(reader.failures) == 1 and reader.failures[0][0] == 0
    assert "no such table" in reader.failures[0][1]
    assert reader.stats() == {"replica1": 1}


def test_round_robin_resumes_after_the_last_serving_replica():
    r0, r1, r2 = db("r0"), db("r1"), db("r2")
    healthy = {r0: True, r1: True, r2: True}
    reader = ReplicaReader(db("p"), [r0, r1, r2], lambda c: healthy[c])
    assert reader.query("SELECT tag FROM t")[0][0] == "r0"
    healthy[r1] = False
    assert reader.query("SELECT tag FROM t")[0][0] == "r2"
    assert reader.query("SELECT tag FROM t")[0][0] == "r0"


def test_stats_returns_a_copy():
    reader = ReplicaReader(db("p"), [db("r0")], lambda c: True)
    reader.query("SELECT tag FROM t")
    snapshot = reader.stats()
    snapshot["replica0"] = 99
    assert reader.stats() == {"replica0": 1}
