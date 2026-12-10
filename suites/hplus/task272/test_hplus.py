import pytest

from src.solution import infer_schema


def write_csv(tmp_path, text):
    p = tmp_path / "table.csv"
    p.write_bytes(text.encode("utf-8"))
    return str(p)


def col(t, nulls, unique):
    return {"type": t, "nulls": nulls, "unique": unique}


def test_rule01_names_and_cells_outside_ascii_are_read_as_utf8(tmp_path):
    """Rule 1: reads the UTF-8 CSV file at path"""
    p = write_csv(tmp_path, "prénom,âge\nzoë,31\nrené,NA\n")
    assert infer_schema(p) == {"prénom": col("str", 0, 2), "âge": col("int", 1, 1)}
    p = write_csv(tmp_path, "город\nМосква\n")
    assert list(infer_schema(p)) == ["город"]


def test_rule02_quoted_cells_are_read_as_csv_reader_reads_them(tmp_path):
    """Rule 2: with csv.reader"""
    p = write_csv(tmp_path, 'name,qty\n"Smith, J",3\n"Doe, A",4\n"say ""hi""",NA\n')
    assert infer_schema(p) == {"name": col("str", 0, 3), "qty": col("int", 1, 2)}
    p = write_csv(tmp_path, '"a,b",c\n"12",x\n"-7",y\n')
    assert infer_schema(p) == {"a,b": col("int", 0, 2), "c": col("str", 0, 2)}


def test_rule04_keys_follow_the_order_of_the_header(tmp_path):
    """Rule 4: in header order"""
    p = write_csv(tmp_path, "zeta,alpha,mid\n1,2,3\n")
    assert list(infer_schema(p)) == ["zeta", "alpha", "mid"]
    p = write_csv(tmp_path, "b,a,d,c\n")
    assert list(infer_schema(p)) == ["b", "a", "d", "c"]


def test_rule05_sample_rows_of_zero_or_less_raises_value_error(tmp_path):
    """Rule 5: sample_rows < 1 raises ValueError"""
    p = write_csv(tmp_path, "k,v\nx,1\ny,2\nz,3\n")
    for bad in (0, -1, -20):
        with pytest.raises(ValueError):
            infer_schema(p, sample_rows=bad)


def test_rule07_file_of_zero_bytes_raises_value_error(tmp_path):
    """Rule 7: A file with no header row raises ValueError (an empty file"""
    p = write_csv(tmp_path, "")
    with pytest.raises(ValueError):
        infer_schema(p)
    with pytest.raises(ValueError):
        infer_schema(p, sample_rows=4)


def test_rule10_blank_lines_between_rows_add_no_nulls(tmp_path):
    """Rule 10: a row with no cells at all (a blank line) is skipped"""
    p = write_csv(tmp_path, "k,v\n\nx,1\n\n\ny,2\n\n")
    assert infer_schema(p) == {"k": col("str", 0, 2), "v": col("int", 0, 2)}


def test_rule11_blank_lines_do_not_use_up_sample_rows(tmp_path):
    """Rule 11: and not counted"""
    p = write_csv(tmp_path, "k,v\n\n\np,1\n\nq,2\n\nr,x\n")
    assert infer_schema(p, sample_rows=1) == {"k": col("str", 0, 1), "v": col("int", 0, 1)}
    assert infer_schema(p, sample_rows=2) == {"k": col("str", 0, 2), "v": col("int", 0, 2)}
    assert infer_schema(p, sample_rows=3) == {"k": col("str", 0, 3), "v": col("str", 0, 3)}


def test_rule13_missing_cells_of_short_rows_are_null(tmp_path):
    """Rule 13: the cell for column i is null when the row has fewer than i + 1 cells"""
    p = write_csv(tmp_path, "w,x,y,z\np\nq,r\ns,t,u\n")
    assert infer_schema(p) == {"w": col("str", 0, 3), "x": col("str", 1, 2), "y": col("str", 2, 1), "z": col("str", 3, 0)}


def test_rule15_cells_that_differ_from_a_null_value_in_case_are_not_null(tmp_path):
    """Rule 15: exactly one of null_values"""
    p = write_csv(tmp_path, "a,b\nna,NULL\nNa,Null\nNA,null\n")
    assert infer_schema(p) == {"a": col("str", 1, 2), "b": col("str", 1, 2)}
    assert infer_schema(p, null_values=("na",)) == {"a": col("str", 1, 2), "b": col("str", 0, 3)}


def test_rule16_cells_after_the_last_header_column_are_ignored(tmp_path):
    """Rule 16: cells beyond the header length are ignored"""
    p = write_csv(tmp_path, "m,n\n1,2,zzz\n3,4,,NA,extra\n5,6\n")
    assert infer_schema(p) == {"m": col("int", 0, 3), "n": col("int", 0, 3)}


def test_rule19_strings_that_differ_in_case_or_in_the_spelling_of_a_number_are_distinct(tmp_path):
    """Rule 19: compared exactly"""
    p = write_csv(tmp_path, "name,num\nAnn,1\nann,01\nANN,+1\nAnn,1\n")
    schema = infer_schema(p)
    assert schema["name"]["unique"] == 3
    assert schema["num"]["unique"] == 3


def test_rule25_bool_words_in_upper_or_mixed_case_give_bool(tmp_path):
    """Rule 25: lowercased"""
    p = write_csv(tmp_path, "flag,other\nTrue,YES\nFALSE,nO\nYes,False\nfalse,tRUE\n")
    schema = infer_schema(p)
    assert schema["flag"]["type"] == "bool"
    assert schema["other"]["type"] == "bool"


def test_rule26_values_that_do_not_have_the_stated_pattern_are_not_dates(tmp_path):
    """Rule 26: else 'date' when every value matches [0-9]{4}-[0-9]{2}-[0-9]{2}"""
    p = write_csv(tmp_path, "d,w\n2024-01-31,2024-W05-2\n20231201,2024-01-01\n")
    schema = infer_schema(p)
    assert schema["d"]["type"] == "str"
    assert schema["w"]["type"] == "str"


def test_rule27_days_that_do_not_exist_are_not_dates(tmp_path):
    """Rule 27: and datetime.date.fromisoformat accepts it"""
    p = write_csv(tmp_path, "a,b,c\n2023-02-29,2024-04-31,2024-00-10\n2024-02-29,2024-04-30,2024-01-10\n")
    schema = infer_schema(p)
    assert schema["a"]["type"] == "str"
    assert schema["b"]["type"] == "str"
    assert schema["c"]["type"] == "str"
