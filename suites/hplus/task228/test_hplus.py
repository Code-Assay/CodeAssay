import sqlite3

import pytest

from src.solution import TagStore


def _store():
    return TagStore(sqlite3.connect(":memory:"))


def _columns(conn, table):
    """Column name -> (declared type in upper case, position in the primary key or 0)."""
    return {row[1]: (row[2].upper(), row[5]) for row in conn.execute(f"PRAGMA table_info({table})")}


def _unique_column_lists(conn, table):
    """The column lists of the unique indexes of the table."""
    lists = []
    for row in conn.execute(f"PRAGMA index_list({table})").fetchall():
        if row[2]:
            lists.append([r[2] for r in conn.execute(f'PRAGMA index_info("{row[1]}")')])
    return lists


def _fruit_store():
    conn = sqlite3.connect(":memory:")
    ts = TagStore(conn)
    pear = ts.add_item("pear")
    apple = ts.add_item("apple")
    ts.tag("pear", "green")
    ts.tag("apple", "green")
    ts.tag("apple", "round")
    return conn, pear, apple


def test_rule01_items_table_as_stated():
    """Rule 1: the tables items(id INTEGER PRIMARY KEY, name TEXT UNIQUE)"""
    conn, pear, apple = _fruit_store()
    rows = conn.execute("SELECT id, name FROM items").fetchall()
    assert sorted(rows) == sorted([(pear, "pear"), (apple, "apple")])
    columns = _columns(conn, "items")
    assert columns["id"] == ("INTEGER", 1)
    assert columns["name"][0] == "TEXT"
    assert ["name"] in _unique_column_lists(conn, "items")


def test_rule02_tags_table_as_stated():
    """Rule 2: tags(id INTEGER PRIMARY KEY, name TEXT UNIQUE)"""
    conn, pear, apple = _fruit_store()
    rows = conn.execute("SELECT id, name FROM tags").fetchall()
    assert sorted(name for _, name in rows) == ["green", "round"]
    columns = _columns(conn, "tags")
    assert columns["id"] == ("INTEGER", 1)
    assert columns["name"][0] == "TEXT"
    assert ["name"] in _unique_column_lists(conn, "tags")


def test_rule03_item_tags_table_as_stated():
    """Rule 3: item_tags(item_id INTEGER, tag_id INTEGER, PRIMARY KEY(item_id, tag_id))"""
    conn, pear, apple = _fruit_store()
    tag_id = dict(conn.execute("SELECT name, id FROM tags").fetchall())
    links = conn.execute("SELECT item_id, tag_id FROM item_tags").fetchall()
    assert sorted(links) == sorted([(pear, tag_id["green"]), (apple, tag_id["green"]), (apple, tag_id["round"])])
    columns = _columns(conn, "item_tags")
    assert columns["item_id"][0] == "INTEGER" and columns["tag_id"][0] == "INTEGER"
    assert columns["item_id"][1] > 0 and columns["tag_id"][1] > 0


def test_rule04_second_store_on_the_same_connection_keeps_the_tables():
    """Rule 4: if they do not exist"""
    conn = sqlite3.connect(":memory:")
    first = TagStore(conn)
    first.add_item("lamp")
    first.tag("lamp", "home")
    second = TagStore(conn)
    assert second.items_with_all([]) == ["lamp"]
    assert second.tag_counts() == {"home": 1}


def test_rule05_every_write_is_committed():
    """Rule 5: and commits after every write"""
    conn = sqlite3.connect(":memory:")
    ts = TagStore(conn)
    ts.add_item("lamp")
    assert not conn.in_transaction
    ts.tag("lamp", "home")
    assert not conn.in_transaction
    ts.untag("lamp", "home")
    assert not conn.in_transaction


def test_rule08_existing_item_name_raises_value_error():
    """Rule 8: a name that already exists raises ValueError"""
    ts = _store()
    ts.add_item("lamp")
    ts.add_item("desk")
    for name in ("desk", "lamp"):
        with pytest.raises(ValueError):
            ts.add_item(name)


def test_rule09_tag_returns_none():
    """Rule 9: tag(item_name: str, tag_name: str) -> None"""
    ts = _store()
    ts.add_item("lamp")
    assert ts.tag("lamp", "home") is None
    assert ts.tag("lamp", "home") is None


def test_rule16_untag_with_a_tag_name_that_does_not_exist_returns_false():
    """Rule 16: including when the tag name does not exist"""
    ts = _store()
    ts.add_item("lamp")
    assert ts.untag("lamp", "home") is False
    ts.tag("lamp", "home")
    assert ts.untag("lamp", "garden") is False


def test_rule22_items_with_any_returns_the_names_sorted_ascending():
    """Rule 22: items_with_any(tags: list[str]) -> list[str] returns the names, sorted ascending"""
    ts = _store()
    for name in ("pear", "apple", "mango", "fig"):
        ts.add_item(name)
    ts.tag("pear", "fruit")
    ts.tag("mango", "fruit")
    ts.tag("fig", "fruit")
    ts.tag("apple", "red")
    assert ts.items_with_any(["fruit"]) == ["fig", "mango", "pear"]
    assert ts.items_with_any(["red", "fruit"]) == ["apple", "fig", "mango", "pear"]


def test_rule23_items_with_any_of_an_empty_list_returns_an_empty_list():
    """Rule 23: an empty list returns []"""
    ts = _store()
    ts.add_item("lamp")
    ts.add_item("desk")
    ts.tag("lamp", "home")
    assert ts.items_with_any([]) == []


def test_rule28_names_with_quote_characters_work():
    """Rule 28: All names are bound parameters"""
    ts = _store()
    ts.add_item("O'Brien")
    ts.add_item('say "hi"')
    ts.tag("O'Brien", "it's")
    ts.tag('say "hi"', "it's")
    ts.tag('say "hi"', "50%; 'off'")
    assert ts.items_with_all(["it's"]) == ["O'Brien", 'say "hi"']
    assert ts.items_with_any(["50%; 'off'"]) == ['say "hi"']
    assert ts.tag_counts() == {"it's": 2, "50%; 'off'": 1}
    assert ts.untag("O'Brien", "it's") is True
    assert ts.tag_counts() == {"it's": 1, "50%; 'off'": 1}
