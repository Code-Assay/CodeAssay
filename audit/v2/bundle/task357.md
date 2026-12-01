# task357: Read Replica Fallback

## Description

Implement class ReplicaReader(primary, replicas: list, health: Callable[[object], bool]) where primary and replicas are sqlite3 connections and health(conn) -> bool reports whether a connection may be used. query(sql: str, params: tuple = ()) -> list[tuple] executes a read query: the statement must start with SELECT after stripping, case-insensitive, and contain no semicolon (ValueError otherwise). Replicas are tried in round-robin order starting after the replica used by the previous successful replica query (the first call starts at index 0): a replica whose health returns False is skipped, and a replica whose execute raises sqlite3.Error is skipped after recording (index, str(error)) in the failures list attribute; the first replica that succeeds serves the query, and when every replica fails or is unhealthy the primary serves it; an error from the primary propagates. stats() -> dict with a count of queries served per source keyed 'replica0', 'replica1', ... and 'primary' (only keys with nonzero counts are present). Non-str sql raises TypeError; an empty replicas list means every query goes to the primary. Example: two healthy replicas serve alternating queries, so after four queries stats() == {'replica0': 2, 'replica1': 2}; with health returning False for both, stats() == {'primary': 4}.

## Reference solution (src/solution.py)

```python
import sqlite3


class ReplicaReader:
    def __init__(self, primary, replicas: list, health) -> None:
        if not callable(health):
            raise TypeError("health must be callable")
        self._primary = primary
        self._replicas = list(replicas)
        self._health = health
        self._next = 0
        self._stats: dict = {}
        self.failures: list = []

    @staticmethod
    def _check_sql(sql) -> str:
        if not isinstance(sql, str):
            raise TypeError("sql must be a str")
        text = sql.strip()
        if not text.upper().startswith("SELECT") or ";" in text:
            raise ValueError("only single SELECT statements are allowed")
        return text

    def _count(self, source: str) -> None:
        self._stats[source] = self._stats.get(source, 0) + 1

    def query(self, sql: str, params: tuple = ()) -> list:
        text = self._check_sql(sql)
        params = tuple(params)
        n = len(self._replicas)
        for offset in range(n):
            index = (self._next + offset) % n
            conn = self._replicas[index]
            if not self._health(conn):
                continue
            try:
                rows = conn.execute(text, params).fetchall()
            except sqlite3.Error as exc:
                self.failures.append((index, str(exc)))
                continue
            self._next = (index + 1) % n
            self._count(f"replica{index}")
            return rows
        rows = self._primary.execute(text, params).fetchall()
        self._count("primary")
        return rows

    def stats(self) -> dict:
        return dict(self._stats)
```

## Full test suite (tests/test_solution.py)

```python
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


def test_results_come_from_the_serving_replica_in_order():
    reader = ReplicaReader(db("p"), [db("r0"), db("r1")], lambda c: True)
    assert [reader.query("SELECT tag FROM t")[0][0] for _ in range(3)] == ["r0", "r1", "r0"]


def test_rejected_sql_and_types():
    reader = ReplicaReader(db("p"), [db("r0")], lambda c: True)
    for bad in ("DELETE FROM t", "SELECT 1; SELECT 2", "  update t set tag = 'x'"):
        with pytest.raises(ValueError):
            reader.query(bad)
    with pytest.raises(TypeError):
        reader.query(None)
    with pytest.raises(TypeError):
        ReplicaReader(db("p"), [], "not callable")


def test_unhealthy_replica_is_skipped_without_recording_a_failure():
    r0, r1 = db("r0"), db("r1")
    reader = ReplicaReader(db("p"), [r0, r1], lambda c: c is not r0)
    assert reader.query("SELECT tag FROM t") == [("r1",)]
    assert reader.query("SELECT tag FROM t") == [("r1",)]
    assert reader.stats() == {"replica1": 2} and reader.failures == []


def test_no_replicas_means_primary_serves():
    reader = ReplicaReader(db("p"), [], lambda c: True)
    assert reader.query("SELECT tag FROM t") == [("p",)]
    assert reader.stats() == {"primary": 1}


def test_replica_error_is_recorded_and_next_replica_serves():
    broken = sqlite3.connect(":memory:")
    reader = ReplicaReader(db("p"), [broken, db("r1")], lambda c: True)
    assert reader.query("SELECT tag FROM t") == [("r1",)]
    assert len(reader.failures) == 1 and reader.failures[0][0] == 0
    assert "no such table" in reader.failures[0][1]
    assert reader.stats() == {"replica1": 1}


def test_all_replicas_broken_falls_back_to_primary_and_primary_error_propagates():
    reader = ReplicaReader(db("p"), [sqlite3.connect(":memory:")], lambda c: True)
    assert reader.query("SELECT tag FROM t") == [("p",)]
    assert reader.stats() == {"primary": 1}
    empty_primary = ReplicaReader(sqlite3.connect(":memory:"), [], lambda c: True)
    with pytest.raises(sqlite3.Error):
        empty_primary.query("SELECT tag FROM t")


def test_round_robin_resumes_after_the_last_serving_replica():
    r0, r1, r2 = db("r0"), db("r1"), db("r2")
    healthy = {r0: True, r1: True, r2: True}
    reader = ReplicaReader(db("p"), [r0, r1, r2], lambda c: healthy[c])
    assert reader.query("SELECT tag FROM t")[0][0] == "r0"
    healthy[r1] = False
    assert reader.query("SELECT tag FROM t")[0][0] == "r2"
    assert reader.query("SELECT tag FROM t")[0][0] == "r0"


def test_params_are_bound():
    conn = db("p")
    conn.execute("INSERT INTO t VALUES ('q')")
    conn.commit()
    reader = ReplicaReader(conn, [], lambda c: True)
    assert reader.query("SELECT tag FROM t WHERE tag = ?", ("q",)) == [("q",)]


def test_stats_returns_a_copy():
    reader = ReplicaReader(db("p"), [db("r0")], lambda c: True)
    reader.query("SELECT tag FROM t")
    snapshot = reader.stats()
    snapshot["replica0"] = 99
    assert reader.stats() == {"replica0": 1}


def test_lowercase_select_with_leading_whitespace_is_allowed():
    reader = ReplicaReader(db("p"), [], lambda c: True)
    assert reader.query("   select tag from t") == [("p",)]
```
