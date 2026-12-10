import pytest

from src.solution import run_migrations


def test_rule05_error_holds_the_statement_that_failed(tmp_path):
    """Rule 5: with the failing statement"""
    db = str(tmp_path / "shop.sqlite")
    with pytest.raises(RuntimeError) as excinfo:
        run_migrations(
            db,
            [
                "CREATE TABLE ok (n INT)",
                "INSERT INTO missing_table VALUES (1)",
                "CREATE TABLE later (n INT)",
            ],
        )
    assert "INSERT INTO missing_table VALUES (1)" in str(excinfo.value)
    with pytest.raises(RuntimeError) as excinfo:
        run_migrations(db, ["DROP TABLE nothing_here"])
    assert "DROP TABLE nothing_here" in str(excinfo.value)


def test_rule06_worked_example(tmp_path, monkeypatch):
    '''Rule 6: Example: run_migrations("db.sqlite", ["CREATE TABLE t (id INT)"]) -> 1'''
    monkeypatch.chdir(tmp_path)
    assert run_migrations("db.sqlite", ["CREATE TABLE t (id INT)"]) == 1
