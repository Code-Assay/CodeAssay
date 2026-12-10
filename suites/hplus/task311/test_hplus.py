import pytest

from src.solution import display_width, pad_to, strip_ansi

ESC = "\x1b"


def test_rule08_malformed_csi_keeps_the_character_that_is_not_a_final_byte():
    """Rule 8: a CSI sequence whose next character after the parameter and intermediate bytes is not a final byte (for example a non-ASCII character) is malformed: the ESC, the '[', and the parameter and intermediate bytes are removed and that character and everything after it are kept"""
    assert strip_ansi(ESC + "[1;4" + "日本") == "日本"
    assert strip_ansi("go" + ESC + "[\nnext") == "go\nnext"
    assert strip_ansi(ESC + "[2 " + "ñ!") == "ñ!"


def test_rule12_control_characters_have_width_zero():
    """Rule 12: 0 for control characters (categories Cc"""
    assert display_width("a\rb") == 2
    assert display_width("\x00\x7f") == 0
    assert display_width("col\tumn") == 6


def test_rule13_format_characters_have_width_zero():
    """Rule 13: and Cf)"""
    assert display_width("co­op") == 4
    assert display_width("‎⁠") == 0
    assert display_width("x‌‍y") == 2


def test_rule14_combining_characters_have_width_zero():
    """Rule 14: for combining characters (unicodedata.combining(ch) != 0)"""
    assert display_width("ä") == 1
    assert display_width("ño") == 2
    assert display_width("ộ") == 1


def test_rule22_center_splits_the_padding_evenly():
    """Rule 22: and split evenly for 'center'"""
    assert pad_to("x", 5, "center") == "  x  "
    assert pad_to("abcd", 8, "center") == "  abcd  "


def test_rule23_center_puts_the_extra_space_on_the_right():
    """Rule 23: with the extra space on the right"""
    assert pad_to("x", 4, "center") == " x  "
    assert pad_to("hey", 8, "center") == "  hey   "


def test_rule24_unknown_align_raises_value_error():
    """Rule 24: an unknown align raises ValueError"""
    for align in ("centre", "justify", ""):
        with pytest.raises(ValueError):
            pad_to("ab", 6, align)


def test_rule25_text_wider_than_width_raises_value_error():
    """Rule 25: and so does a text whose display width already exceeds width"""
    with pytest.raises(ValueError):
        pad_to("hello", 4, "right")
    with pytest.raises(ValueError):
        pad_to("日本", 3)
    with pytest.raises(ValueError):
        pad_to(ESC + "[1mabc" + ESC + "[0m", 2, "center")


def test_rule26_negative_width_raises_value_error():
    """Rule 26: width < 0 [...] raises ValueError"""
    with pytest.raises(ValueError):
        pad_to("", -3)
    with pytest.raises(ValueError):
        pad_to("ab", -10, "right")


def test_rule28_non_str_text_raises_type_error():
    """Rule 28: Non-str input raises TypeError"""
    with pytest.raises(TypeError):
        strip_ansi(["a", "b"])
    with pytest.raises(TypeError):
        display_width(("a", "b"))
    with pytest.raises(TypeError):
        strip_ansi(42)
    with pytest.raises(TypeError):
        pad_to(["a", "b"], 5)
