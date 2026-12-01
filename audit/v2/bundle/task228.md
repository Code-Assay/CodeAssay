# task228: Many-to-Many Tag Store

## Description

TagStore(conn: sqlite3.Connection) creates, if they do not exist, the tables items(id INTEGER PRIMARY KEY, name TEXT UNIQUE), tags(id INTEGER PRIMARY KEY, name TEXT UNIQUE), and item_tags(item_id INTEGER, tag_id INTEGER, PRIMARY KEY(item_id, tag_id)), and commits after every write. add_item(name: str) -> int inserts an item and returns its id; a name that already exists raises ValueError. tag(item_name: str, tag_name: str) -> None links the item to the tag, creating the tag row when it does not exist yet; linking an already linked pair is allowed and changes nothing. untag(item_name: str, tag_name: str) -> bool removes the link and returns True when a link existed and False otherwise, including when the tag name does not exist. tag and untag raise KeyError when no item has item_name. items_with_all(tags: list[str]) -> list[str] returns the names, sorted ascending, of items linked to every listed tag; an empty list returns all item names. items_with_any(tags: list[str]) -> list[str] returns the names, sorted ascending, of items linked to at least one listed tag; an empty list returns []. tag_counts() -> dict[str, int] maps each tag name to the number of items linked to it and leaves out tags with zero items. An empty string given as an item name or tag name to add_item, tag, or untag raises ValueError. All names are bound parameters. Example: ts = TagStore(conn); ts.add_item('pen') returns 1; ts.add_item('cup') returns 2; ts.tag('pen', 'red'); ts.tag('pen', 'office'); ts.tag('cup', 'red'); ts.tag('cup', 'red') again changes nothing; ts.items_with_all(['red']) returns ['cup', 'pen']; ts.items_with_all(['red', 'office']) returns ['pen']; ts.items_with_any(['office', 'none']) returns ['pen']; ts.tag_counts() returns {'office': 1, 'red': 2}; ts.untag('cup', 'red') returns True; ts.untag('cup', 'red') returns False; ts.tag_counts() returns {'office': 1, 'red': 1}.

## Reference solution (src/solution.py)

```python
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
```

## Full test suite (tests/test_solution.py)

```python
import sqlite3

import pytest

from src.solution import TagStore


def store():
    return TagStore(sqlite3.connect(":memory:"))


def link_count(conn):
    return conn.execute("SELECT COUNT(*) FROM item_tags").fetchone()[0]


def test_worked_example():
    ts = store()
    assert ts.add_item("pen") == 1
    assert ts.add_item("cup") == 2
    ts.tag("pen", "red")
    ts.tag("pen", "office")
    ts.tag("cup", "red")
    ts.tag("cup", "red")
    assert ts.items_with_all(["red"]) == ["cup", "pen"]
    assert ts.items_with_all(["red", "office"]) == ["pen"]
    assert ts.items_with_any(["office", "none"]) == ["pen"]
    assert ts.tag_counts() == {"office": 1, "red": 2}
    assert ts.untag("cup", "red") is True
    assert ts.untag("cup", "red") is False
    assert ts.tag_counts() == {"office": 1, "red": 1}


def test_items_with_all_empty_list_returns_every_item_sorted():
    ts = store()
    for name in ["zebra", "apple", "mango"]:
        ts.add_item(name)
    ts.tag("mango", "fruit")
    assert ts.items_with_all([]) == ["apple", "mango", "zebra"]
    assert ts.items_with_any(["fruit"]) == ["mango"]


def test_empty_store_queries():
    ts = store()
    assert ts.items_with_all([]) == []
    assert ts.items_with_all(["x"]) == []
    assert ts.items_with_any(["x"]) == []
    assert ts.tag_counts() == {}


def test_tag_is_idempotent_and_creates_tag_once():
    conn = sqlite3.connect(":memory:")
    ts = TagStore(conn)
    ts.add_item("pen")
    ts.tag("pen", "red")
    ts.tag("pen", "red")
    ts.tag("pen", "red")
    assert link_count(conn) == 1
    assert conn.execute("SELECT COUNT(*) FROM tags").fetchone()[0] == 1
    assert ts.tag_counts() == {"red": 1}


def test_tag_unknown_item_raises_key_error():
    ts = store()
    ts.add_item("pen")
    with pytest.raises(KeyError):
        ts.tag("ghost", "red")
    assert ts.tag_counts() == {}


def test_untag_unknown_item_raises_key_error():
    ts = store()
    with pytest.raises(KeyError):
        ts.untag("ghost", "red")


def test_empty_names_raise_value_error():
    ts = store()
    ts.add_item("pen")
    with pytest.raises(ValueError):
        ts.add_item("")
    with pytest.raises(ValueError):
        ts.tag("pen", "")
    with pytest.raises(ValueError):
        ts.untag("pen", "")
    with pytest.raises(ValueError):
        ts.tag("", "red")
    assert ts.items_with_all([]) == ["pen"]


def test_duplicate_item_name_raises_value_error():
    ts = store()
    ts.add_item("pen")
    with pytest.raises(ValueError):
        ts.add_item("pen")
    assert ts.items_with_all([]) == ["pen"]


def test_items_with_all_requires_every_tag():
    ts = store()
    ts.add_item("a")
    ts.add_item("b")
    ts.add_item("c")
    for tag in ["x", "y", "z"]:
        ts.tag("a", tag)
    ts.tag("b", "x")
    ts.tag("b", "y")
    ts.tag("c", "z")
    assert ts.items_with_all(["x", "y", "z"]) == ["a"]
    assert ts.items_with_all(["x", "y"]) == ["a", "b"]
    assert ts.items_with_all(["x", "y", "missing"]) == []
    assert ts.items_with_any(["x", "y", "z"]) == ["a", "b", "c"]


def test_items_with_any_empty_list_and_unknown_tags():
    ts = store()
    ts.add_item("a")
    ts.tag("a", "x")
    assert ts.items_with_any([]) == []
    assert ts.items_with_any(["nope"]) == []
    assert ts.items_with_any(["nope", "x"]) == ["a"]


def test_tag_counts_excludes_tags_with_zero_items():
    ts = store()
    ts.add_item("a")
    ts.add_item("b")
    ts.tag("a", "x")
    ts.tag("b", "x")
    ts.tag("a", "y")
    assert ts.tag_counts() == {"x": 2, "y": 1}
    ts.untag("a", "y")
    assert ts.tag_counts() == {"x": 2}
    ts.untag("a", "x")
    ts.untag("b", "x")
    assert ts.tag_counts() == {}


def test_untag_unknown_tag_on_known_item_returns_false():
    conn = sqlite3.connect(":memory:")
    ts = TagStore(conn)
    ts.add_item("a")
    ts.tag("a", "x")
    assert ts.untag("a", "never") is False
    assert ts.untag("a", "x") is True
    assert link_count(conn) == 0
```
