import pytest

from src.solution import infer_schema


def csv_file(tmp_path, *lines):
    p = tmp_path / "data.csv"
    p.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return str(p)


def col(t, nulls, unique):
    return {"type": t, "nulls": nulls, "unique": unique}


def test_example_from_description(tmp_path):
    p = csv_file(tmp_path, "id,price,active,when,name", "1,1.5,true,2024-01-02,ann", "2,NA,no,2024-02-03,")
    assert infer_schema(p) == {
        "id": col("int", 0, 2),
        "price": col("float", 1, 1),
        "active": col("bool", 0, 2),
        "when": col("date", 0, 2),
        "name": col("str", 1, 1),
    }


def test_int_float_and_str_columns(tmp_path):
    p = csv_file(tmp_path, "a,b,c", "1,2.0,x", "-2,3,y", "+3,-4.5,x")
    assert infer_schema(p) == {"a": col("int", 0, 3), "b": col("float", 0, 3), "c": col("str", 0, 2)}


def test_header_only_gives_str_columns(tmp_path):
    p = csv_file(tmp_path, "a,b")
    assert infer_schema(p) == {"a": col("str", 0, 0), "b": col("str", 0, 0)}


def test_empty_file_raises(tmp_path):
    p = tmp_path / "empty.csv"
    p.write_bytes(b"")
    with pytest.raises(ValueError):
        infer_schema(str(p))


def test_duplicate_header_raises(tmp_path):
    p = csv_file(tmp_path, "a,b,a", "1,2,3")
    with pytest.raises(ValueError):
        infer_schema(p)


def test_sample_rows_below_one_raises(tmp_path):
    p = csv_file(tmp_path, "a", "1")
    with pytest.raises(ValueError):
        infer_schema(p, sample_rows=0)
    with pytest.raises(ValueError):
        infer_schema(p, sample_rows=-3)
    assert infer_schema(p, sample_rows=None) == {"a": col("int", 0, 1)}


def test_sample_rows_boundary(tmp_path):
    p = csv_file(tmp_path, "a", "1", "2", "x")
    assert infer_schema(p, sample_rows=2) == {"a": col("int", 0, 2)}
    assert infer_schema(p, sample_rows=3) == {"a": col("str", 0, 3)}
    assert infer_schema(p, sample_rows=1) == {"a": col("int", 0, 1)}
    assert infer_schema(p, sample_rows=50) == {"a": col("str", 0, 3)}


def test_short_rows_count_missing_as_null_and_extra_cells_ignored(tmp_path):
    p = csv_file(tmp_path, "a,b,c", "1,2", "3,4,5,6", "7")
    assert infer_schema(p) == {"a": col("int", 0, 3), "b": col("int", 1, 2), "c": col("int", 2, 1)}


def test_all_null_column_and_custom_null_values(tmp_path):
    p = csv_file(tmp_path, "a,b", "-,", "-,", "-,x")
    assert infer_schema(p) == {"a": col("str", 0, 1), "b": col("str", 2, 1)}
    assert infer_schema(p, null_values=("-",)) == {"a": col("str", 3, 0), "b": col("str", 0, 2)}
    assert infer_schema(p, null_values=("-", "")) == {"a": col("str", 3, 0), "b": col("str", 2, 1)}


def test_bool_versus_int_preference(tmp_path):
    p = csv_file(tmp_path, "a,b,c", "1,TRUE,1", "0,No,true", "1,yes,0")
    assert infer_schema(p) == {"a": col("int", 0, 2), "b": col("bool", 0, 3), "c": col("str", 0, 3)}


def test_float_forms(tmp_path):
    p = csv_file(tmp_path, "a,b,c,d", "1e3,inf,1_000,1.5", ".5,2.0,2,2", "3.,3,3, 4", "-2E-2,4,4,4")
    schema = infer_schema(p)
    assert schema["a"] == col("float", 0, 4)
    assert schema["b"] == col("str", 0, 4)
    assert schema["c"] == col("str", 0, 4)
    assert schema["d"] == col("str", 0, 4)


def test_date_column_and_blank_lines_skipped(tmp_path):
    p = csv_file(tmp_path, "d,e", "2024-01-31,2024-13-01", "", "2023-12-01,2024-01-01", "")
    assert infer_schema(p) == {"d": col("date", 0, 2), "e": col("str", 0, 2)}
    assert infer_schema(p, sample_rows=2) == {"d": col("date", 0, 2), "e": col("str", 0, 2)}


def test_blank_first_line_counts_as_no_header(tmp_path):
    p = tmp_path / "blank.csv"
    p.write_text("\nid\n1\n", encoding="utf-8")
    with pytest.raises(ValueError):
        infer_schema(str(p))
