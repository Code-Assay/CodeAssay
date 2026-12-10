import pytest

from src.solution import collapse_file, collapse_repeats


def test_rule02_trailing_crlf_is_stripped():
    r"""Rule 2: or '\r\n')"""
    assert collapse_repeats(["boot\r\n", "boot\r\n", "done\r\n"]) == ["boot", "last message repeated 1 times", "done"]
    assert collapse_repeats(["single\r\n"]) == ["single"]


def test_rule03_lines_are_compared_after_the_strip():
    """Rule 3: then compares consecutive lines [...] by the stripped line otherwise"""
    assert collapse_repeats(["warn\r\n", "warn", "warn\n"]) == ["warn", "last message repeated 2 times"]
    assert collapse_repeats(["disk full", "disk full\n", "ok\n", "ok"]) == [
        "disk full", "last message repeated 1 times", "ok", "last message repeated 1 times"]


def test_rule11_newlines_inside_a_line_are_preserved():
    """Rule 11: any other newline characters in a line [...] are preserved in the output"""
    assert collapse_repeats(["GET /a\nHost: x", "GET /a\nHost: x", "tail"]) == [
        "GET /a\nHost: x", "last message repeated 1 times", "tail"]
    assert collapse_repeats(["one\r\ntwo\n", "three\nfour\r\n"]) == ["one\r\ntwo", "three\nfour"]


def test_rule15_line_that_is_not_a_str_raises_type_error():
    """Rule 15: a line that is not a str raises TypeError"""
    for bad in (None, 2.5, ["a"], ("a",)):
        with pytest.raises(TypeError):
            collapse_repeats(["ok", bad, "ok"])
    with pytest.raises(TypeError):
        collapse_repeats([7])


def test_rule16_src_is_read_as_utf8(tmp_path):
    """Rule 16: collapse_file reads src as UTF-8 text"""
    src = tmp_path / "in.log"
    dst = tmp_path / "out.log"
    src.write_bytes("ñandú\nñandú\nfin\n".encode("utf-8"))
    seen = []

    def key(line):
        seen.append(line)
        return line

    collapse_file(str(src), str(dst), key=key)
    assert {line.rstrip("\r\n") for line in seen} == {"ñandú", "fin"}


def test_rule17_collapse_file_passes_threshold_and_key(tmp_path):
    """Rule 17: applies collapse_repeats with the same arguments"""
    src = tmp_path / "first.log"
    dst = tmp_path / "first.out"
    src.write_text("up\nup\nup\ndown\ndown\n", encoding="utf-8")
    collapse_file(str(src), str(dst), threshold=3)
    assert dst.read_text(encoding="utf-8") == "up\nlast message repeated 2 times\ndown\ndown\n"
    src = tmp_path / "second.log"
    dst = tmp_path / "second.out"
    src.write_text("09:00 retry\n09:01 retry\n09:02 retry\n09:03 done\n", encoding="utf-8")
    collapse_file(str(src), str(dst), key=lambda line: line.split(" ", 1)[1])
    assert dst.read_text(encoding="utf-8") == "09:00 retry\nlast message repeated 2 times\n09:03 done\n"


def test_rule19_empty_result_gives_an_empty_file(tmp_path):
    """Rule 19: (an empty result produces an empty file)"""
    src = tmp_path / "none.log"
    dst = tmp_path / "none.out"
    src.write_bytes(b"")
    collapse_file(str(src), str(dst), threshold=3)
    assert dst.read_bytes() == b""
