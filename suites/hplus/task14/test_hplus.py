import pytest

from src.solution import dedupe_csv


def test_rule05_key_column_absent_from_header_raises_key_error(tmp_path):
    """Rule 5: Raises KeyError if the `key` column is absent from the header"""
    src = tmp_path / "people.csv"
    dst = tmp_path / "people_out.csv"
    src.write_text("name,email\nann,a@x.org\nbob,b@x.org\nann,c@x.org\n", encoding="utf-8")
    with pytest.raises(KeyError):
        dedupe_csv(str(src), str(dst), "phone")
    src = tmp_path / "header_only.csv"
    src.write_text("name,email\n", encoding="utf-8")
    with pytest.raises(KeyError):
        dedupe_csv(str(src), str(tmp_path / "header_only_out.csv"), "phone")
    src = tmp_path / "value_only.csv"
    src.write_text("name,city\nphone,oslo\n", encoding="utf-8")
    with pytest.raises(KeyError):
        dedupe_csv(str(src), str(tmp_path / "value_only_out.csv"), "phone")
