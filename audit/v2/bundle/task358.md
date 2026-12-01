# task358: Hierarchical Data with Closure Table

## Description

Implement class TreeStore(conn) that creates, if absent, the tables nodes(id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL) and closure(ancestor INTEGER NOT NULL, descendant INTEGER NOT NULL, depth INTEGER NOT NULL, PRIMARY KEY(ancestor, descendant)). add(name: str, parent_id: int | None = None) -> int inserts the node and, in the same transaction, a self row (id, id, 0) plus one closure row (a, id, d + 1) for every closure row (a, parent_id, d); an unknown parent raises KeyError and an empty name raises ValueError. ancestors(id) -> list of names from the root down to the parent (empty for a root). descendants(id) -> sorted names of every node below id. subtree_size(id) -> number of nodes in the subtree including the node itself. move(id, new_parent_id) re-parents the subtree in one transaction: it raises ValueError when new_parent_id is id itself or inside its subtree, deletes the closure rows that link ancestors outside the subtree to nodes inside it, and inserts rows linking every ancestor of the new parent (including the new parent) to every subtree node with depth equal to the sum of the two path lengths plus one. delete(id) -> int removes the node and its whole subtree from both tables and returns the number of nodes removed. Unknown ids raise KeyError in every method. add, move, and delete commit when the connection had no open transaction when they were called; inside a caller transaction they work through a savepoint, leave that transaction open, and a failure undoes only their own changes. Example: a = add('a'); b = add('b', a); c = add('c', b): ancestors(c) == ['a', 'b'], descendants(a) == ['b', 'c'], subtree_size(a) == 3; after move(c, a), ancestors(c) == ['a'] and subtree_size(b) == 1.

## Reference solution (src/solution.py)

```python
class TreeStore:
    def __init__(self, conn) -> None:
        self._conn = conn
        conn.execute("CREATE TABLE IF NOT EXISTS nodes (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL)")
        conn.execute("CREATE TABLE IF NOT EXISTS closure (ancestor INTEGER NOT NULL, descendant INTEGER NOT NULL, "
                     "depth INTEGER NOT NULL, PRIMARY KEY(ancestor, descendant))")
        conn.commit()

    def _exists(self, node_id) -> None:
        if self._conn.execute("SELECT 1 FROM nodes WHERE id = ?", (node_id,)).fetchone() is None:
            raise KeyError(node_id)

    def _write(self, work):
        started = not self._conn.in_transaction
        self._conn.execute("SAVEPOINT tree_write")
        try:
            result = work()
        except Exception:
            self._conn.execute("ROLLBACK TO SAVEPOINT tree_write")
            self._conn.execute("RELEASE SAVEPOINT tree_write")
            if started:
                self._conn.commit()
            raise
        self._conn.execute("RELEASE SAVEPOINT tree_write")
        if started:
            self._conn.commit()
        return result

    def add(self, name: str, parent_id=None) -> int:
        if not isinstance(name, str) or not name:
            raise ValueError("name must be a non-empty str")
        if parent_id is not None:
            self._exists(parent_id)
        def work():
            node_id = self._conn.execute("INSERT INTO nodes (name) VALUES (?)", (name,)).lastrowid
            self._conn.execute("INSERT INTO closure VALUES (?, ?, 0)", (node_id, node_id))
            if parent_id is not None:
                self._conn.execute("INSERT INTO closure SELECT ancestor, ?, depth + 1 FROM closure WHERE descendant = ?",
                                   (node_id, parent_id))
            return node_id

        return self._write(work)

    def ancestors(self, node_id) -> list:
        self._exists(node_id)
        rows = self._conn.execute("SELECT n.name FROM closure c JOIN nodes n ON n.id = c.ancestor "
                                  "WHERE c.descendant = ? AND c.depth > 0 ORDER BY c.depth DESC", (node_id,))
        return [r[0] for r in rows]

    def descendants(self, node_id) -> list:
        self._exists(node_id)
        rows = self._conn.execute("SELECT n.name FROM closure c JOIN nodes n ON n.id = c.descendant "
                                  "WHERE c.ancestor = ? AND c.depth > 0 ORDER BY n.name", (node_id,))
        return [r[0] for r in rows]

    def subtree_size(self, node_id) -> int:
        self._exists(node_id)
        return self._conn.execute("SELECT COUNT(*) FROM closure WHERE ancestor = ?", (node_id,)).fetchone()[0]

    def move(self, node_id, new_parent_id) -> None:
        self._exists(node_id)
        self._exists(new_parent_id)
        inside = self._conn.execute("SELECT 1 FROM closure WHERE ancestor = ? AND descendant = ?",
                                    (node_id, new_parent_id)).fetchone()
        if inside is not None:
            raise ValueError("cannot move a node under itself or its own descendant")
        def work():
            self._conn.execute(
                "DELETE FROM closure WHERE descendant IN (SELECT descendant FROM closure WHERE ancestor = ?) "
                "AND ancestor NOT IN (SELECT descendant FROM closure WHERE ancestor = ?)", (node_id, node_id))
            self._conn.execute(
                "INSERT INTO closure SELECT up.ancestor, down.descendant, up.depth + down.depth + 1 "
                "FROM closure up, closure down WHERE up.descendant = ? AND down.ancestor = ?",
                (new_parent_id, node_id))

        self._write(work)

    def delete(self, node_id) -> int:
        self._exists(node_id)
        def work():
            ids = [r[0] for r in self._conn.execute("SELECT descendant FROM closure WHERE ancestor = ?", (node_id,))]
            marks = ", ".join("?" for _ in ids)
            self._conn.execute(f"DELETE FROM closure WHERE descendant IN ({marks})", ids)
            self._conn.execute(f"DELETE FROM nodes WHERE id IN ({marks})", ids)
            return len(ids)

        return self._write(work)
```

## Full test suite (tests/test_solution.py)

```python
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
```
