import pytest

from src.solution import display_width, pad_to, strip_ansi

ESC = "\x1b"


def test_worked_examples():
    assert strip_ansi(ESC + "[31mred" + ESC + "[0m") == "red"
    assert display_width(ESC + "[1m" + "日本" + ESC + "[0m ok") == 7
    assert pad_to(ESC + "[1mab" + ESC + "[0m", 5, "right") == "   " + ESC + "[1mab" + ESC + "[0m"


def test_plain_text_is_unchanged():
    assert strip_ansi("plain") == "plain"
    assert display_width("hello") == 5


def test_non_str_raises_type_error():
    with pytest.raises(TypeError):
        strip_ansi(b"x")
    with pytest.raises(TypeError):
        display_width(None)


def test_csi_with_parameters_and_intermediates():
    assert strip_ansi(ESC + "[1;32;40mX" + ESC + "[?25lY" + ESC + "[ qZ") == "XYZ"


def test_osc_terminated_by_bel_and_by_st():
    assert strip_ansi(ESC + "]0;title\x07after") == "after"
    assert strip_ansi(ESC + "]8;;http://x" + ESC + "\\link") == "link"


def test_pad_errors():
    with pytest.raises(ValueError):
        pad_to("abc", 2)
    with pytest.raises(ValueError):
        pad_to("abc", 5, "middle")
    with pytest.raises(ValueError):
        pad_to("abc", -1)
    with pytest.raises(ValueError):
        pad_to("abc", True)


def test_lone_and_unterminated_escapes():
    assert strip_ansi(ESC + "x") == "x"
    assert strip_ansi("a" + ESC + "[31") == "a"
    assert strip_ansi("a" + ESC + "]0;never") == "a"
    assert strip_ansi("a" + ESC) == "a"


def test_zero_width_and_combining_characters():
    assert display_width("é") == 1
    assert display_width("a​b") == 2
    assert display_width("﻿x") == 1
    assert display_width("\t\n") == 0


def test_wide_characters_and_mixed():
    assert display_width("日本語") == 6
    assert display_width("ｶ") == 1
    assert display_width("Ａ") == 2


def test_pad_left_center_and_exact_width():
    assert pad_to("ab", 5) == "ab   "
    assert pad_to("ab", 5, "center") == " ab  "
    assert pad_to("ab", 2) == "ab"
    assert pad_to("日本", 6, "center") == " 日本 "


def test_pad_keeps_escape_sequences_intact():
    colored = ESC + "[32m" + "ok" + ESC + "[0m"
    assert pad_to(colored, 4) == colored + "  "
    assert display_width(pad_to(colored, 4)) == 4


def test_width_zero_and_empty_text():
    assert pad_to("", 0) == ""
    assert pad_to("", 3, "right") == "   "
    assert display_width("") == 0


def test_csi_byte_ranges_osc_edges_and_bool_width():
    import signal

    # a time limit turns a non-terminating scan (for example rescanning a BEL before an OSC) into a failure
    def _timeout(signum, frame):
        raise TimeoutError("strip_ansi did not return")

    previous = signal.signal(signal.SIGALRM, _timeout)
    signal.alarm(5)
    try:
        assert strip_ansi("a" + ESC + "[") == "a"
        assert strip_ansi("a" + ESC + "]") == "a"
        assert strip_ansi(ESC + "[mX") == "X"
        assert strip_ansi(ESC + "[@X") == "X"
        assert strip_ansi(ESC + "[/mX") == "X"
        assert strip_ansi(ESC + "[3~X") == "X"
        assert strip_ansi(ESC + "]\x07c") == "c"
        assert strip_ansi(ESC + "]x" + ESC) == ""
        assert strip_ansi(ESC + "]a\\b\x07c") == "c"
        assert strip_ansi("\x07" + ESC + "]x\x07c") == "\x07c"
    finally:
        signal.alarm(0)
        signal.signal(signal.SIGALRM, previous)
    with pytest.raises(ValueError):
        pad_to("", True)
    with pytest.raises(ValueError):
        pad_to("a", False)


def test_malformed_csi_keeps_the_offending_character_and_the_rest():
    assert strip_ansi(chr(27) + "[31\u00e9abc") == "\u00e9abc"
    assert strip_ansi(chr(27) + "[31") == ""
    assert strip_ansi(chr(27) + "[31;1" + chr(27) + "[0mx") == "x"
