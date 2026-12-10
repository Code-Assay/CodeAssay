import os

import pytest

from src.solution import GoldenResult, assert_golden, compare_golden


def test_rule02_compare_golden_returns_a_golden_result(tmp_path):
    """Rule 2: compare_golden(actual: str, golden_path: str, update: bool = False, normalize: bool = True) -> GoldenResult"""
    golden = tmp_path / "report.golden"
    golden.write_text("alpha\n", encoding="utf-8")
    assert isinstance(compare_golden("alpha\n", str(golden)), GoldenResult)
    assert isinstance(compare_golden("beta\n", str(golden)), GoldenResult)
    assert isinstance(compare_golden("gamma\n", str(tmp_path / "fresh.golden"), update=True), GoldenResult)


def test_rule09_golden_file_is_read_as_utf8(tmp_path):
    """Rule 9: Files are read [...] as UTF-8"""
    text = "Grüße, 世界\n"
    golden = tmp_path / "greeting.golden"
    golden.write_bytes(text.encode("utf-8"))
    assert compare_golden(text, str(golden)).matched is True
    assert compare_golden(text, str(golden), normalize=False).matched is True


def test_rule10_golden_file_is_written_as_utf8(tmp_path):
    """Rule 10: and written as UTF-8"""
    created = tmp_path / "created.golden"
    compare_golden("café über\n", str(created), update=True)
    assert created.read_text(encoding="utf-8") == "café über\n"
    rewritten = tmp_path / "rewritten.golden"
    rewritten.write_bytes(b"old\n")
    compare_golden("naïve\n", str(rewritten), update=True)
    assert rewritten.read_text(encoding="utf-8") == "naïve\n"


def test_rule11_raw_comparison_reads_crlf_as_it_is(tmp_path):
    """Rule 11: With normalize False the golden file is read [...] without newline translation, so CRLF line endings are compared as they are"""
    golden = tmp_path / "windows.golden"
    golden.write_bytes(b"first\r\nsecond\r\nthird\r\n")
    assert compare_golden("first\r\nsecond\r\nthird\r\n", str(golden), normalize=False).matched is True
    assert compare_golden("first\nsecond\nthird\n", str(golden), normalize=False).matched is False


def test_rule12_raw_text_is_written_without_newline_translation(tmp_path):
    """Rule 12: With normalize False the golden file is [...] written without newline translation"""
    unix = tmp_path / "unix.golden"
    compare_golden("p\nq\n", str(unix), update=True, normalize=False)
    assert unix.read_bytes() == b"p\nq\n"
    windows = tmp_path / "windows.golden"
    compare_golden("p\r\nq\r\n", str(windows), update=True, normalize=False)
    assert windows.read_bytes() == b"p\r\nq\r\n"
    rewritten = tmp_path / "rewritten.golden"
    rewritten.write_bytes(b"old\r\n")
    compare_golden("new\r\nlines\r\n", str(rewritten), update=True, normalize=False)
    assert rewritten.read_bytes() == b"new\r\nlines\r\n"


def test_rule13_normalized_comparison_reads_crlf_golden_with_universal_newlines(tmp_path):
    """Rule 13: with normalize True the golden file is read with universal newlines"""
    golden = tmp_path / "windows.golden"
    golden.write_bytes(b"first\r\nsecond\r\n")
    assert compare_golden("first\nsecond\n", str(golden), normalize=True).matched is True
    padded = tmp_path / "padded.golden"
    padded.write_bytes(b"k: 1  \r\nm: 2\r\n")
    assert compare_golden("k: 1\nm: 2\n", str(padded), normalize=True).matched is True


def test_rule14_missing_golden_is_created_from_the_normalized_text(tmp_path):
    """Rule 14: If the golden file does not exist: with update True it is created from the normalized actual text"""
    golden = tmp_path / "fresh.golden"
    compare_golden("key: 1  \nvalue: 2\t\n\n\n", str(golden), update=True)
    assert golden.read_text(encoding="utf-8") == "key: 1\nvalue: 2\n"
    other = tmp_path / "other.golden"
    compare_golden("no newline at the end", str(other), update=True)
    assert other.read_text(encoding="utf-8") == "no newline at the end\n"


def test_rule15_missing_golden_is_created_from_the_raw_text_without_normalize(tmp_path):
    """Rule 15: (or the raw text when normalize is False)"""
    golden = tmp_path / "raw.golden"
    compare_golden("key: 1  \nvalue: 2\t\n\n\n", str(golden), update=True, normalize=False)
    assert golden.read_bytes() == b"key: 1  \nvalue: 2\t\n\n\n"
    other = tmp_path / "other.golden"
    compare_golden("no newline at the end", str(other), update=True, normalize=False)
    assert other.read_bytes() == b"no newline at the end"


def test_rule16_created_golden_has_matched_true(tmp_path):
    """Rule 16: it is created [...] and the result has matched True"""
    assert compare_golden("first run\n", str(tmp_path / "a.golden"), update=True).matched is True
    assert compare_golden("raw run  \n", str(tmp_path / "b.golden"), update=True, normalize=False).matched is True


def test_rule17_created_golden_has_created_true(tmp_path):
    """Rule 17: created True"""
    assert compare_golden("first run\n", str(tmp_path / "a.golden"), update=True).created is True
    assert compare_golden("raw run  \n", str(tmp_path / "b.golden"), update=True, normalize=False).created is True


def test_rule18_created_golden_has_updated_false(tmp_path):
    """Rule 18: updated False"""
    assert compare_golden("first run\n", str(tmp_path / "a.golden"), update=True).updated is False
    assert compare_golden("raw run  \n", str(tmp_path / "b.golden"), update=True, normalize=False).updated is False


def test_rule19_created_golden_has_empty_diff(tmp_path):
    """Rule 19: diff []"""
    assert compare_golden("first run\nsecond line\n", str(tmp_path / "a.golden"), update=True).diff == []
    assert compare_golden("raw run  \n", str(tmp_path / "b.golden"), update=True, normalize=False).diff == []


def test_rule21_matching_golden_is_not_written(tmp_path):
    """Rule 21: If the file exists and the texts match, nothing is written"""
    old = 1_500_000_000_000_000_000
    same = tmp_path / "same.golden"
    same.write_bytes(b"alpha\nbeta\n")
    os.utime(same, ns=(old, old))
    before = same.stat().st_mtime_ns
    compare_golden("alpha\nbeta\n", str(same), update=True, normalize=False)
    assert same.read_bytes() == b"alpha\nbeta\n"
    assert same.stat().st_mtime_ns == before
    padded = tmp_path / "padded.golden"
    padded.write_bytes(b"alpha  \nbeta\t\n\n\n")
    compare_golden("alpha\nbeta\n", str(padded), update=True)
    assert padded.read_bytes() == b"alpha  \nbeta\t\n\n\n"


def test_rule28_diff_lines_have_no_line_ending(tmp_path):
    """Rule 28: and lineterm ''"""
    golden = tmp_path / "colors.golden"
    golden.write_text("red\ngreen\nblue\n", encoding="utf-8")
    diff = compare_golden("red\nyellow\nblue\n", str(golden)).diff
    assert diff
    assert not any(line.endswith("\n") for line in diff)


def test_rule34_assertion_message_holds_the_diff_lines(tmp_path):
    """Rule 34: whose message is the diff lines"""
    golden = tmp_path / "colors.golden"
    golden.write_text("red\ngreen\nblue\n", encoding="utf-8")
    diff = compare_golden("red\nyellow\nblue\n", str(golden)).diff
    assert diff
    with pytest.raises(AssertionError) as info:
        assert_golden("red\nyellow\nblue\n", str(golden))
    message = str(info.value)
    for line in diff:
        assert line in message


def test_rule35_assertion_message_joins_the_diff_lines_by_newlines(tmp_path):
    """Rule 35: joined by newlines"""
    golden = tmp_path / "colors.golden"
    golden.write_text("red\ngreen\nblue\n", encoding="utf-8")
    diff = compare_golden("red\nyellow\nblue\n", str(golden)).diff
    with pytest.raises(AssertionError) as info:
        assert_golden("red\nyellow\nblue\n", str(golden))
    assert str(info.value) == "\n".join(diff)


def test_rule36_assert_golden_returns_none_when_the_texts_match(tmp_path):
    """Rule 36: it returns None otherwise"""
    golden = tmp_path / "colors.golden"
    golden.write_text("red\ngreen\n", encoding="utf-8")
    assert assert_golden("red  \ngreen\n\n", str(golden)) is None
    assert assert_golden("red\ngreen\n", str(golden), normalize=False) is None


def test_rule37_actual_that_is_not_a_str_raises_type_error(tmp_path):
    """Rule 37: Non-str actual raises TypeError"""
    golden = tmp_path / "number.golden"
    golden.write_text("42\n", encoding="utf-8")
    for bad in (42, None, ["42"], b"42\n"):
        with pytest.raises(TypeError):
            compare_golden(bad, str(golden))
    with pytest.raises(TypeError):
        compare_golden(42, str(golden), normalize=False)
    with pytest.raises(TypeError):
        assert_golden(42, str(golden))
