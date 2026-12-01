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


def test_empty_store_queries():
    ts = store()
    assert ts.items_with_all([]) == []
    assert ts.items_with_all(["x"]) == []
    assert ts.items_with_any(["x"]) == []
    assert ts.tag_counts() == {}


def test_tag_unknown_item_raises_key_error():
    ts = store()
    ts.add_item("pen")
    with pytest.raises(KeyError):
        ts.tag("ghost", "red")
    assert ts.tag_counts() == {}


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
