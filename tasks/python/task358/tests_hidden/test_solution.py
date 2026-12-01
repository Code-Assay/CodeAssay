import sqlite3

import pytest

from src.solution import TreeStore


def tree():
    t = TreeStore(sqlite3.connect(":memory:"))
    a = t.add("a")
    b = t.add("b", a)
    c = t.add("c", b)
    return t, a, b, c


def test_worked_example():
    t, a, b, c = tree()
    assert t.ancestors(c) == ["a", "b"]
    assert t.descendants(a) == ["b", "c"]
    assert t.subtree_size(a) == 3
    t.move(c, a)
    assert t.ancestors(c) == ["a"]
    assert t.subtree_size(b) == 1


def test_unknown_ids_raise_key_error():
    t, a, b, c = tree()
    for call in (lambda: t.ancestors(99), lambda: t.descendants(99), lambda: t.subtree_size(99),
                 lambda: t.move(99, a), lambda: t.move(c, 99), lambda: t.delete(99), lambda: t.add("x", 99)):
        with pytest.raises(KeyError):
            call()


def test_delete_removes_subtree_and_returns_count():
    t, a, b, c = tree()
    assert t.delete(b) == 2
    assert t.descendants(a) == []
    assert t.subtree_size(a) == 1
    with pytest.raises(KeyError):
        t.ancestors(c)


def test_empty_name_raises_value_error():
    t = TreeStore(sqlite3.connect(":memory:"))
    with pytest.raises(ValueError):
        t.add("")
    with pytest.raises(ValueError):
        t.add(None)


def test_multiple_roots_are_independent():
    t = TreeStore(sqlite3.connect(":memory:"))
    r1 = t.add("r1")
    r2 = t.add("r2")
    child = t.add("child", r1)
    assert t.descendants(r2) == []
    t.move(child, r2)
    assert t.descendants(r1) == [] and t.descendants(r2) == ["child"]


def test_move_to_current_parent_is_a_no_op():
    t, a, b, c = tree()
    t.move(c, b)
    assert t.ancestors(c) == ["a", "b"] and t.subtree_size(a) == 3


def test_failed_writes_are_rolled_back():
    conn = sqlite3.connect(":memory:")
    t = TreeStore(conn)
    a = t.add("a")
    b = t.add("b", a)
    conn.execute("CREATE TRIGGER block_closure BEFORE INSERT ON closure BEGIN SELECT RAISE(ABORT, 'no'); END;")
    conn.execute("CREATE TRIGGER block_nodes BEFORE DELETE ON nodes BEGIN SELECT RAISE(ABORT, 'no'); END;")
    conn.commit()
    with pytest.raises(sqlite3.Error):
        t.add("c", b)
    assert conn.execute("SELECT COUNT(*) FROM nodes").fetchone()[0] == 2
    other = None
    with pytest.raises(sqlite3.Error):
        t.move(b, a)
    assert t.ancestors(b) == ["a"]
    with pytest.raises(sqlite3.Error):
        t.delete(b)
    assert t.subtree_size(a) == 2
