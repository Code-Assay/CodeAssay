import os

import pytest

from src.solution import GoldenResult, assert_golden, compare_golden


def test_matching_file_is_not_rewritten(tmp_path):
    golden = tmp_path / "g.txt"
    golden.write_text("same\n", encoding="utf-8")
    os.utime(golden, ns=(1_000_000_000, 1_000_000_000))
    before = golden.stat().st_mtime_ns
    result = compare_golden("same\n", str(golden), update=True)
    assert result.matched and not result.updated and not result.created
    assert golden.stat().st_mtime_ns == before


def test_missing_golden_with_update_creates_normalized_file(tmp_path):
    golden = tmp_path / "new.txt"
    result = compare_golden("line \n\n\n", str(golden), update=True)
    assert result.created is True and result.matched is True and result.diff == []
    assert golden.read_text(encoding="utf-8") == "line\n"


def test_non_str_actual_raises_type_error(tmp_path):
    with pytest.raises(TypeError):
        compare_golden(b"x", str(tmp_path / "g.txt"))


def test_assert_golden_raises_with_diff_message(tmp_path):
    golden = tmp_path / "g.txt"
    golden.write_text("a\n", encoding="utf-8")
    with pytest.raises(AssertionError) as info:
        assert_golden("b\n", str(golden))
    assert "-a" in str(info.value) and "+b" in str(info.value)
    assert assert_golden("a\n", str(golden)) is None


def test_empty_texts(tmp_path):
    golden = tmp_path / "g.txt"
    golden.write_text("", encoding="utf-8")
    assert compare_golden("", str(golden)).matched is True
    assert compare_golden("\n\n", str(golden)).matched is True
    assert compare_golden("\n", str(golden), normalize=False).matched is False


def test_unicode_round_trip(tmp_path):
    golden = tmp_path / "g.txt"
    result = compare_golden("héllo\n", str(golden), update=True)
    assert result.created
    assert compare_golden("héllo\n", str(golden)).matched is True


def test_raw_comparison_preserves_crlf_line_endings(tmp_path):
    golden = tmp_path / "g.txt"
    golden.write_bytes(b"a\r\nb\r\n")
    assert compare_golden("a\r\nb\r\n", str(golden), normalize=False).matched is True
    assert compare_golden("a\nb\n", str(golden), normalize=False).matched is False
    created = tmp_path / "new.txt"
    compare_golden("x\r\n", str(created), update=True, normalize=False)
    assert created.read_bytes() == b"x\r\n"
