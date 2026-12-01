import sqlite3

_SCHEMA = (
    "CREATE TABLE IF NOT EXISTS items (id INTEGER PRIMARY KEY, name TEXT UNIQUE);"
    "CREATE TABLE IF NOT EXISTS tags (id INTEGER PRIMARY KEY, name TEXT UNIQUE);"
    "CREATE TABLE IF NOT EXISTS item_tags (item_id INTEGER, tag_id INTEGER, "
    "PRIMARY KEY (item_id, tag_id));"
)
_LINK_SQL = "INSERT OR IGNORE INTO item_tags VALUES (?, (SELECT id FROM tags WHERE name = ?))"
_UNLINK_SQL = "DELETE FROM item_tags WHERE item_id = ? AND tag_id = (SELECT id FROM tags WHERE name = ?)"
_MATCH_SQL = (
    "SELECT i.name FROM items i JOIN item_tags it ON it.item_id = i.id "
    "JOIN tags t ON t.id = it.tag_id WHERE t.name IN ({}) "
    "GROUP BY i.id HAVING COUNT(DISTINCT t.id) >= ? ORDER BY i.name"
)
_COUNT_SQL = (
    "SELECT t.name, COUNT(it.item_id) FROM tags t JOIN item_tags it ON it.tag_id = t.id "
    "GROUP BY t.id ORDER BY t.name"
)


def _check_name(name):
    if not isinstance(name, str) or name == "":
        raise ValueError("name must be a non-empty string")


class TagStore:
    def __init__(self, conn):
        self._conn = conn
        conn.executescript(_SCHEMA)
        conn.commit()

    def _item_id(self, item_name, tag_name):
        _check_name(item_name)
        _check_name(tag_name)
        row = self._conn.execute("SELECT id FROM items WHERE name = ?", (item_name,)).fetchone()
        if row is None:
            raise KeyError(item_name)
        return row[0]

    def add_item(self, name):
        _check_name(name)
        try:
            cur = self._conn.execute("INSERT INTO items (name) VALUES (?)", (name,))
        except sqlite3.IntegrityError:
            raise ValueError(f"item already exists: {name!r}") from None
        self._conn.commit()
        return cur.lastrowid

    def tag(self, item_name, tag_name):
        item_id = self._item_id(item_name, tag_name)
        self._conn.execute("INSERT OR IGNORE INTO tags (name) VALUES (?)", (tag_name,))
        self._conn.execute(_LINK_SQL, (item_id, tag_name))
        self._conn.commit()

    def untag(self, item_name, tag_name):
        item_id = self._item_id(item_name, tag_name)
        cur = self._conn.execute(_UNLINK_SQL, (item_id, tag_name))
        self._conn.commit()
        return cur.rowcount > 0

    def _matching(self, tags, minimum):
        sql = _MATCH_SQL.format(", ".join("?" for _ in tags))
        return [r[0] for r in self._conn.execute(sql, list(tags) + [minimum])]

    def items_with_all(self, tags):
        tags = list(dict.fromkeys(tags))
        if not tags:
            return [r[0] for r in self._conn.execute("SELECT name FROM items ORDER BY name")]
        return self._matching(tags, len(tags))

    def items_with_any(self, tags):
        tags = list(dict.fromkeys(tags))
        return self._matching(tags, 1) if tags else []

    def tag_counts(self):
        return {name: count for name, count in self._conn.execute(_COUNT_SQL)}
