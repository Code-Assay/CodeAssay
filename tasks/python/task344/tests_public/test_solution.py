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


def test_no_columns_renders_star_and_no_clauses():
    assert SelectBuilder("users").build() == ('SELECT * FROM "users"', ())
    assert SelectBuilder("users").columns().build() == ('SELECT * FROM "users"', ())


def test_empty_in_raises_value_error():
    with pytest.raises(ValueError):
        SelectBuilder("users").where("id", "IN", [])
    with pytest.raises(ValueError):
        SelectBuilder("users").where("id", "IN", ())
    with pytest.raises(ValueError):
        SelectBuilder("users").where("id", "IN", 5)


def test_offset_without_limit_raises_at_build():
    builder = SelectBuilder("users").offset(5)
    with pytest.raises(ValueError):
        builder.build()
    sql, params = builder.limit(2).build()
    assert sql == 'SELECT * FROM "users" LIMIT ? OFFSET ?'
    assert params == (2, 5)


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
