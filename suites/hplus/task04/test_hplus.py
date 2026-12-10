import pytest
from src.solution import column_mean


def test_rule02_rows_with_non_numeric_value_are_skipped(tmp_path):
    """Rule 2: Rows whose `col` value is non-numeric (cannot be parsed as a float) are skipped"""
    p = tmp_path / "prices.csv"
    p.write_text("item,price\npen,2.5\nink,n/a\npad,3.5\nbox,\n", encoding="utf-8")
    assert column_mean(str(p), "price") == 3.0
    q = tmp_path / "ages.csv"
    q.write_text("age,name\ntwelve,Al\n8,Bo\n1.2.3,Cy\n", encoding="utf-8")
    assert column_mean(str(q), "age") == 8.0


def test_rule04_column_absent_from_header_raises_value_error(tmp_path):
    """Rule 4: absent from the header"""
    p = tmp_path / "weather.csv"
    p.write_text("city,temp\nOslo,4\nRome,18\n", encoding="utf-8")
    for col in ("humidity", "Oslo"):
        with pytest.raises(ValueError):
            column_mean(str(p), col)


def test_rule05_column_with_only_non_numeric_values_raises_value_error(tmp_path):
    """Rule 5: or contains only non-numeric values"""
    p = tmp_path / "amounts.csv"
    p.write_text("id,amount\n1,n/a\n2,-\n3,unknown\n", encoding="utf-8")
    with pytest.raises(ValueError):
        column_mean(str(p), "amount")
    q = tmp_path / "single.csv"
    q.write_text("k,v\nx,abc\n", encoding="utf-8")
    with pytest.raises(ValueError):
        column_mean(str(q), "v")
