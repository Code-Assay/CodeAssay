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
