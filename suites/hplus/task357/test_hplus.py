import sqlite3

import pytest

from src.solution import ReplicaReader

SQL = "SELECT name FROM item"


def make_db(name):
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE item (name TEXT)")
    conn.execute("INSERT INTO item VALUES (?)", (name,))
    conn.commit()
    return conn


def test_rule06_order_wraps_around_to_the_replicas_before_the_starting_one():
    """Rule 6: Replicas are tried in round-robin order"""
    a, b = make_db("a"), make_db("b")
    down = []
    reader = ReplicaReader(make_db("p"), [a, b], lambda conn: all(conn is not d for d in down))
    reader.query(SQL)
    down.append(b)
    assert reader.query(SQL) == [("a",)]

    without_table = sqlite3.connect(":memory:")
    reader = ReplicaReader(make_db("p"), [make_db("c"), make_db("d"), without_table], lambda conn: True)
    reader.query(SQL)
    reader.query(SQL)
    assert reader.query(SQL) == [("c",)]


def test_rule08_next_query_starts_after_the_replica_that_served():
    """Rule 8: the replica used by the previous successful replica query"""
    conns = [make_db("a"), make_db("b"), make_db("c"), make_db("d")]
    reader = ReplicaReader(make_db("p"), conns, lambda conn: conn is not conns[0])
    reader.query(SQL)
    assert reader.query(SQL) == [("c",)]

    without_table = sqlite3.connect(":memory:")
    reader = ReplicaReader(make_db("p"), [without_table, make_db("e"), make_db("f")], lambda conn: True)
    reader.query(SQL)
    assert reader.query(SQL) == [("f",)]


def test_rule09_first_call_starts_at_index_zero():
    """Rule 9: (the first call starts at index 0)"""
    reader = ReplicaReader(make_db("p"), [make_db("a"), make_db("b"), make_db("c")], lambda conn: True)
    assert reader.query(SQL) == [("a",)]
    reader = ReplicaReader(make_db("p"), [make_db("x"), make_db("y")], lambda conn: True)
    reader.query(SQL)
    assert reader.stats() == {"replica0": 1}


def test_rule12_failing_replica_is_recorded_with_its_index_and_message():
    """Rule 12: after recording (index, str(error)) in the failures list attribute"""
    without_table = sqlite3.connect(":memory:")
    with pytest.raises(sqlite3.Error) as info:
        without_table.execute(SQL)
    reader = ReplicaReader(make_db("p"), [make_db("a"), without_table, make_db("c")], lambda conn: True)
    reader.query(SQL)
    reader.query(SQL)
    assert reader.failures == [(1, str(info.value))]
