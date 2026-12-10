import sqlite3

import pytest

from src.solution import check_integrity, fix_orphans


def test_rule08_composite_columns_are_joined_in_sequence_order():
    """Rule 8: in sequence order"""
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE slots (s INTEGER, a INTEGER, PRIMARY KEY (s, a))")
    conn.execute("CREATE TABLE items (id INTEGER PRIMARY KEY, shelf INTEGER, aisle INTEGER, "
                 "FOREIGN KEY (shelf, aisle) REFERENCES slots (s, a))")
    conn.commit()
    report = check_integrity(conn)
    assert len(report) == 1
    assert report[0]["column"] == "shelf,aisle"
    assert report[0]["referenced_column"] == "s,a"

    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE grid (x INTEGER, y INTEGER, z INTEGER, PRIMARY KEY (x, y, z))")
    conn.execute("CREATE TABLE probes (id INTEGER PRIMARY KEY, c INTEGER, k INTEGER, m INTEGER, "
                 "FOREIGN KEY (m, c, k) REFERENCES grid (x, y, z))")
    conn.commit()
    report = check_integrity(conn)
    assert len(report) == 1
    assert report[0]["column"] == "m,c,k"
    assert report[0]["referenced_column"] == "x,y,z"


def test_rule12_unnamed_reference_uses_primary_key_order_not_column_order():
    """Rule 12: in primary key order, one per foreign key column"""
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE cells (col INTEGER, line INTEGER, PRIMARY KEY (line, col))")
    conn.execute("CREATE TABLE marks (id INTEGER PRIMARY KEY, m_line INTEGER, m_col INTEGER, "
                 "FOREIGN KEY (m_line, m_col) REFERENCES cells)")
    conn.execute("INSERT INTO cells (col, line) VALUES (1, 2)")
    conn.executemany("INSERT INTO marks (id, m_line, m_col) VALUES (?, ?, ?)", [(1, 2, 1), (2, 1, 2)])
    conn.commit()
    report = check_integrity(conn)
    assert len(report) == 1
    assert report[0]["orphan_rowids"] == [2]


def test_rule13_primary_key_with_fewer_columns_raises_value_error():
    """Rule 13: (ValueError when the primary key has fewer columns)"""
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE depots (code INTEGER PRIMARY KEY, city TEXT)")
    conn.execute("CREATE TABLE trucks (id INTEGER PRIMARY KEY, d1 INTEGER, d2 INTEGER, "
                 "FOREIGN KEY (d1, d2) REFERENCES depots)")
    conn.execute("INSERT INTO depots VALUES (1, 'x')")
    conn.execute("INSERT INTO trucks VALUES (1, 1, 1)")
    conn.commit()
    with pytest.raises(ValueError):
        check_integrity(conn)

    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE pairs (x INTEGER, y INTEGER, PRIMARY KEY (x, y))")
    conn.execute("CREATE TABLE triples (id INTEGER PRIMARY KEY, a INTEGER, b INTEGER, c INTEGER, "
                 "FOREIGN KEY (a, b, c) REFERENCES pairs)")
    conn.commit()
    with pytest.raises(ValueError):
        check_integrity(conn)


def test_rule14_unnamed_reference_to_table_without_primary_key_matches_rowid():
    """Rule 14: and rowid is used when the referenced table has no primary key"""
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE tags (word TEXT, weight INTEGER)")
    conn.execute("CREATE TABLE notes (id INTEGER PRIMARY KEY, tag_ref INTEGER REFERENCES tags)")
    conn.executemany("INSERT INTO tags VALUES (?, ?)", [("x", 10), ("y", 20), ("z", 30)])
    conn.executemany("INSERT INTO notes VALUES (?, ?)", [(1, 3), (2, 10), (3, None), (4, 1), (5, 7)])
    conn.commit()
    report = check_integrity(conn)
    assert len(report) == 1
    assert report[0]["orphan_rowids"] == [2, 5]


def test_rule16_foreign_keys_of_one_table_are_ordered_by_id():
    """Rule 16: then foreign key id"""
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE people (id INTEGER PRIMARY KEY)")
    conn.execute("CREATE TABLE rooms (id INTEGER PRIMARY KEY)")
    conn.execute("CREATE TABLE bookings (id INTEGER PRIMARY KEY, guest INTEGER REFERENCES people(id), "
                 "room INTEGER REFERENCES rooms(id), host INTEGER REFERENCES people(id))")
    conn.commit()
    pragma_rows = conn.execute("PRAGMA foreign_key_list(bookings)").fetchall()
    expected = [row[3] for row in sorted(pragma_rows, key=lambda row: row[0])]
    assert sorted(expected) == ["guest", "host", "room"]
    report = check_integrity(conn)
    assert [entry["column"] for entry in report] == expected


def test_rule20_failed_fix_commits_no_part_of_the_work(tmp_path):
    """Rule 20: inside one transaction"""
    path = str(tmp_path / "atomic.db")
    conn = sqlite3.connect(path)
    conn.execute("CREATE TABLE owners (id INTEGER PRIMARY KEY)")
    for name in ("alpha", "zeta"):
        conn.execute(f"CREATE TABLE {name} (id INTEGER PRIMARY KEY, owner INTEGER REFERENCES owners(id))")
        conn.executemany(f"INSERT INTO {name} VALUES (?, ?)", [(1, 70), (2, 71)])
    conn.commit()
    seen = []

    def look(statement):
        # Runs before every statement that fix_orphans sends. A second connection
        # counts the rows that are committed at that moment. When it cannot read
        # (the transaction holds a lock on the database), nothing is recorded.
        other = sqlite3.connect(path, timeout=0)
        try:
            seen.append(tuple(other.execute(f"SELECT COUNT(*) FROM {name}").fetchone()[0] for name in ("alpha", "zeta")))
        except sqlite3.Error:
            pass
        finally:
            other.close()

    conn.set_trace_callback(look)
    fix_orphans(conn)
    conn.set_trace_callback(None)
    # No fix fails here. The deletes on the two tables are one transaction, so
    # another connection sees both tables complete or both tables cleaned, and
    # never one of each.
    assert set(seen) <= {(2, 2), (0, 0)}


def _links_conn():
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE nodes (id INTEGER PRIMARY KEY)")
    conn.execute("CREATE TABLE people (id INTEGER PRIMARY KEY)")
    conn.execute("CREATE TABLE links (id INTEGER PRIMARY KEY, src INTEGER REFERENCES nodes(id), "
                 "dst INTEGER REFERENCES nodes(id), owner INTEGER REFERENCES people(id))")
    conn.executemany("INSERT INTO nodes VALUES (?)", [(1,), (2,)])
    conn.execute("INSERT INTO people VALUES (1)")
    conn.executemany("INSERT INTO links VALUES (?, ?, ?, ?)",
                     [(1, 1, 2, 1), (2, 8, 9, 1), (3, 1, 7, 5), (4, 2, 2, 1)])
    conn.commit()
    return conn


def test_rule22_row_that_is_an_orphan_under_several_foreign_keys_counts_once():
    """Rule 22: (a row that is an orphan under several foreign keys counts once)"""
    assert fix_orphans(_links_conn()) == 2
    assert fix_orphans(_links_conn(), "null") == 2
