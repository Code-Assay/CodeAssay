import pytest

from src.solution import infer_schema


def csv_file(tmp_path, *lines):
    p = tmp_path / "data.csv"
    p.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return str(p)


def col(t, nulls, unique):
    return {"type": t, "nulls": nulls, "unique": unique}


def test_int_float_and_str_columns(tmp_path):
    p = csv_file(tmp_path, "a,b,c", "1,2.0,x", "-2,3,y", "+3,-4.5,x")
    assert infer_schema(p) == {"a": col("int", 0, 3), "b": col("float", 0, 3), "c": col("str", 0, 2)}


def test_empty_file_raises(tmp_path):
    p = tmp_path / "empty.csv"
    p.write_bytes(b"")
    with pytest.raises(ValueError):
        infer_schema(str(p))


def test_sample_rows_below_one_raises(tmp_path):
    p = csv_file(tmp_path, "a", "1")
    with pytest.raises(ValueError):
        infer_schema(p, sample_rows=0)
    with pytest.raises(ValueError):
        infer_schema(p, sample_rows=-3)
    assert infer_schema(p, sample_rows=None) == {"a": col("int", 0, 1)}


def test_short_rows_count_missing_as_null_and_extra_cells_ignored(tmp_path):
    p = csv_file(tmp_path, "a,b,c", "1,2", "3,4,5,6", "7")
    assert infer_schema(p) == {"a": col("int", 0, 3), "b": col("int", 1, 2), "c": col("int", 2, 1)}


def test_bool_versus_int_preference(tmp_path):
    p = csv_file(tmp_path, "a,b,c", "1,TRUE,1", "0,No,true", "1,yes,0")
    assert infer_schema(p) == {"a": col("int", 0, 2), "b": col("bool", 0, 3), "c": col("str", 0, 3)}


def test_date_column_and_blank_lines_skipped(tmp_path):
    p = csv_file(tmp_path, "d,e", "2024-01-31,2024-13-01", "", "2023-12-01,2024-01-01", "")
    assert infer_schema(p) == {"d": col("date", 0, 2), "e": col("str", 0, 2)}
    assert infer_schema(p, sample_rows=2) == {"d": col("date", 0, 2), "e": col("str", 0, 2)}
