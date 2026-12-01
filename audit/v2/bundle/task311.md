# task311: ANSI Escape Stripper and Display Width

## Description

Implement strip_ansi(text: str) -> str, display_width(text: str) -> int, and pad_to(text: str, width: int, align: str = 'left') -> str. strip_ansi removes ANSI escape sequences: a CSI sequence is ESC (U+001B) followed by '[', then zero or more parameter bytes in the range 0x30 to 0x3F, zero or more intermediate bytes 0x20 to 0x2F, and one final byte 0x40 to 0x7E; an OSC sequence is ESC followed by ']' and runs up to and including either BEL (U+0007) or the two characters ESC and backslash; an ESC that starts neither form is removed on its own and the following character is kept; a CSI sequence whose next character after the parameter and intermediate bytes is not a final byte (for example a non-ASCII character) is malformed: the ESC, the '[', and the parameter and intermediate bytes are removed and that character and everything after it are kept; an unterminated CSI or OSC sequence that runs into the end of the text is removed up to the end. display_width strips escapes and then sums per character: 0 for control characters (categories Cc and Cf), for combining characters (unicodedata.combining(ch) != 0), and for U+200B, U+200C, U+200D and U+FEFF; 2 for characters whose unicodedata.east_asian_width is 'W' or 'F'; 1 for everything else. pad_to pads text with spaces to width columns of display width without touching escape sequences, on the right for align 'left', on the left for 'right', and split evenly for 'center' with the extra space on the right; an unknown align raises ValueError, and so does a text whose display width already exceeds width; width < 0 (or bool) raises ValueError. Non-str input raises TypeError. Example: strip_ansi(chr(27) + '[31mred' + chr(27) + '[0m') == 'red', display_width(chr(27) + '[1m' + '日本' + chr(27) + '[0m ok') == 7, and pad_to(chr(27) + '[1mab' + chr(27) + '[0m', 5, 'right') == ' ' + chr(27) + '[1mab' + chr(27) + '[0m'.

## Reference solution (src/solution.py)

```python
import unicodedata

ESC = "\x1b"
_ZERO_WIDTH = {"​", "‌", "‍", "﻿"}


def strip_ansi(text: str) -> str:
    if not isinstance(text, str):
        raise TypeError("text must be a str")
    out = []
    i = 0
    n = len(text)
    while i < n:
        ch = text[i]
        if ch != ESC:
            out.append(ch)
            i += 1
            continue
        nxt = text[i + 1] if i + 1 < n else ""
        if nxt == "[":
            j = i + 2
            while j < n and 0x30 <= ord(text[j]) <= 0x3F:
                j += 1
            while j < n and 0x20 <= ord(text[j]) <= 0x2F:
                j += 1
            if j < n and 0x40 <= ord(text[j]) <= 0x7E:
                j += 1
            i = j if j <= n else n
        elif nxt == "]":
            j = i + 2
            while j < n:
                if text[j] == "\x07":
                    j += 1
                    break
                if text[j] == ESC and j + 1 < n and text[j + 1] == "\\":
                    j += 2
                    break
                j += 1
            i = j
        else:
            i += 1
    return "".join(out)


def _char_width(ch: str) -> int:
    if ch in _ZERO_WIDTH or unicodedata.category(ch) in ("Cc", "Cf") or unicodedata.combining(ch):
        return 0
    if unicodedata.east_asian_width(ch) in ("W", "F"):
        return 2
    return 1


def display_width(text: str) -> int:
    return sum(_char_width(ch) for ch in strip_ansi(text))


def pad_to(text: str, width: int, align: str = "left") -> str:
    if isinstance(width, bool) or not isinstance(width, int) or width < 0:
        raise ValueError("width must be a non-negative int")
    if align not in ("left", "right", "center"):
        raise ValueError(f"unknown align: {align!r}")
    current = display_width(text)
    if current > width:
        raise ValueError("text is wider than width")
    pad = width - current
    if align == "left":
        return text + " " * pad
    if align == "right":
        return " " * pad + text
    left = pad // 2
    return " " * left + text + " " * (pad - left)
```

## Full test suite (tests/test_solution.py)

```python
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
```
