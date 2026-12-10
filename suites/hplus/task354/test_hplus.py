import sqlite3

import pytest

from src.solution import describe_schema, diff_schema, to_markdown


def test_rule01_indexes_and_views_are_not_user_tables():
    """Rule 1: type table in sqlite_master"""
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE books (id INTEGER PRIMARY KEY, title TEXT)")
    conn.execute("CREATE INDEX books_title ON books (title)")
    conn.execute("CREATE VIEW recent AS SELECT title FROM books")
    assert set(describe_schema(conn)) == {"books"}


def test_rule03_tables_are_sorted_by_name():
    """Rule 3: sorted by name"""
    conn = sqlite3.connect(":memory:")
    for name in ("pears", "apples", "kiwis", "figs"):
        conn.execute(f"CREATE TABLE {name} (id INTEGER)")
    assert list(describe_schema(conn)) == ["apples", "figs", "kiwis", "pears"]


def test_rule05_notnull_is_a_bool():
    """Rule 5: notnull as bool"""
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE staff (name TEXT NOT NULL, nick TEXT)")
    columns = describe_schema(conn)["staff"]["columns"]
    assert columns[0][2] is True
    assert columns[1][2] is False


def test_rule06_default_is_given_as_stored():
    """Rule 6: default value as stored"""
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE cfg (level INTEGER DEFAULT 7, label TEXT DEFAULT 'new', ratio REAL)")
    columns = describe_schema(conn)["cfg"]["columns"]
    assert [c[3] for c in columns] == ["7", "'new'", None]


def test_rule10_indexes_of_a_table_are_sorted():
    """Rule 10: sorted list"""
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE goods (price REAL, brand TEXT, stock INTEGER)")
    conn.execute("CREATE INDEX by_price ON goods (price)")
    conn.execute("CREATE INDEX by_brand ON goods (brand)")
    conn.execute("CREATE INDEX by_stock ON goods (stock)")
    indexes = describe_schema(conn)["goods"]["indexes"]
    assert [ix[0] for ix in indexes] == ["by_brand", "by_price", "by_stock"]


def test_rule12_index_columns_are_in_sequence_order():
    """Rule 12: in sequence order"""
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE trips (a TEXT, b TEXT, c TEXT)")
    conn.execute("CREATE INDEX trips_cab ON trips (c, a, b)")
    indexes = describe_schema(conn)["trips"]["indexes"]
    assert len(indexes) == 1
    assert indexes[0][2] == ["c", "a", "b"]


def test_rule13_foreign_key_is_column_table_and_referenced_column():
    """Rule 13: 'foreign_keys': list of (column, referenced table, referenced column) from PRAGMA foreign_key_list"""
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE people (pid INTEGER PRIMARY KEY)")
    conn.execute("CREATE TABLE posts (id INTEGER PRIMARY KEY, author INTEGER REFERENCES people (pid))")
    assert describe_schema(conn)["posts"]["foreign_keys"] == [("author", "people", "pid")]


def test_rule14_foreign_keys_are_ordered_by_id():
    """Rule 14: ordered by id"""
    conn = sqlite3.connect(":memory:")
    for name in ("north", "south", "west"):
        conn.execute(f"CREATE TABLE {name} (id INTEGER PRIMARY KEY)")
    conn.execute(
        "CREATE TABLE routes (s_id INTEGER REFERENCES south (id), w_id INTEGER REFERENCES west (id), "
        "n_id INTEGER REFERENCES north (id))"
    )
    rows = conn.execute("PRAGMA foreign_key_list(routes)").fetchall()
    by_id = [r[3] for r in sorted(rows, key=lambda r: r[0])]
    assert sorted(by_id) == ["n_id", "s_id", "w_id"]
    assert [fk[0] for fk in describe_schema(conn)["routes"]["foreign_keys"]] == by_id


def test_rule15_columns_of_one_foreign_key_are_ordered_by_seq():
    """Rule 15: then seq"""
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE parent (x INTEGER, y INTEGER, z INTEGER, PRIMARY KEY (x, y, z))")
    conn.execute(
        "CREATE TABLE child (a INTEGER, b INTEGER, c INTEGER, FOREIGN KEY (c, a, b) REFERENCES parent (z, x, y))"
    )
    rows = conn.execute("PRAGMA foreign_key_list(child)").fetchall()
    expected = [(r[3], r[2], r[4]) for r in sorted(rows, key=lambda r: (r[0], r[1]))]
    assert sorted(expected) == [("a", "parent", "x"), ("b", "parent", "y"), ("c", "parent", "z")]
    assert describe_schema(conn)["child"]["foreign_keys"] == expected


def test_rule16_reference_without_a_column_stays_none():
    """Rule 16: with a None referenced column left as None"""
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE people (pid INTEGER PRIMARY KEY)")
    conn.execute("CREATE TABLE notes (id INTEGER PRIMARY KEY, writer INTEGER REFERENCES people)")
    fks = describe_schema(conn)["notes"]["foreign_keys"]
    assert len(fks) == 1
    assert fks[0][2] is None


def test_rule17_index_name_outside_the_pattern_raises_value_error():
    """Rule 17: Every name read from the pragmas is validated against ^[A-Za-z_][A-Za-z0-9_]*$ before it is used in another pragma (ValueError otherwise)"""
    for bad in ("by-name", "9lives", "semi;colon"):
        conn = sqlite3.connect(":memory:")
        conn.execute("CREATE TABLE t (v TEXT)")
        conn.execute(f'CREATE INDEX "{bad}" ON t (v)')
        with pytest.raises(ValueError):
            describe_schema(conn)


def test_rule19_lists_of_the_diff_are_sorted():
    """Rule 19: sorted names only in b [...] sorted names only in a [...] sorted names present in both"""
    a = sqlite3.connect(":memory:")
    for name in ("keep_two", "old_b", "keep_one", "old_a"):
        a.execute(f"CREATE TABLE {name} (v TEXT)")
    b = sqlite3.connect(":memory:")
    for name in ("new_d", "keep_two", "new_c", "keep_one"):
        b.execute(f"CREATE TABLE {name} (v TEXT, w TEXT)")
    diff = diff_schema(a, b)
    assert diff["added_tables"] == ["new_c", "new_d"]
    assert diff["removed_tables"] == ["old_a", "old_b"]
    assert diff["changed_tables"] == ["keep_one", "keep_two"]


def test_rule22_tables_are_rendered_in_order():
    """Rule 22: for each table in order"""
    schema = {
        "ants": {"columns": [("id", "INTEGER", False, None, 0)], "indexes": [], "foreign_keys": []},
        "bees": {"columns": [("id", "INTEGER", False, None, 0)], "indexes": [], "foreign_keys": []},
        "crows": {"columns": [("id", "INTEGER", False, None, 0)], "indexes": [], "foreign_keys": []},
    }
    lines = to_markdown(schema).split("\n")
    assert [line for line in lines if line.startswith("## ")] == ["## ants", "## bees", "## crows"]


def test_rule23_table_heading_line():
    """Rule 23: a line '## <table>'"""
    schema = {"gadgets": {"columns": [("sku", "TEXT", False, None, 0)], "indexes": [], "foreign_keys": []}}
    assert to_markdown(schema).split("\n")[0] == "## gadgets"


def test_rule24_one_line_per_column_with_name_and_type():
    """Rule 24: followed by one line per column '- <name> <type>'"""
    columns = [("sku", "TEXT", False, None, 0), ("weight", "REAL", False, None, 0)]
    schema = {"gadgets": {"columns": columns, "indexes": [], "foreign_keys": []}}
    assert to_markdown(schema).split("\n")[1:3] == ["- sku TEXT", "- weight REAL"]


def test_rule25_not_null_is_appended_for_a_notnull_column():
    """Rule 25: with ' NOT NULL' appended when notnull"""
    columns = [("code", "TEXT", True, None, 0), ("memo", "TEXT", False, None, 0)]
    schema = {"staff": {"columns": columns, "indexes": [], "foreign_keys": []}}
    assert to_markdown(schema).split("\n")[1:3] == ["- code TEXT NOT NULL", "- memo TEXT"]


def test_rule26_primary_key_is_appended_for_a_nonzero_pk():
    """Rule 26: ' PRIMARY KEY' appended when pk is nonzero"""
    columns = [("a", "INTEGER", False, None, 2), ("b", "INTEGER", False, None, 1), ("c", "TEXT", False, None, 0)]
    schema = {"pairs": {"columns": columns, "indexes": [], "foreign_keys": []}}
    assert to_markdown(schema).split("\n")[1:4] == ["- a INTEGER PRIMARY KEY", "- b INTEGER PRIMARY KEY", "- c TEXT"]


def test_rule27_default_is_appended_when_it_is_not_none():
    """Rule 27: and ' DEFAULT <value>' appended when the default is not None"""
    columns = [("state", "TEXT", False, "'open'", 0), ("tries", "INTEGER", False, "3", 0), ("memo", "TEXT", False, None, 0)]
    schema = {"jobs": {"columns": columns, "indexes": [], "foreign_keys": []}}
    assert to_markdown(schema).split("\n")[1:4] == ["- state TEXT DEFAULT 'open'", "- tries INTEGER DEFAULT 3", "- memo TEXT"]


def test_rule28_one_blank_line_between_two_tables():
    """Rule 28: then a blank line; tables are separated only by that blank line"""
    schema = {
        "ants": {"columns": [("id", "INTEGER", False, None, 0)], "indexes": [], "foreign_keys": []},
        "bees": {"columns": [("id", "INTEGER", False, None, 0)], "indexes": [], "foreign_keys": []},
    }
    text = to_markdown(schema)
    assert "- id INTEGER\n\n## bees" in text
    assert "\n\n\n" not in text


def test_rule29_result_does_not_end_with_a_newline():
    """Rule 29: and the result has no trailing newline"""
    one = {"ants": {"columns": [("id", "INTEGER", False, None, 0)], "indexes": [], "foreign_keys": []}}
    two = dict(one)
    two["bees"] = {"columns": [("tag", "TEXT", False, None, 0)], "indexes": [], "foreign_keys": []}
    for schema in (one, two):
        text = to_markdown(schema)
        assert text != ""
        assert not text.endswith("\n")
