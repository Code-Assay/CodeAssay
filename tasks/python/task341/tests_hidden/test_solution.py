import os

import pytest

from src.solution import GoldenResult, assert_golden, compare_golden


def test_worked_example(tmp_path):
    golden = tmp_path / "g.txt"
    golden.write_text("a\n", encoding="utf-8")
    assert compare_golden("a \n", str(golden)).matched is True
    result = compare_golden("a \n", str(golden), normalize=False)
    assert result.matched is False
    assert "-a" in result.diff and "+a " in result.diff


def test_missing_golden_without_update_raises(tmp_path):
    with pytest.raises(FileNotFoundError):
        compare_golden("x", str(tmp_path / "missing.txt"))


def test_difference_is_reported_with_unified_diff_headers(tmp_path):
    golden = tmp_path / "g.txt"
    golden.write_text("one\ntwo\n", encoding="utf-8")
    result = compare_golden("one\nthree\n", str(golden))
    assert result.matched is False and result.updated is False
    assert result.diff[0].startswith("--- golden") and result.diff[1].startswith("+++ actual")
    assert "-two" in result.diff and "+three" in result.diff
    assert golden.read_text(encoding="utf-8") == "one\ntwo\n"


def test_update_rewrites_differing_file(tmp_path):
    golden = tmp_path / "g.txt"
    golden.write_text("old\n", encoding="utf-8")
    result = compare_golden("new\n", str(golden), update=True)
    assert result.updated is True and result.matched is False and result.created is False
    assert golden.read_text(encoding="utf-8") == "new\n"


def test_normalization_rules(tmp_path):
    golden = tmp_path / "g.txt"
    golden.write_text("x\t \ny", encoding="utf-8")
    assert compare_golden("x\ny\n\n", str(golden)).matched is True
    assert compare_golden("", str(golden)).matched is False


def test_golden_result_attributes_and_repr():
    result = GoldenResult(True, [], created=True)
    assert (result.matched, result.diff, result.created, result.updated) == (True, [], True, False)
    assert "matched=True" in repr(result)


def test_default_normalize_ignores_trailing_whitespace(tmp_path):
    golden = tmp_path / "out.golden"
    golden.write_text("line one  \nline two\t\n\n", encoding="utf-8")
    result = compare_golden("line one\nline two", str(golden))
    assert result.matched is True and result.diff == []
    assert_golden("line one\nline two", str(golden))
    with pytest.raises(AssertionError):
        assert_golden("line one\nline two", str(golden), normalize=False)


def test_whitespace_only_text_normalizes_to_empty(tmp_path):
    golden = tmp_path / "g.txt"
    golden.write_text("", encoding="utf-8")
    assert compare_golden(" \t\n\n", str(golden)).matched is True
    result = compare_golden("\n \n", str(golden), update=True)
    assert result.matched is True and result.updated is False
    assert golden.read_text(encoding="utf-8") == ""
