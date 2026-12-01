import pytest

from src.solution import collapse_file, collapse_repeats


def test_worked_example():
    lines = ["a", "a", "a", "b", "a"]
    assert collapse_repeats(lines) == ["a", "last message repeated 2 times", "b", "a"]
    assert collapse_repeats(lines, threshold=4) == lines


def test_threshold_below_two_or_bool_raises_value_error():
    for bad in (1, 0, -1, True, 2.0):
        with pytest.raises(ValueError):
            collapse_repeats(["a"], threshold=bad)


def test_key_function_groups_by_derived_value():
    lines = ["12:00 error", "12:01 error", "12:02 ok"]
    assert collapse_repeats(lines, key=lambda s: s.split(" ", 1)[1]) == [
        "12:00 error", "last message repeated 1 times", "12:02 ok"]


def test_empty_input_and_single_line():
    assert collapse_repeats([]) == []
    assert collapse_repeats(["only"]) == ["only"]


def test_two_separate_runs_are_collapsed_independently():
    assert collapse_repeats(["a", "a", "b", "b", "b"]) == [
        "a", "last message repeated 1 times", "b", "last message repeated 2 times"]


def test_only_one_trailing_newline_is_removed():
    assert collapse_repeats(["a\n\n", "a\n"]) == ["a\n", "a"]


def test_collapse_file_default_threshold_is_two(tmp_path):
    src = tmp_path / "in.log"
    dst = tmp_path / "out.log"
    src.write_text("x\nx\ny\n", encoding="utf-8")
    assert collapse_file(str(src), str(dst)) == 0
    assert dst.read_text(encoding="utf-8") == "x\nlast message repeated 1 times\ny\n"
