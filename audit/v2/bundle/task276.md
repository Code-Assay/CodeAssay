# task276: Repeated Log Line Collapser

## Description

Implement collapse_repeats(lines: Iterable[str], threshold: int = 2, key: Callable[[str], str] | None = None) -> list[str] and collapse_file(src: str, dst: str, threshold: int = 2, key=None) -> int. collapse_repeats first strips one trailing newline (a trailing '\n' or '\r\n') from every line, then compares consecutive lines by key(line) when key is given and by the stripped line otherwise. A run of consecutive equal lines whose length is at least threshold is emitted as its first line followed by one line 'last message repeated N times' where N is the run length minus one; a shorter run is emitted unchanged, line by line. Only that one terminator is removed, so any other newline characters in a line, including a second trailing newline, are preserved in the output. threshold must be an int >= 2 (bool excluded), otherwise ValueError; a line that is not a str raises TypeError. collapse_file reads src as UTF-8 text, applies collapse_repeats with the same arguments, writes the result to dst with one '\n' after every line (an empty result produces an empty file), and returns the number of input lines minus the number of output lines. Example: collapse_repeats(['a', 'a', 'a', 'b', 'a']) == ['a', 'last message repeated 2 times', 'b', 'a']; with threshold=4 the same input is returned unchanged.

## Reference solution (src/solution.py)

```python
def _strip(line: str) -> str:
    if line.endswith("\r\n"):
        return line[:-2]
    if line.endswith("\n"):
        return line[:-1]
    return line


def collapse_repeats(lines, threshold: int = 2, key=None) -> list:
    if isinstance(threshold, bool) or not isinstance(threshold, int) or threshold < 2:
        raise ValueError("threshold must be an int >= 2")
    stripped = []
    for line in lines:
        if not isinstance(line, str):
            raise TypeError("lines must be str")
        stripped.append(_strip(line))
    out: list = []
    i = 0
    n = len(stripped)
    while i < n:
        j = i + 1
        current = key(stripped[i]) if key else stripped[i]
        while j < n and (key(stripped[j]) if key else stripped[j]) == current:
            j += 1
        run = j - i
        if run >= threshold:
            out.append(stripped[i])
            out.append(f"last message repeated {run - 1} times")
        else:
            out.extend(stripped[i:j])
        i = j
    return out


def collapse_file(src: str, dst: str, threshold: int = 2, key=None) -> int:
    with open(src, "r", encoding="utf-8") as fh:
        lines = fh.readlines()
    out = collapse_repeats(lines, threshold, key)
    with open(dst, "w", encoding="utf-8") as fh:
        for line in out:
            fh.write(line + "\n")
    return len(lines) - len(out)
```

## Full test suite (tests/test_solution.py)

```python
import pytest

from src.solution import collapse_file, collapse_repeats


def test_worked_example():
    lines = ["a", "a", "a", "b", "a"]
    assert collapse_repeats(lines) == ["a", "last message repeated 2 times", "b", "a"]
    assert collapse_repeats(lines, threshold=4) == lines


def test_trailing_newlines_are_stripped_before_comparison():
    assert collapse_repeats(["x\n", "x\r\n", "x"]) == ["x", "last message repeated 2 times"]


def test_threshold_below_two_or_bool_raises_value_error():
    for bad in (1, 0, -1, True, 2.0):
        with pytest.raises(ValueError):
            collapse_repeats(["a"], threshold=bad)


def test_run_exactly_at_threshold_is_collapsed_and_one_below_is_not():
    assert collapse_repeats(["a", "a", "a"], threshold=3) == ["a", "last message repeated 2 times"]
    assert collapse_repeats(["a", "a"], threshold=3) == ["a", "a"]


def test_key_function_groups_by_derived_value():
    lines = ["12:00 error", "12:01 error", "12:02 ok"]
    assert collapse_repeats(lines, key=lambda s: s.split(" ", 1)[1]) == [
        "12:00 error", "last message repeated 1 times", "12:02 ok"]


def test_non_str_line_raises_type_error():
    with pytest.raises(TypeError):
        collapse_repeats(["a", 1])


def test_empty_input_and_single_line():
    assert collapse_repeats([]) == []
    assert collapse_repeats(["only"]) == ["only"]


def test_collapse_file_round_trip_and_return_value(tmp_path):
    src = tmp_path / "in.log"
    dst = tmp_path / "out.log"
    src.write_text("a\na\na\nb\n", encoding="utf-8")
    assert collapse_file(str(src), str(dst)) == 1
    assert dst.read_text(encoding="utf-8") == "a\nlast message repeated 2 times\nb\n"


def test_two_separate_runs_are_collapsed_independently():
    assert collapse_repeats(["a", "a", "b", "b", "b"]) == [
        "a", "last message repeated 1 times", "b", "last message repeated 2 times"]


def test_collapse_file_empty_input_gives_empty_output(tmp_path):
    src = tmp_path / "in.log"
    dst = tmp_path / "out.log"
    src.write_text("", encoding="utf-8")
    assert collapse_file(str(src), str(dst)) == 0
    assert dst.read_text(encoding="utf-8") == ""


def test_only_one_trailing_newline_is_removed():
    assert collapse_repeats(["a\n\n", "a\n"]) == ["a\n", "a"]


def test_accepts_any_iterable():
    assert collapse_repeats(iter(("z", "z"))) == ["z", "last message repeated 1 times"]


def test_collapse_file_default_threshold_is_two(tmp_path):
    src = tmp_path / "in.log"
    dst = tmp_path / "out.log"
    src.write_text("x\nx\ny\n", encoding="utf-8")
    assert collapse_file(str(src), str(dst)) == 0
    assert dst.read_text(encoding="utf-8") == "x\nlast message repeated 1 times\ny\n"


def test_embedded_and_second_trailing_newlines_are_preserved():
    assert collapse_repeats(["a\nb\n", "a\nb\n", "c\r\n\r\n"]) == ["a\nb", "last message repeated 1 times", "c\r\n"]
```
