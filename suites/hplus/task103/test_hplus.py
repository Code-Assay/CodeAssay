from src.solution import QueryBuilder


def test_rule02_select_sets_the_columns():
    """Rule 2: select(*columns) sets the selected columns"""
    sql, _ = QueryBuilder("books").select("title").build()
    assert sql.startswith("SELECT title FROM books")
    sql, _ = QueryBuilder("books").select("title", "year").build()
    assert sql.startswith("SELECT title, year FROM books")


def test_rule08_build_returns_a_tuple_of_str_and_list():
    """Rule 8: build() -> tuple[str, list]"""
    out = QueryBuilder("events").where("kind", "click").build()
    assert isinstance(out, tuple)
    assert len(out) == 2
    assert isinstance(out[0], str)
    assert isinstance(out[1], list)


def test_rule09_params_keep_the_order_of_the_bound_values():
    """Rule 9: params is the ordered list of those values"""
    _, params = QueryBuilder("items").where("color", "red").where("size", 7).build()
    assert params == ["red", 7]
    _, params = QueryBuilder("items").where("a", 3).where("b", 1).where("c", 2).build()
    assert params == [3, 1, 2]


def test_rule10_where_calls_are_joined_with_and():
    '''Rule 10: Multiple where() calls are joined with " AND "'''
    sql, _ = QueryBuilder("trips").where("city", "Oslo").where("year", 2020).build()
    assert "city = ? AND year = ?" in sql
    sql, _ = QueryBuilder("trips").where("a", 1).where("b", 2).where("c", 3).build()
    assert "a = ? AND b = ? AND c = ?" in sql


def test_rule11_worked_example():
    '''Rule 11: Example: QueryBuilder("users").select("id", "name").where("active", True).build() -> ("SELECT id, name FROM users WHERE active = ?", [True])'''
    result = QueryBuilder("users").select("id", "name").where("active", True).build()
    assert result == ("SELECT id, name FROM users WHERE active = ?", [True])
