import pytest

from src.solution import display_width, pad_to, strip_ansi

ESC = "\x1b"


def test_plain_text_is_unchanged():
    assert strip_ansi("plain") == "plain"
    assert display_width("hello") == 5


def test_csi_with_parameters_and_intermediates():
    assert strip_ansi(ESC + "[1;32;40mX" + ESC + "[?25lY" + ESC + "[ qZ") == "XYZ"


def test_pad_errors():
    with pytest.raises(ValueError):
        pad_to("abc", 2)
    with pytest.raises(ValueError):
        pad_to("abc", 5, "middle")
    with pytest.raises(ValueError):
        pad_to("abc", -1)
    with pytest.raises(ValueError):
        pad_to("abc", True)


def test_zero_width_and_combining_characters():
    assert display_width("é") == 1
    assert display_width("a​b") == 2
    assert display_width("﻿x") == 1
    assert display_width("\t\n") == 0


def test_pad_left_center_and_exact_width():
    assert pad_to("ab", 5) == "ab   "
    assert pad_to("ab", 5, "center") == " ab  "
    assert pad_to("ab", 2) == "ab"
    assert pad_to("日本", 6, "center") == " 日本 "


def test_width_zero_and_empty_text():
    assert pad_to("", 0) == ""
    assert pad_to("", 3, "right") == "   "
    assert display_width("") == 0


def test_malformed_csi_keeps_the_offending_character_and_the_rest():
    assert strip_ansi(chr(27) + "[31\u00e9abc") == "\u00e9abc"
    assert strip_ansi(chr(27) + "[31") == ""
    assert strip_ansi(chr(27) + "[31;1" + chr(27) + "[0mx") == "x"
