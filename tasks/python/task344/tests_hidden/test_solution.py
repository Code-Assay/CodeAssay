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


def test_in_renders_one_placeholder_per_element():
    sql, params = SelectBuilder("users").where("id", "IN", [3, 1]).build()
    assert sql == 'SELECT * FROM "users" WHERE "id" IN (?, ?)'
    assert params == (3, 1)
    sql1, params1 = SelectBuilder("users").columns("id").where("id", "IN", (2,)).build()
    assert sql1 == 'SELECT "id" FROM "users" WHERE "id" IN (?)'
    assert make_conn().execute(sql1, params1).fetchall() == [(2,)]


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


def test_direction_is_case_insensitive_default_asc_and_replaced():
    assert SelectBuilder("users").order_by("id").build()[0].endswith('ORDER BY "id" ASC')
    assert SelectBuilder("users").order_by("id", "DeSc").build()[0].endswith('ORDER BY "id" DESC')
    sql, _ = SelectBuilder("users").order_by("id", "desc").order_by("name", "asc").build()
    assert sql == 'SELECT * FROM "users" ORDER BY "name" ASC'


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
