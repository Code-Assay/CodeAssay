# task341: Golden File Comparator

## Description

Implement class GoldenResult with the attributes matched (bool), diff (list[str]), created (bool), and updated (bool); compare_golden(actual: str, golden_path: str, update: bool = False, normalize: bool = True) -> GoldenResult; and assert_golden(actual: str, golden_path: str, update: bool = False, normalize: bool = True) -> None. When normalize is True, both actual and the golden text are normalized before comparison: trailing spaces and tabs are removed from every line, and the text ends with exactly one newline; a text that is empty or holds only spaces, tabs, and newlines becomes empty. Files are read and written as UTF-8. With normalize False the golden file is read and written without newline translation, so CRLF line endings are compared as they are; with normalize True the golden file is read with universal newlines. If the golden file does not exist: with update True it is created from the normalized actual text (or the raw text when normalize is False) and the result has matched True, created True, updated False, diff []; with update False FileNotFoundError is raised. If the file exists and the texts match, nothing is written and the result has matched True and empty diff. If they differ, diff holds the lines of difflib.unified_diff over the golden lines and the actual lines with fromfile 'golden', tofile 'actual', and lineterm ''; matched is False, and with update True the file is rewritten with the actual text and updated is True, otherwise updated is False. A matching file is never rewritten (its modification time is unchanged). assert_golden calls compare_golden and raises AssertionError whose message is the diff lines joined by newlines when matched is False; it returns None otherwise. Non-str actual raises TypeError. Example: comparing 'a \n' against a golden file holding 'a\n' with normalize True gives matched True; with normalize False it gives matched False and a diff containing '-a' and '+a '.

## Reference solution (src/solution.py)

```python
import difflib
import os


class GoldenResult:
    def __init__(self, matched: bool, diff: list, created: bool = False, updated: bool = False) -> None:
        self.matched = matched
        self.diff = diff
        self.created = created
        self.updated = updated

    def __repr__(self) -> str:
        return f"GoldenResult(matched={self.matched}, created={self.created}, updated={self.updated})"


def _normalize(text: str) -> str:
    lines = [line.rstrip(" \t") for line in text.split("\n")]
    cleaned = "\n".join(lines)
    if cleaned == "" or cleaned.strip("\n") == "":
        return ""
    return cleaned.rstrip("\n") + "\n"


def compare_golden(actual: str, golden_path: str, update: bool = False, normalize: bool = True) -> GoldenResult:
    if not isinstance(actual, str):
        raise TypeError("actual must be a str")
    wanted = _normalize(actual) if normalize else actual
    if not os.path.exists(golden_path):
        if not update:
            raise FileNotFoundError(golden_path)
        with open(golden_path, "w", encoding="utf-8", newline="") as fh:
            fh.write(wanted)
        return GoldenResult(True, [], created=True)
    with open(golden_path, "r", encoding="utf-8", newline=None if normalize else "") as fh:
        golden = fh.read()
    if normalize:
        golden = _normalize(golden)
    if golden == wanted:
        return GoldenResult(True, [])
    diff = list(difflib.unified_diff(golden.splitlines(), wanted.splitlines(),
                                     fromfile="golden", tofile="actual", lineterm=""))
    if update:
        with open(golden_path, "w", encoding="utf-8", newline="") as fh:
            fh.write(wanted)
        return GoldenResult(False, diff, updated=True)
    return GoldenResult(False, diff)


def assert_golden(actual: str, golden_path: str, update: bool = False, normalize: bool = True) -> None:
    result = compare_golden(actual, golden_path, update, normalize)
    if not result.matched:
        raise AssertionError("\n".join(result.diff))
    return None
```

## Full test suite (tests/test_solution.py)

```python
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


def test_matching_file_is_not_rewritten(tmp_path):
    golden = tmp_path / "g.txt"
    golden.write_text("same\n", encoding="utf-8")
    os.utime(golden, ns=(1_000_000_000, 1_000_000_000))
    before = golden.stat().st_mtime_ns
    result = compare_golden("same\n", str(golden), update=True)
    assert result.matched and not result.updated and not result.created
    assert golden.stat().st_mtime_ns == before


def test_missing_golden_without_update_raises(tmp_path):
    with pytest.raises(FileNotFoundError):
        compare_golden("x", str(tmp_path / "missing.txt"))


def test_missing_golden_with_update_creates_normalized_file(tmp_path):
    golden = tmp_path / "new.txt"
    result = compare_golden("line \n\n\n", str(golden), update=True)
    assert result.created is True and result.matched is True and result.diff == []
    assert golden.read_text(encoding="utf-8") == "line\n"


def test_difference_is_reported_with_unified_diff_headers(tmp_path):
    golden = tmp_path / "g.txt"
    golden.write_text("one\ntwo\n", encoding="utf-8")
    result = compare_golden("one\nthree\n", str(golden))
    assert result.matched is False and result.updated is False
    assert result.diff[0].startswith("--- golden") and result.diff[1].startswith("+++ actual")
    assert "-two" in result.diff and "+three" in result.diff
    assert golden.read_text(encoding="utf-8") == "one\ntwo\n"


def test_non_str_actual_raises_type_error(tmp_path):
    with pytest.raises(TypeError):
        compare_golden(b"x", str(tmp_path / "g.txt"))


def test_update_rewrites_differing_file(tmp_path):
    golden = tmp_path / "g.txt"
    golden.write_text("old\n", encoding="utf-8")
    result = compare_golden("new\n", str(golden), update=True)
    assert result.updated is True and result.matched is False and result.created is False
    assert golden.read_text(encoding="utf-8") == "new\n"


def test_assert_golden_raises_with_diff_message(tmp_path):
    golden = tmp_path / "g.txt"
    golden.write_text("a\n", encoding="utf-8")
    with pytest.raises(AssertionError) as info:
        assert_golden("b\n", str(golden))
    assert "-a" in str(info.value) and "+b" in str(info.value)
    assert assert_golden("a\n", str(golden)) is None


def test_normalization_rules(tmp_path):
    golden = tmp_path / "g.txt"
    golden.write_text("x\t \ny", encoding="utf-8")
    assert compare_golden("x\ny\n\n", str(golden)).matched is True
    assert compare_golden("", str(golden)).matched is False


def test_empty_texts(tmp_path):
    golden = tmp_path / "g.txt"
    golden.write_text("", encoding="utf-8")
    assert compare_golden("", str(golden)).matched is True
    assert compare_golden("\n\n", str(golden)).matched is True
    assert compare_golden("\n", str(golden), normalize=False).matched is False


def test_golden_result_attributes_and_repr():
    result = GoldenResult(True, [], created=True)
    assert (result.matched, result.diff, result.created, result.updated) == (True, [], True, False)
    assert "matched=True" in repr(result)


def test_unicode_round_trip(tmp_path):
    golden = tmp_path / "g.txt"
    result = compare_golden("héllo\n", str(golden), update=True)
    assert result.created
    assert compare_golden("héllo\n", str(golden)).matched is True


def test_default_normalize_ignores_trailing_whitespace(tmp_path):
    golden = tmp_path / "out.golden"
    golden.write_text("line one  \nline two\t\n\n", encoding="utf-8")
    result = compare_golden("line one\nline two", str(golden))
    assert result.matched is True and result.diff == []
    assert_golden("line one\nline two", str(golden))
    with pytest.raises(AssertionError):
        assert_golden("line one\nline two", str(golden), normalize=False)


def test_raw_comparison_preserves_crlf_line_endings(tmp_path):
    golden = tmp_path / "g.txt"
    golden.write_bytes(b"a\r\nb\r\n")
    assert compare_golden("a\r\nb\r\n", str(golden), normalize=False).matched is True
    assert compare_golden("a\nb\n", str(golden), normalize=False).matched is False
    created = tmp_path / "new.txt"
    compare_golden("x\r\n", str(created), update=True, normalize=False)
    assert created.read_bytes() == b"x\r\n"


def test_whitespace_only_text_normalizes_to_empty(tmp_path):
    golden = tmp_path / "g.txt"
    golden.write_text("", encoding="utf-8")
    assert compare_golden(" \t\n\n", str(golden)).matched is True
    result = compare_golden("\n \n", str(golden), update=True)
    assert result.matched is True and result.updated is False
    assert golden.read_text(encoding="utf-8") == ""
```
