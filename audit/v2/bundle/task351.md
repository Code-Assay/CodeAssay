# task351: Materialized Summary Table

## Description

Implement class SummaryTable(conn, source: str, group_column: str, value_column: str). All three identifiers are validated against ^[A-Za-z_][A-Za-z0-9_]*$ (ValueError otherwise) and rendered inside double quotes; the source table must already exist with the two columns (ValueError otherwise). The constructor creates, if absent, the table named source + '_summary' with columns group_key TEXT PRIMARY KEY, total REAL NOT NULL, count INTEGER NOT NULL. rebuild() -> int recomputes the summary from the source inside one transaction (read the aggregation, delete everything, then insert one row per distinct group with the sum and count of the value column, group keys converted with str) and returns the number of groups. Source rows whose value is NULL are ignored by rebuild and verify, and groups whose keys convert to the same str are merged into one summary row. record(group_key: str, value) -> int inserts a source row and inserts or updates the matching summary row in the same transaction, returning the new source rowid; a non-number value (bool included) raises TypeError and a non-str group_key raises ValueError. remove(rowid: int) -> bool deletes the source row and adjusts the summary, deleting the group row when its count reaches zero, in one transaction; it returns False for an unknown rowid, and it deletes a row whose value is NULL without changing the summary. get(group_key) -> (total, count) or KeyError. verify() -> bool compares the stored summary with a fresh aggregation of the source, comparing totals within 1e-9. Example: after record('a', 1.5) and record('a', 2.5), get('a') == (4.0, 2); after remove of the first rowid, get('a') == (2.5, 1); after removing the second, get('a') raises KeyError and verify() is True.

## Reference solution (src/solution.py)

```python
import re

_IDENT = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")


def _q(name) -> str:
    if not isinstance(name, str) or not _IDENT.match(name):
        raise ValueError(f"invalid SQL identifier: {name!r}")
    return '"' + name + '"'


class SummaryTable:
    def __init__(self, conn, source: str, group_column: str, value_column: str) -> None:
        self._conn = conn
        self._src, self._g, self._v = _q(source), _q(group_column), _q(value_column)
        columns = {row[1] for row in conn.execute(f"PRAGMA table_info({self._src})")}
        if not columns or group_column not in columns or value_column not in columns:
            raise ValueError("source table must exist with the given columns")
        self._sum = _q(source + "_summary")
        conn.execute(f"CREATE TABLE IF NOT EXISTS {self._sum} (group_key TEXT PRIMARY KEY, total REAL NOT NULL, count INTEGER NOT NULL)")
        conn.commit()

    def _aggregate(self) -> dict:
        rows = self._conn.execute(f"SELECT {self._g}, SUM({self._v}), COUNT({self._v}) FROM {self._src} "
                                  f"WHERE {self._v} IS NOT NULL GROUP BY {self._g}")
        groups: dict = {}
        for g, total, count in rows:
            old = groups.get(str(g), (0.0, 0))
            groups[str(g)] = (old[0] + float(total), old[1] + count)
        return groups

    def rebuild(self) -> int:
        try:
            self._conn.execute("BEGIN")
            groups = self._aggregate()
            self._conn.execute(f"DELETE FROM {self._sum}")
            self._conn.executemany(f"INSERT INTO {self._sum} VALUES (?, ?, ?)",
                                   [(g, t, c) for g, (t, c) in groups.items()])
            self._conn.commit()
        except Exception:
            self._conn.rollback()
            raise
        return len(groups)

    def record(self, group_key: str, value) -> int:
        if not isinstance(group_key, str):
            raise ValueError("group_key must be a str")
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise TypeError("value must be a number")
        try:
            self._conn.execute("BEGIN")
            cur = self._conn.execute(f"INSERT INTO {self._src} ({self._g}, {self._v}) VALUES (?, ?)", (group_key, value))
            self._conn.execute(f"INSERT INTO {self._sum} VALUES (?, ?, 1) ON CONFLICT(group_key) DO UPDATE SET "
                               "total = total + excluded.total, count = count + 1", (group_key, float(value)))
            self._conn.commit()
        except Exception:
            self._conn.rollback()
            raise
        return cur.lastrowid

    def remove(self, rowid: int) -> bool:
        row = self._conn.execute(f"SELECT {self._g}, {self._v} FROM {self._src} WHERE rowid = ?", (rowid,)).fetchone()
        if row is None:
            return False
        group_key, value = str(row[0]), (None if row[1] is None else float(row[1]))
        try:
            self._conn.execute("BEGIN")
            self._conn.execute(f"DELETE FROM {self._src} WHERE rowid = ?", (rowid,))
            if value is not None:
                self._conn.execute(f"UPDATE {self._sum} SET total = total - ?, count = count - 1 WHERE group_key = ?",
                                   (value, group_key))
                self._conn.execute(f"DELETE FROM {self._sum} WHERE group_key = ? AND count <= 0", (group_key,))
            self._conn.commit()
        except Exception:
            self._conn.rollback()
            raise
        return True

    def get(self, group_key: str) -> tuple:
        row = self._conn.execute(f"SELECT total, count FROM {self._sum} WHERE group_key = ?", (group_key,)).fetchone()
        if row is None:
            raise KeyError(group_key)
        return float(row[0]), row[1]

    def verify(self) -> bool:
        stored = {g: (float(t), c) for g, t, c in self._conn.execute(f"SELECT group_key, total, count FROM {self._sum}")}
        fresh = self._aggregate()
        if set(stored) != set(fresh):
            return False
        return all(abs(stored[g][0] - fresh[g][0]) <= 1e-9 and stored[g][1] == fresh[g][1] for g in fresh)
```

## Full test suite (tests/test_solution.py)

```python
import sqlite3

import pytest

from src.solution import SummaryTable


def make(rows=()):
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE sales (region TEXT, amount REAL)")
    conn.executemany("INSERT INTO sales VALUES (?, ?)", list(rows))
    conn.commit()
    return conn, SummaryTable(conn, "sales", "region", "amount")


def test_worked_example():
    conn, s = make()
    first = s.record("a", 1.5)
    s.record("a", 2.5)
    assert s.get("a") == (4.0, 2)
    assert s.remove(first) is True
    assert s.get("a") == (2.5, 1)
    assert s.remove(first + 1) is True
    with pytest.raises(KeyError):
        s.get("a")
    assert s.verify() is True


def test_rebuild_from_existing_rows():
    conn, s = make([("e", 1), ("e", 2), ("w", 5)])
    assert s.rebuild() == 2
    assert s.get("e") == (3.0, 2) and s.get("w") == (5.0, 1)
    assert s.verify() is True


def test_invalid_identifiers_and_missing_source():
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE sales (region TEXT, amount REAL)")
    with pytest.raises(ValueError):
        SummaryTable(conn, "sales; DROP", "region", "amount")
    with pytest.raises(ValueError):
        SummaryTable(conn, "missing", "region", "amount")
    with pytest.raises(ValueError):
        SummaryTable(conn, "sales", "nope", "amount")


def test_verify_detects_drift_and_rebuild_repairs_it():
    conn, s = make([("e", 1)])
    s.rebuild()
    conn.execute("INSERT INTO sales VALUES ('e', 9)")
    conn.commit()
    assert s.verify() is False
    s.rebuild()
    assert s.verify() is True and s.get("e") == (10.0, 2)


def test_remove_unknown_rowid_returns_false_without_change():
    conn, s = make()
    s.record("a", 1)
    assert s.remove(999) is False
    assert s.get("a") == (1.0, 1)


def test_type_and_value_errors_on_record():
    conn, s = make()
    with pytest.raises(TypeError):
        s.record("a", "5")
    with pytest.raises(TypeError):
        s.record("a", True)
    with pytest.raises(ValueError):
        s.record(5, 1.0)
    assert conn.execute("SELECT COUNT(*) FROM sales").fetchone()[0] == 0


def test_summary_table_name_and_schema():
    conn, s = make()
    cols = [r[1] for r in conn.execute("PRAGMA table_info(sales_summary)")]
    assert cols == ["group_key", "total", "count"]


def test_record_and_remove_are_atomic_with_source(tmp_path):
    path = str(tmp_path / "s.db")
    conn = sqlite3.connect(path)
    conn.execute("CREATE TABLE sales (region TEXT, amount REAL)")
    conn.commit()
    s = SummaryTable(conn, "sales", "region", "amount")
    rid = s.record("n", 2)
    other = sqlite3.connect(path)
    assert other.execute("SELECT COUNT(*) FROM sales").fetchone()[0] == 1
    assert other.execute("SELECT total, count FROM sales_summary").fetchone() == (2.0, 1)
    s.remove(rid)
    assert other.execute("SELECT COUNT(*) FROM sales_summary").fetchone()[0] == 0


def test_rebuild_on_empty_source_clears_summary():
    conn, s = make()
    s.record("x", 1)
    conn.execute("DELETE FROM sales")
    conn.commit()
    assert s.rebuild() == 0
    with pytest.raises(KeyError):
        s.get("x")


def test_integer_and_float_values_mix():
    conn, s = make()
    s.record("m", 1)
    s.record("m", 0.5)
    assert s.get("m") == (1.5, 2)
    assert s.verify() is True


def test_group_keys_from_rebuild_are_strings():
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE t (g INTEGER, v REAL)")
    conn.executemany("INSERT INTO t VALUES (?, ?)", [(1, 2.0), (1, 3.0)])
    conn.commit()
    s = SummaryTable(conn, "t", "g", "v")
    s.rebuild()
    assert s.get("1") == (5.0, 2)


def test_failed_writes_roll_back_the_source_change():
    conn, s = make()
    rid = s.record("a", 1)
    conn.execute("DROP TABLE sales_summary")
    conn.commit()
    with pytest.raises(sqlite3.Error):
        s.record("a", 2)
    assert conn.execute("SELECT COUNT(*) FROM sales").fetchone()[0] == 1
    with pytest.raises(sqlite3.Error):
        s.remove(rid)
    assert conn.execute("SELECT COUNT(*) FROM sales").fetchone()[0] == 1
    with pytest.raises(sqlite3.Error):
        s.rebuild()


def test_identifiers_must_be_str():
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE sales (region TEXT, amount REAL)")
    with pytest.raises(ValueError):
        SummaryTable(conn, 3, "region", "amount")
    with pytest.raises(ValueError):
        SummaryTable(conn, "sales", None, "amount")


def test_verify_detects_missing_groups_and_count_drift():
    conn, s = make([("a", 1.0)])
    s.rebuild()
    assert s.verify() is True
    conn.execute("INSERT INTO sales VALUES ('b', 2.0)")
    conn.commit()
    assert s.verify() is False
    s.rebuild()
    assert s.verify() is True
    conn.execute("INSERT INTO sales VALUES ('a', 0.0)")
    conn.commit()
    assert s.verify() is False


def test_null_values_are_ignored_by_rebuild_verify_and_remove():
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE s (g TEXT, v REAL)")
    conn.executemany("INSERT INTO s VALUES (?, ?)", [("a", None), ("b", 1.0), ("b", None)])
    conn.commit()
    st = SummaryTable(conn, "s", "g", "v")
    assert st.rebuild() == 1
    assert st.get("b") == (1.0, 1)
    with pytest.raises(KeyError):
        st.get("a")
    assert st.verify() is True
    null_rowid = conn.execute("SELECT rowid FROM s WHERE g = 'b' AND v IS NULL").fetchone()[0]
    assert st.remove(null_rowid) is True
    assert st.get("b") == (1.0, 1) and st.verify() is True


def test_groups_with_equal_str_keys_are_merged():
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE t (g, v REAL)")
    conn.executemany("INSERT INTO t VALUES (?, ?)", [(1, 2.0), ("1", 3.0)])
    conn.commit()
    st = SummaryTable(conn, "t", "g", "v")
    assert st.rebuild() == 1
    assert st.get("1") == (5.0, 2)
    assert st.verify() is True


def test_rebuild_reads_the_source_inside_its_transaction(tmp_path):
    path = str(tmp_path / "s.db")
    conn = sqlite3.connect(path)
    conn.execute("CREATE TABLE sales (region TEXT, amount REAL)")
    conn.execute("INSERT INTO sales VALUES ('a', 1.0)")
    conn.commit()
    st = SummaryTable(conn, "sales", "region", "amount")
    other = sqlite3.connect(path)

    def on_statement(sql):
        if sql.strip().upper().startswith("BEGIN"):
            other.execute("INSERT INTO sales VALUES ('a', 2.0)")
            other.commit()

    conn.set_trace_callback(on_statement)
    assert st.rebuild() == 1
    conn.set_trace_callback(None)
    assert st.get("a") == (3.0, 2)
    assert st.verify() is True
```
