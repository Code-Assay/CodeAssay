import pytest

from src.solution import collapse_file, collapse_repeats


def test_trailing_newlines_are_stripped_before_comparison():
    assert collapse_repeats(["x\n", "x\r\n", "x"]) == ["x", "last message repeated 2 times"]


def test_run_exactly_at_threshold_is_collapsed_and_one_below_is_not():
    assert collapse_repeats(["a", "a", "a"], threshold=3) == ["a", "last message repeated 2 times"]
    assert collapse_repeats(["a", "a"], threshold=3) == ["a", "a"]


def test_non_str_line_raises_type_error():
    with pytest.raises(TypeError):
        collapse_repeats(["a", 1])


def test_collapse_file_round_trip_and_return_value(tmp_path):
    src = tmp_path / "in.log"
    dst = tmp_path / "out.log"
    src.write_text("a\na\na\nb\n", encoding="utf-8")
    assert collapse_file(str(src), str(dst)) == 1
    assert dst.read_text(encoding="utf-8") == "a\nlast message repeated 2 times\nb\n"


def test_collapse_file_empty_input_gives_empty_output(tmp_path):
    src = tmp_path / "in.log"
    dst = tmp_path / "out.log"
    src.write_text("", encoding="utf-8")
    assert collapse_file(str(src), str(dst)) == 0
    assert dst.read_text(encoding="utf-8") == ""


def test_accepts_any_iterable():
    assert collapse_repeats(iter(("z", "z"))) == ["z", "last message repeated 1 times"]


def test_embedded_and_second_trailing_newlines_are_preserved():
    assert collapse_repeats(["a\nb\n", "a\nb\n", "c\r\n\r\n"]) == ["a\nb", "last message repeated 1 times", "c\r\n"]
