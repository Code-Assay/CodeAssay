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


def test_root_has_no_ancestors_and_leaf_no_descendants():
    t, a, b, c = tree()
    assert t.ancestors(a) == []
    assert t.descendants(c) == []
    assert t.subtree_size(c) == 1


def test_unknown_ids_raise_key_error():
    t, a, b, c = tree()
    for call in (lambda: t.ancestors(99), lambda: t.descendants(99), lambda: t.subtree_size(99),
                 lambda: t.move(99, a), lambda: t.move(c, 99), lambda: t.delete(99), lambda: t.add("x", 99)):
        with pytest.raises(KeyError):
            call()


def test_move_deeper_subtree_keeps_internal_structure():
    t = TreeStore(sqlite3.connect(":memory:"))
    root = t.add("root")
    x = t.add("x", root)
    y = t.add("y", x)
    z = t.add("z", y)
    other = t.add("other", root)
    t.move(x, other)
    assert t.ancestors(z) == ["root", "other", "x", "y"]
    assert t.descendants(other) == ["x", "y", "z"]
    assert t.subtree_size(root) == 5


def test_delete_removes_subtree_and_returns_count():
    t, a, b, c = tree()
    assert t.delete(b) == 2
    assert t.descendants(a) == []
    assert t.subtree_size(a) == 1
    with pytest.raises(KeyError):
        t.ancestors(c)


def test_move_under_itself_or_descendant_raises_value_error_without_change():
    t, a, b, c = tree()
    with pytest.raises(ValueError):
        t.move(a, c)
    with pytest.raises(ValueError):
        t.move(b, b)
    assert t.ancestors(c) == ["a", "b"]


def test_empty_name_raises_value_error():
    t = TreeStore(sqlite3.connect(":memory:"))
    with pytest.raises(ValueError):
        t.add("")
    with pytest.raises(ValueError):
        t.add(None)


def test_closure_rows_have_correct_depths():
    conn = sqlite3.connect(":memory:")
    t = TreeStore(conn)
    a = t.add("a")
    b = t.add("b", a)
    c = t.add("c", b)
    rows = sorted(conn.execute("SELECT ancestor, descendant, depth FROM closure").fetchall())
    assert rows == [(a, a, 0), (a, b, 1), (a, c, 2), (b, b, 0), (b, c, 1), (c, c, 0)]


def test_multiple_roots_are_independent():
    t = TreeStore(sqlite3.connect(":memory:"))
    r1 = t.add("r1")
    r2 = t.add("r2")
    child = t.add("child", r1)
    assert t.descendants(r2) == []
    t.move(child, r2)
    assert t.descendants(r1) == [] and t.descendants(r2) == ["child"]


def test_delete_root_clears_everything():
    conn = sqlite3.connect(":memory:")
    t = TreeStore(conn)
    a = t.add("a")
    t.add("b", a)
    assert t.delete(a) == 2
    assert conn.execute("SELECT COUNT(*) FROM nodes").fetchone()[0] == 0
    assert conn.execute("SELECT COUNT(*) FROM closure").fetchone()[0] == 0


def test_move_to_current_parent_is_a_no_op():
    t, a, b, c = tree()
    t.move(c, b)
    assert t.ancestors(c) == ["a", "b"] and t.subtree_size(a) == 3


def test_writes_visible_to_other_connections(tmp_path):
    path = str(tmp_path / "tree.db")
    t = TreeStore(sqlite3.connect(path))
    a = t.add("a")
    t.add("b", a)
    other = sqlite3.connect(path)
    assert other.execute("SELECT COUNT(*) FROM closure").fetchone()[0] == 3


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


def test_writes_inside_a_caller_transaction_keep_earlier_uncommitted_work():
    conn = sqlite3.connect(":memory:")
    t = TreeStore(conn)
    a = t.add("a")
    conn.execute("CREATE TRIGGER block_move BEFORE DELETE ON closure BEGIN SELECT RAISE(ABORT, 'no'); END;")
    conn.commit()
    b = t.add("b", a)
    conn.execute("INSERT INTO nodes (name) VALUES ('side')")
    assert conn.in_transaction
    c = t.add("c", b)
    assert conn.in_transaction
    with pytest.raises(sqlite3.Error):
        t.move(c, a)
    assert conn.in_transaction
    assert t.ancestors(c) == ["a", "b"]
    assert conn.execute("SELECT COUNT(*) FROM nodes WHERE name = 'side'").fetchone()[0] == 1
    conn.commit()
    assert t.subtree_size(a) == 3
