import sqlite3

import pytest

from src.solution import merge_duplicates


def test_rule02_null_key_values_are_equal_to_each_other():
    """Rule 2: where NULL values count as equal to each other"""
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE contacts (id INTEGER PRIMARY KEY, phone TEXT, city TEXT)")
    conn.executemany(
        "INSERT INTO contacts VALUES (?, ?, ?)",
        [(1, None, "Oslo"), (2, "555", None), (3, None, "Oslo"), (4, "555", None),
         (5, None, None), (6, None, "Rome")],
    )
    conn.commit()
    merge_duplicates(conn, "contacts", ["phone", "city"], keep="max_id")
    assert [r[0] for r in conn.execute("SELECT id FROM contacts ORDER BY id")] == [3, 4, 5, 6]


def test_rule04_min_id_keeps_the_smallest_id_of_each_group():
    """Rule 4: and the one with the smallest id when keep is 'min_id'"""
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE tags (id INTEGER PRIMARY KEY, label TEXT)")
    conn.executemany(
        "INSERT INTO tags VALUES (?, ?)",
        [(4, "red"), (9, "blue"), (15, "red"), (23, "red"), (42, "blue"), (50, "green")],
    )
    conn.commit()
    merge_duplicates(conn, "tags", ["label"], keep="min_id")
    assert conn.execute("SELECT id, label FROM tags ORDER BY id").fetchall() == [
        (4, "red"), (9, "blue"), (50, "green")
    ]


def test_rule07_foreign_key_to_another_table_is_not_repointed():
    """Rule 7: for every foreign key whose referenced table is table"""
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE authors (id INTEGER PRIMARY KEY, name TEXT)")
    conn.execute("CREATE TABLE editors (id INTEGER PRIMARY KEY, name TEXT)")
    conn.execute(
        "CREATE TABLE books (id INTEGER PRIMARY KEY, "
        "author_id INTEGER REFERENCES authors(id), editor_id INTEGER REFERENCES editors(id))"
    )
    conn.executemany("INSERT INTO authors VALUES (?, ?)", [(1, "kim"), (2, "kim"), (3, "lee")])
    conn.executemany("INSERT INTO editors VALUES (?, ?)", [(1, "ed"), (2, "flo")])
    conn.executemany("INSERT INTO books VALUES (?, ?, ?)", [(100, 1, 1), (101, 2, 1), (102, 3, 2)])
    conn.commit()
    merge_duplicates(conn, "authors", ["name"], keep="max_id")
    assert conn.execute("SELECT id, author_id, editor_id FROM books ORDER BY id").fetchall() == [
        (100, 2, 1), (101, 2, 1), (102, 3, 2)
    ]


def test_rule08_foreign_key_to_another_column_is_not_repointed():
    """Rule 8: and whose referenced column is id"""
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE users (id INTEGER PRIMARY KEY, email TEXT, badge INTEGER UNIQUE)")
    conn.execute(
        "CREATE TABLE visits (id INTEGER PRIMARY KEY, badge INTEGER REFERENCES users(badge))"
    )
    conn.executemany(
        "INSERT INTO users VALUES (?, ?, ?)", [(1, "a@x", 70), (2, "a@x", 80), (3, "b@x", 1)]
    )
    conn.executemany("INSERT INTO visits VALUES (?, ?)", [(500, 1), (501, 80)])
    conn.commit()
    merge_duplicates(conn, "users", ["email"], keep="max_id")
    assert conn.execute("SELECT id, badge FROM visits ORDER BY id").fetchall() == [
        (500, 1), (501, 80)
    ]


def test_rule09_foreign_key_without_a_column_name_is_repointed():
    """Rule 9: (or is not named, which means the primary key)"""
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE customers (id INTEGER PRIMARY KEY, phone TEXT)")
    conn.execute(
        "CREATE TABLE invoices (id INTEGER PRIMARY KEY, customer INTEGER REFERENCES customers)"
    )
    conn.execute(
        "CREATE TABLE calls (id INTEGER PRIMARY KEY, who INTEGER, "
        "FOREIGN KEY (who) REFERENCES customers)"
    )
    conn.executemany("INSERT INTO customers VALUES (?, ?)", [(5, "111"), (6, "222"), (8, "111")])
    conn.executemany("INSERT INTO invoices VALUES (?, ?)", [(1, 5), (2, 6), (3, 8)])
    conn.executemany("INSERT INTO calls VALUES (?, ?)", [(1, 6), (2, 5)])
    conn.commit()
    merge_duplicates(conn, "customers", ["phone"], keep="max_id")
    assert conn.execute("SELECT id, customer FROM invoices ORDER BY id").fetchall() == [
        (1, 8), (2, 6), (3, 8)
    ]
    assert conn.execute("SELECT id, who FROM calls ORDER BY id").fetchall() == [(1, 6), (2, 8)]


def test_rule18_failure_in_a_caller_transaction_undoes_only_the_merge():
    """Rule 18: on failure only this call's changes are undone"""
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE people (id INTEGER PRIMARY KEY, name TEXT)")
    conn.execute(
        "CREATE TABLE pets (id INTEGER PRIMARY KEY, owner_id INTEGER REFERENCES people(id))"
    )
    conn.execute("CREATE TABLE audit (id INTEGER PRIMARY KEY, note TEXT)")
    conn.execute(
        "CREATE TRIGGER people_row_1_is_locked BEFORE DELETE ON people WHEN OLD.id = 1 "
        "BEGIN SELECT RAISE(ABORT, 'row 1 is locked'); END"
    )
    conn.executemany("INSERT INTO people VALUES (?, ?)", [(1, "ann"), (2, "ann"), (3, "bob")])
    conn.executemany("INSERT INTO pets VALUES (?, ?)", [(20, 1), (21, 3)])
    conn.commit()
    conn.execute("INSERT INTO audit VALUES (1, 'work of the caller')")
    conn.execute("UPDATE people SET name = 'rob' WHERE id = 3")
    with pytest.raises(Exception):
        merge_duplicates(conn, "people", ["name"], keep="max_id")
    assert conn.execute("SELECT id, note FROM audit").fetchall() == [(1, "work of the caller")]
    assert conn.execute("SELECT id, name FROM people ORDER BY id").fetchall() == [
        (1, "ann"), (2, "ann"), (3, "rob")
    ]
    assert conn.execute("SELECT id, owner_id FROM pets ORDER BY id").fetchall() == [
        (20, 1), (21, 3)
    ]


def test_rule19_failure_leaves_the_caller_transaction_open():
    """Rule 19: on failure [...] and the transaction stays open"""
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE teams (id INTEGER PRIMARY KEY, city TEXT)")
    conn.execute(
        "CREATE TABLE players (id INTEGER PRIMARY KEY, "
        "team_id INTEGER CHECK (team_id <> 9) REFERENCES teams(id))"
    )
    conn.executemany("INSERT INTO teams VALUES (?, ?)", [(4, "Turku"), (9, "Turku")])
    conn.execute("INSERT INTO players VALUES (1, 4)")
    conn.commit()
    conn.execute("INSERT INTO teams VALUES (12, 'Oulu')")
    with pytest.raises(Exception):
        merge_duplicates(conn, "teams", ["city"], keep="max_id")
    assert conn.in_transaction
    conn.rollback()
    assert conn.execute("SELECT id, city FROM teams ORDER BY id").fetchall() == [
        (4, "Turku"), (9, "Turku")
    ]


def test_rule20_referenced_table_name_in_another_case():
    """Rule 20: Referenced table names in foreign keys are compared case-insensitively"""
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE Members (id INTEGER PRIMARY KEY, nick TEXT)")
    conn.execute(
        "CREATE TABLE posts (id INTEGER PRIMARY KEY, author INTEGER REFERENCES members(id))"
    )
    conn.execute(
        "CREATE TABLE likes (id INTEGER PRIMARY KEY, member INTEGER REFERENCES MEMBERS(id))"
    )
    conn.executemany("INSERT INTO Members VALUES (?, ?)", [(1, "zed"), (2, "amy"), (3, "zed")])
    conn.executemany("INSERT INTO posts VALUES (?, ?)", [(1, 1), (2, 2)])
    conn.executemany("INSERT INTO likes VALUES (?, ?)", [(7, 1), (8, 3)])
    conn.commit()
    merge_duplicates(conn, "Members", ["nick"], keep="max_id")
    assert conn.execute("SELECT id, author FROM posts ORDER BY id").fetchall() == [(1, 3), (2, 2)]
    assert conn.execute("SELECT id, member FROM likes ORDER BY id").fetchall() == [(7, 3), (8, 3)]


def test_rule21_remapped_counts_each_changed_foreign_key_column():
    """Rule 21: remapped counts one per child row and foreign key column that was changed"""
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE users (id INTEGER PRIMARY KEY, email TEXT)")
    conn.execute(
        "CREATE TABLE messages (id INTEGER PRIMARY KEY, "
        "sender INTEGER REFERENCES users(id), receiver INTEGER REFERENCES users(id))"
    )
    conn.executemany("INSERT INTO users VALUES (?, ?)", [(1, "a@x"), (2, "a@x"), (3, "b@x")])
    conn.executemany(
        "INSERT INTO messages VALUES (?, ?, ?)", [(1, 1, 1), (2, 1, 3), (3, 3, 2), (4, 2, 2)]
    )
    conn.commit()
    result = merge_duplicates(conn, "users", ["email"], keep="max_id")
    assert result["remapped"] == 3


def test_rule23_table_without_duplicates_returns_zero_counts():
    """Rule 23: or a table without duplicates returns {'groups': 0, 'deleted': 0, 'remapped': 0}"""
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE cities (id INTEGER PRIMARY KEY, name TEXT, country TEXT)")
    conn.executemany(
        "INSERT INTO cities VALUES (?, ?, ?)",
        [(1, "Paris", "FR"), (2, "Turku", "FI"), (3, "Lyon", "FR"), (4, None, "SE")],
    )
    conn.commit()
    assert merge_duplicates(conn, "cities", ["name"], keep="max_id") == {
        "groups": 0, "deleted": 0, "remapped": 0
    }
    assert merge_duplicates(conn, "cities", ["country", "name"], keep="min_id") == {
        "groups": 0, "deleted": 0, "remapped": 0
    }


def test_rule24_table_name_that_does_not_match_the_pattern():
    """Rule 24: table [...] must match ^[A-Za-z_][A-Za-z0-9_]*$, otherwise the function raises ValueError"""
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE users (id INTEGER PRIMARY KEY, email TEXT)")
    conn.executemany("INSERT INTO users VALUES (?, ?)", [(1, "a@x"), (2, "a@x")])
    conn.commit()
    for bad in ("2users", "user-list", "us ers", "", "main.users", '"users"'):
        with pytest.raises(ValueError):
            merge_duplicates(conn, bad, ["email"], keep="max_id")


def test_rule25_key_column_name_that_does_not_match_the_pattern():
    """Rule 25: every name in key_columns must match ^[A-Za-z_][A-Za-z0-9_]*$, otherwise the function raises ValueError"""
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE users (id INTEGER PRIMARY KEY, email TEXT, city TEXT)")
    conn.executemany("INSERT INTO users VALUES (?, ?, ?)", [(1, "a@x", "Oslo"), (2, "a@x", "Oslo")])
    conn.commit()
    for bad in (["e-mail"], ["email", "home city"], ["9lives", "email"], ["email", ""], ["email, city"]):
        with pytest.raises(ValueError):
            merge_duplicates(conn, "users", bad, keep="max_id")


def test_rule26_empty_key_columns_list():
    """Rule 26: an empty key_columns list raises ValueError"""
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE items (id INTEGER PRIMARY KEY, sku TEXT)")
    conn.executemany("INSERT INTO items VALUES (?, ?)", [(1, "x"), (2, "x"), (3, "y")])
    conn.commit()
    with pytest.raises(ValueError):
        merge_duplicates(conn, "items", [], keep="max_id")
    with pytest.raises(ValueError):
        merge_duplicates(conn, "items", [], keep="min_id")
