import sqlite3

from src.solution import batch_insert


def test_rule01_all_rows_are_stored(tmp_path):
    """Rule 1: batch_insert(db_path, table, rows) inserts all rows"""
    db = str(tmp_path / "pets.sqlite")
    conn = sqlite3.connect(db)
    conn.execute("CREATE TABLE pets (kind TEXT, age INTEGER)")
    conn.commit()
    conn.close()
    batch_insert(
        db,
        "pets",
        [{"kind": "cat", "age": 3}, {"kind": "dog", "age": 7}, {"kind": "owl", "age": 1}],
    )
    conn = sqlite3.connect(db)
    stored = conn.execute("SELECT kind, age FROM pets").fetchall()
    conn.close()
    assert sorted(stored) == [("cat", 3), ("dog", 7), ("owl", 1)]


def test_rule05_worked_example(tmp_path, monkeypatch):
    '''Rule 5: Example: batch_insert("db.sqlite", "items", [{"name":"a"}, {"name":"b"}]) -> 2'''
    monkeypatch.chdir(tmp_path)
    conn = sqlite3.connect("db.sqlite")
    conn.execute("CREATE TABLE items (name TEXT)")
    conn.commit()
    conn.close()
    assert batch_insert("db.sqlite", "items", [{"name": "a"}, {"name": "b"}]) == 2
