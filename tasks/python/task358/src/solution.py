class TreeStore:
    def __init__(self, conn) -> None:
        self._conn = conn
        conn.execute("CREATE TABLE IF NOT EXISTS nodes (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL)")
        conn.execute("CREATE TABLE IF NOT EXISTS closure (ancestor INTEGER NOT NULL, descendant INTEGER NOT NULL, "
                     "depth INTEGER NOT NULL, PRIMARY KEY(ancestor, descendant))")
        if not conn.in_transaction:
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
