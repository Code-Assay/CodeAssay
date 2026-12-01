# task344: Query Builder with Parameter Binding

## Description

SelectBuilder(table: str) builds a parameterized SQLite SELECT statement through the chained methods columns(*names: str) -> SelectBuilder, where(column: str, op: str, value) -> SelectBuilder, order_by(column: str, direction: str = 'asc') -> SelectBuilder, limit(n: int) -> SelectBuilder, offset(n: int) -> SelectBuilder, and build() -> tuple[str, tuple]. The builder is immutable: every chained method returns a new builder and leaves the one it was called on unchanged, and calling build() twice on the same builder returns equal results. Every identifier (the table and every column name) must match ^[A-Za-z_][A-Za-z0-9_]*$, otherwise the method raises ValueError; identifiers are rendered inside double quotes. columns() with no names renders * and the last columns() call wins. op must be one of =, !=, <, <=, >, >=, LIKE, IN, otherwise where raises ValueError; for IN the value must be a list or tuple with at least one element (ValueError otherwise) and the clause renders one ? placeholder per element inside parentheses; for every other op the clause renders one ? placeholder. Values are never written into the SQL text; they are returned in params in the order their placeholders appear. Several where calls are joined with AND in call order. direction must be 'asc' or 'desc' in any letter case (ValueError otherwise) and is rendered as ASC or DESC; a later order_by replaces an earlier one. limit and offset must be non-negative ints, and bool is rejected (ValueError). build() raises ValueError when an offset was given without a limit. The SQL text is SELECT, the column list or *, FROM, the table, then optionally WHERE with the clauses, ORDER BY with the column and direction, LIMIT ?, and OFFSET ?, in that order, separated by single spaces, and the limit and offset values are appended to params in that order. Example: SelectBuilder('users').columns('id', 'name').where('age', '>=', 18).where('name', 'LIKE', 'a%').order_by('id', 'desc').limit(10).build() returns ('SELECT "id", "name" FROM "users" WHERE "age" >= ? AND "name" LIKE ? ORDER BY "id" DESC LIMIT ?', (18, 'a%', 10)).

## Reference solution (src/solution.py)

```python
import re

_IDENT_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")
_OPS = ("=", "!=", "<", "<=", ">", ">=", "LIKE", "IN")


def _ident(name):
    if not isinstance(name, str) or not _IDENT_RE.match(name):
        raise ValueError(f"invalid SQL identifier: {name!r}")
    return '"' + name + '"'


def _count(n, label):
    if isinstance(n, bool) or not isinstance(n, int) or n < 0:
        raise ValueError(f"{label} must be a non-negative int")
    return n


class SelectBuilder:
    def __init__(self, table, cols=(), where=(), order=None, limit=None, offset=None):
        self._table = _ident(table)
        self._cols = tuple(cols)
        self._where = tuple(where)
        self._order = order
        self._limit = limit
        self._offset = offset

    def _copy(self, **changes):
        state = {"cols": self._cols, "where": self._where, "order": self._order,
                 "limit": self._limit, "offset": self._offset}
        state.update(changes)
        clone = SelectBuilder.__new__(SelectBuilder)
        clone._table = self._table
        clone._cols, clone._where, clone._order = state["cols"], state["where"], state["order"]
        clone._limit, clone._offset = state["limit"], state["offset"]
        return clone

    def columns(self, *names):
        return self._copy(cols=tuple(_ident(n) for n in names))

    def where(self, column, op, value):
        col = _ident(column)
        if op not in _OPS:
            raise ValueError(f"unsupported operator: {op!r}")
        if op == "IN":
            if not isinstance(value, (list, tuple)) or len(value) == 0:
                raise ValueError("IN requires a non-empty list or tuple")
            clause = f"{col} IN ({', '.join('?' for _ in value)})"
            params = tuple(value)
        else:
            clause = f"{col} {op} ?"
            params = (value,)
        return self._copy(where=self._where + ((clause, params),))

    def order_by(self, column, direction="asc"):
        col = _ident(column)
        if not isinstance(direction, str) or direction.upper() not in ("ASC", "DESC"):
            raise ValueError("direction must be asc or desc")
        return self._copy(order=(col, direction.upper()))

    def limit(self, n):
        return self._copy(limit=_count(n, "limit"))

    def offset(self, n):
        return self._copy(offset=_count(n, "offset"))

    def build(self):
        if self._offset is not None and self._limit is None:
            raise ValueError("offset requires a limit")
        sql = f"SELECT {', '.join(self._cols) or '*'} FROM {self._table}"
        params = []
        if self._where:
            sql += " WHERE " + " AND ".join(clause for clause, _ in self._where)
            for _, values in self._where:
                params.extend(values)
        if self._order is not None:
            sql += f" ORDER BY {self._order[0]} {self._order[1]}"
        if self._limit is not None:
            sql += " LIMIT ?"
            params.append(self._limit)
        if self._offset is not None:
            sql += " OFFSET ?"
            params.append(self._offset)
        return sql, tuple(params)
```

## Full test suite (tests/test_solution.py)

```python
import sqlite3

import pytest

from src.solution import SelectBuilder


def make_conn():
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE users (id INTEGER PRIMARY KEY, name TEXT, age INTEGER)")
    conn.executemany(
        "INSERT INTO users VALUES (?, ?, ?)",
        [(1, "ann", 17), (2, "abe", 30), (3, "bob", 40), (4, "amy", 18)],
    )
    conn.commit()
    return conn


def test_worked_example():
    sql, params = (
        SelectBuilder("users")
        .columns("id", "name")
        .where("age", ">=", 18)
        .where("name", "LIKE", "a%")
        .order_by("id", "desc")
        .limit(10)
        .build()
    )
    assert sql == (
        'SELECT "id", "name" FROM "users" WHERE "age" >= ? AND "name" LIKE ? '
        'ORDER BY "id" DESC LIMIT ?'
    )
    assert params == (18, "a%", 10)
    assert make_conn().execute(sql, params).fetchall() == [(4, "amy"), (2, "abe")]


def test_no_columns_renders_star_and_no_clauses():
    assert SelectBuilder("users").build() == ('SELECT * FROM "users"', ())
    assert SelectBuilder("users").columns().build() == ('SELECT * FROM "users"', ())


def test_in_renders_one_placeholder_per_element():
    sql, params = SelectBuilder("users").where("id", "IN", [3, 1]).build()
    assert sql == 'SELECT * FROM "users" WHERE "id" IN (?, ?)'
    assert params == (3, 1)
    sql1, params1 = SelectBuilder("users").columns("id").where("id", "IN", (2,)).build()
    assert sql1 == 'SELECT "id" FROM "users" WHERE "id" IN (?)'
    assert make_conn().execute(sql1, params1).fetchall() == [(2,)]


def test_empty_in_raises_value_error():
    with pytest.raises(ValueError):
        SelectBuilder("users").where("id", "IN", [])
    with pytest.raises(ValueError):
        SelectBuilder("users").where("id", "IN", ())
    with pytest.raises(ValueError):
        SelectBuilder("users").where("id", "IN", 5)


def test_injection_in_identifiers_raises_value_error():
    with pytest.raises(ValueError):
        SelectBuilder("users; DROP TABLE x")
    with pytest.raises(ValueError):
        SelectBuilder("users").columns("id", 'name" FROM x; --')
    with pytest.raises(ValueError):
        SelectBuilder("users").where("age = 1 OR 1", "=", 1)
    with pytest.raises(ValueError):
        SelectBuilder("users").order_by("id; DROP TABLE users")
    with pytest.raises(ValueError):
        SelectBuilder(123)


def test_offset_without_limit_raises_at_build():
    builder = SelectBuilder("users").offset(5)
    with pytest.raises(ValueError):
        builder.build()
    sql, params = builder.limit(2).build()
    assert sql == 'SELECT * FROM "users" LIMIT ? OFFSET ?'
    assert params == (2, 5)


def test_builder_is_immutable_and_build_is_repeatable():
    base = SelectBuilder("users").columns("id")
    filtered = base.where("age", ">", 20)
    ordered = filtered.order_by("id")
    assert base.build() == ('SELECT "id" FROM "users"', ())
    assert filtered.build() == ('SELECT "id" FROM "users" WHERE "age" > ?', (20,))
    assert ordered.build() == ('SELECT "id" FROM "users" WHERE "age" > ? ORDER BY "id" ASC', (20,))
    assert ordered.build() == ordered.build()
    assert base.columns("name").build() == ('SELECT "name" FROM "users"', ())
    assert base.build() == ('SELECT "id" FROM "users"', ())


def test_limit_and_offset_boundaries_and_bool_rejection():
    assert SelectBuilder("users").limit(0).build() == ('SELECT * FROM "users" LIMIT ?', (0,))
    assert SelectBuilder("users").limit(1).offset(0).build() == (
        'SELECT * FROM "users" LIMIT ? OFFSET ?', (1, 0)
    )
    for bad in (-1, True, False, 2.0, "3", None):
        with pytest.raises(ValueError):
            SelectBuilder("users").limit(bad)
        with pytest.raises(ValueError):
            SelectBuilder("users").offset(bad)


def test_direction_is_case_insensitive_default_asc_and_replaced():
    assert SelectBuilder("users").order_by("id").build()[0].endswith('ORDER BY "id" ASC')
    assert SelectBuilder("users").order_by("id", "DeSc").build()[0].endswith('ORDER BY "id" DESC')
    sql, _ = SelectBuilder("users").order_by("id", "desc").order_by("name", "asc").build()
    assert sql == 'SELECT * FROM "users" ORDER BY "name" ASC'


def test_bad_direction_and_bad_operator_raise_value_error():
    with pytest.raises(ValueError):
        SelectBuilder("users").order_by("id", "up")
    with pytest.raises(ValueError):
        SelectBuilder("users").order_by("id", None)
    with pytest.raises(ValueError):
        SelectBuilder("users").where("id", "==", 1)
    with pytest.raises(ValueError):
        SelectBuilder("users").where("id", "in", [1])
    with pytest.raises(ValueError):
        SelectBuilder("users").where("name", "= 1 OR 1 =", 1)


def test_every_operator_renders_a_placeholder_and_binds_the_value():
    conn = make_conn()
    expect = {"=": [2], "!=": [1, 3, 4], "<": [1, 4], "<=": [1, 2, 4], ">": [3], ">=": [2, 3]}
    for op, ids in expect.items():
        sql, params = SelectBuilder("users").columns("id").where("age", op, 30).order_by("id").build()
        assert sql == f'SELECT "id" FROM "users" WHERE "age" {op} ? ORDER BY "id" ASC'
        assert params == (30,)
        assert [r[0] for r in conn.execute(sql, params)] == ids
    evil = "x' OR '1'='1"
    sql, params = SelectBuilder("users").where("name", "=", evil).build()
    assert evil not in sql
    assert params == (evil,)
    assert conn.execute(sql, params).fetchall() == []


def test_multiple_where_calls_join_with_and_in_call_order():
    sql, params = (
        SelectBuilder("users")
        .where("age", ">=", 18)
        .where("id", "IN", [1, 2, 3])
        .where("name", "!=", "bob")
        .limit(5)
        .offset(1)
        .build()
    )
    assert sql == (
        'SELECT * FROM "users" WHERE "age" >= ? AND "id" IN (?, ?, ?) AND "name" != ? '
        'LIMIT ? OFFSET ?'
    )
    assert params == (18, 1, 2, 3, "bob", 5, 1)
    assert make_conn().execute(sql, params).fetchall() == []
    sql2, params2 = SelectBuilder("users").columns("id").where("age", ">=", 18).where("id", "IN", [1, 2, 3]).where("name", "!=", "bob").limit(5).build()
    assert make_conn().execute(sql2, params2).fetchall() == [(2,)]
```
