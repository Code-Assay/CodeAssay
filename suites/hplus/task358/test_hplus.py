import sqlite3

import pytest

from src.solution import TreeStore


def test_rule01_second_store_on_a_database_that_has_the_tables():
    """Rule 1: creates, if absent, the tables"""
    conn = sqlite3.connect(":memory:")
    first = TreeStore(conn)
    top = first.add("top")
    leaf = first.add("leaf", top)
    second = TreeStore(conn)
    assert second.ancestors(leaf) == ["top"]
    assert second.subtree_size(top) == 2


def test_rule03_nodes_id_is_declared_autoincrement():
    """Rule 3: AUTOINCREMENT"""
    conn = sqlite3.connect(":memory:")
    TreeStore(conn)
    rows = conn.execute("SELECT sql FROM sqlite_master WHERE type = 'table' AND lower(name) = 'nodes'").fetchall()
    assert len(rows) == 1
    assert "AUTOINCREMENT" in rows[0][0].upper()


def test_rule04_nodes_name_rejects_null():
    """Rule 4: name TEXT NOT NULL"""
    conn = sqlite3.connect(":memory:")
    TreeStore(conn)
    with pytest.raises(sqlite3.Error):
        conn.execute("INSERT INTO nodes (name) VALUES (NULL)")


def test_rule06_closure_columns_reject_null():
    """Rule 6: ancestor INTEGER NOT NULL, descendant INTEGER NOT NULL, depth INTEGER NOT NULL"""
    conn = sqlite3.connect(":memory:")
    store = TreeStore(conn)
    one = store.add("one")
    two = store.add("two")
    for row in ((None, one, 3), (one, None, 3), (one, two, None)):
        with pytest.raises(sqlite3.Error):
            conn.execute("INSERT INTO closure (ancestor, descendant, depth) VALUES (?, ?, ?)", row)


def test_rule07_closure_rejects_a_second_row_for_a_pair():
    """Rule 7: PRIMARY KEY(ancestor, descendant)"""
    conn = sqlite3.connect(":memory:")
    store = TreeStore(conn)
    one = store.add("one")
    two = store.add("two", one)
    for row in ((one, one, 5), (one, two, 9)):
        with pytest.raises(sqlite3.Error):
            conn.execute("INSERT INTO closure (ancestor, descendant, depth) VALUES (?, ?, ?)", row)


def test_rule17_ancestors_of_a_root_is_an_empty_list():
    """Rule 17: (empty for a root)"""
    store = TreeStore(sqlite3.connect(":memory:"))
    north = store.add("north")
    south = store.add("south")
    store.add("pole", south)
    assert store.ancestors(north) == []
    assert store.ancestors(south) == []


def test_rule19_descendants_are_sorted_by_name():
    """Rule 19: sorted"""
    store = TreeStore(sqlite3.connect(":memory:"))
    root = store.add("root")
    pear = store.add("pear", root)
    store.add("apple", pear)
    store.add("mango", root)
    store.add("fig", pear)
    assert store.descendants(root) == ["apple", "fig", "mango", "pear"]
    assert store.descendants(pear) == ["apple", "fig"]


def test_rule23_move_under_itself_raises_value_error():
    """Rule 23: it raises ValueError when new_parent_id is id itself"""
    store = TreeStore(sqlite3.connect(":memory:"))
    root = store.add("root")
    leaf = store.add("leaf", root)
    with pytest.raises(ValueError):
        store.move(leaf, leaf)
    with pytest.raises(ValueError):
        store.move(root, root)


def test_rule24_move_under_a_descendant_raises_value_error():
    """Rule 24: or inside its subtree"""
    store = TreeStore(sqlite3.connect(":memory:"))
    top = store.add("top")
    mid = store.add("mid", top)
    low = store.add("low", mid)
    deep = store.add("deep", low)
    with pytest.raises(ValueError):
        store.move(mid, low)
    with pytest.raises(ValueError):
        store.move(top, deep)


def test_rule26_move_cuts_the_whole_subtree_from_the_old_ancestors():
    """Rule 26: to nodes inside it"""
    store = TreeStore(sqlite3.connect(":memory:"))
    old = store.add("old")
    new = store.add("new")
    branch = store.add("branch", old)
    store.add("twig", branch)
    store.add("bud", branch)
    store.move(branch, new)
    assert store.descendants(old) == []
    assert store.subtree_size(old) == 1


def test_rule29_move_links_the_whole_subtree_to_the_new_ancestors():
    """Rule 29: to every subtree node"""
    store = TreeStore(sqlite3.connect(":memory:"))
    left = store.add("left")
    right = store.add("right")
    dock = store.add("dock", right)
    crate = store.add("crate", left)
    nail = store.add("nail", crate)
    bolt = store.add("bolt", crate)
    pin = store.add("pin", bolt)
    store.move(crate, dock)
    assert store.ancestors(pin) == ["right", "dock", "crate", "bolt"]
    assert store.ancestors(nail) == ["right", "dock", "crate"]
    assert store.descendants(right) == ["bolt", "crate", "dock", "nail", "pin"]
    assert store.subtree_size(dock) == 5


def test_rule36_writes_are_committed_when_no_transaction_was_open(tmp_path):
    """Rule 36: add, move, and delete commit when the connection had no open transaction when they were called"""
    path = str(tmp_path / "forest.db")
    conn = sqlite3.connect(path)
    reader = sqlite3.connect(path)
    try:
        store = TreeStore(conn)
        oak = store.add("oak")
        assert reader.execute("SELECT COUNT(*) FROM nodes").fetchall() == [(1,)]
        elm = store.add("elm", oak)
        fir = store.add("fir", elm)
        store.move(fir, oak)
        rows = reader.execute("SELECT depth FROM closure WHERE ancestor = ? AND descendant = ?", (oak, fir)).fetchall()
        assert rows == [(1,)]
        store.delete(elm)
        assert reader.execute("SELECT COUNT(*) FROM nodes").fetchall() == [(2,)]
    finally:
        reader.close()
        conn.close()


def test_rule37_writes_inside_a_caller_transaction_are_not_committed():
    """Rule 37: inside a caller transaction they [...] leave that transaction open"""
    conn = sqlite3.connect(":memory:")
    store = TreeStore(conn)
    base = store.add("base")
    conn.commit()
    conn.execute("BEGIN")
    one = store.add("one", base)
    assert conn.in_transaction
    two = store.add("two", one)
    store.move(two, base)
    assert conn.in_transaction
    store.delete(one)
    assert conn.in_transaction
    conn.rollback()
    assert store.descendants(base) == []


def test_rule38_failed_write_inside_a_caller_transaction_is_undone():
    """Rule 38: a failure undoes [...] their own changes"""
    conn = sqlite3.connect(":memory:")
    store = TreeStore(conn)
    top = store.add("top")
    side = store.add("side")
    mid = store.add("mid", top)
    conn.execute("CREATE TRIGGER stop_links BEFORE INSERT ON closure BEGIN SELECT RAISE(ABORT, 'stop'); END;")
    conn.execute("CREATE TRIGGER stop_nodes BEFORE DELETE ON nodes BEGIN SELECT RAISE(ABORT, 'stop'); END;")
    conn.commit()
    conn.execute("BEGIN")
    try:
        store.add("low", mid)
    except Exception:
        pass
    assert conn.execute("SELECT COUNT(*) FROM nodes").fetchall() == [(3,)]
    try:
        store.move(mid, side)
    except Exception:
        pass
    assert store.ancestors(mid) == ["top"]
    try:
        store.delete(top)
    except Exception:
        pass
    assert store.subtree_size(top) == 2


def test_rule39_failed_write_keeps_earlier_work_of_the_caller_transaction():
    """Rule 39: undoes only their own changes"""
    conn = sqlite3.connect(":memory:")
    store = TreeStore(conn)
    conn.execute("CREATE TABLE audit (note TEXT)")
    home = store.add("home")
    conn.execute("CREATE TRIGGER stop_nodes BEFORE DELETE ON nodes BEGIN SELECT RAISE(ABORT, 'stop'); END;")
    conn.commit()
    conn.execute("BEGIN")
    conn.execute("INSERT INTO audit VALUES ('before')")
    room = store.add("room", home)
    shed = store.add("shed", home)
    try:
        store.delete(room)
    except Exception:
        pass
    assert conn.execute("SELECT note FROM audit").fetchall() == [("before",)]
    assert store.ancestors(shed) == ["home"]


def test_rule40_constructor_commits_its_tables(tmp_path):
    """Rule 40: The constructor creates its tables and commits [...] when the connection had no transaction open"""
    path = str(tmp_path / "fresh.db")
    conn = sqlite3.connect(path)
    reader = sqlite3.connect(path)
    try:
        TreeStore(conn)
        assert reader.execute("SELECT COUNT(*) FROM nodes").fetchall() == [(0,)]
        assert reader.execute("SELECT COUNT(*) FROM closure").fetchall() == [(0,)]
    finally:
        reader.close()
        conn.close()


def test_rule41_constructor_inside_a_caller_transaction_does_not_commit():
    """Rule 41: inside a caller transaction it leaves that transaction open"""
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE audit (note TEXT)")
    conn.commit()
    conn.execute("BEGIN")
    conn.execute("INSERT INTO audit VALUES ('pending')")
    TreeStore(conn)
    assert conn.in_transaction
    conn.rollback()
    assert conn.execute("SELECT COUNT(*) FROM audit").fetchall() == [(0,)]
