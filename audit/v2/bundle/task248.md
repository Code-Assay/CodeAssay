# task248: Percent-Encoding Codec

## Description

Implement encode_component(text: str, kind: str) -> str and decode_component(text: str, kind: str) -> str. Unreserved characters are A-Z, a-z, 0-9, '-', '.', '_', '~'. encode_component percent-encodes the UTF-8 bytes of text with uppercase hexadecimal, keeping a character literal only when it is allowed for the given kind: kind 'path' keeps unreserved characters plus the sub-delimiters !$&'()*+,;= and the characters ':' and '@'; kind 'query' keeps unreserved characters plus the sub-delimiters except '&', '+', and '=', plus ':', '@', '/', and '?'; kind 'form' (application/x-www-form-urlencoded) keeps only unreserved characters except '~', which is encoded, and writes a space as '+'. Any other kind raises ValueError; non-str text raises TypeError. decode_component reverses the encoding for the given kind: every '%XX' with two hexadecimal digits (either case) becomes the byte XX, for kind 'form' a '+' becomes a space, and the resulting bytes are decoded as UTF-8; a '%' not followed by two hexadecimal digits raises ValueError, invalid UTF-8 raises ValueError. Decoding accepts any literal character, so decode is permissive while encode is strict. Example: encode_component('a b/c?d', 'query') == 'a%20b/c?d', encode_component('a b/c?d', 'form') == 'a+b%2Fc%3Fd', encode_component('a b', 'path') == 'a%20b', and decode_component('a+b%2Fc', 'form') == 'a b/c'.

## Reference solution (src/solution.py)

```python
_UNRESERVED = set("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-._~")
_SUB_DELIMS = set("!$&'()*+,;=")
_KEEP = {
    "path": _UNRESERVED | _SUB_DELIMS | set(":@"),
    "query": _UNRESERVED | (_SUB_DELIMS - set("&+=")) | set(":@/?"),
    "form": _UNRESERVED - {"~"},
}
_HEX = "0123456789abcdefABCDEF"


def encode_component(text: str, kind: str) -> str:
    if kind not in _KEEP:
        raise ValueError(f"unknown kind: {kind!r}")
    if not isinstance(text, str):
        raise TypeError("text must be a str")
    keep = _KEEP[kind]
    out = []
    for ch in text:
        if ch in keep:
            out.append(ch)
        elif kind == "form" and ch == " ":
            out.append("+")
        else:
            out.extend(f"%{b:02X}" for b in ch.encode("utf-8"))
    return "".join(out)


def decode_component(text: str, kind: str) -> str:
    if kind not in _KEEP:
        raise ValueError(f"unknown kind: {kind!r}")
    if not isinstance(text, str):
        raise TypeError("text must be a str")
    raw = bytearray()
    i = 0
    while i < len(text):
        ch = text[i]
        if ch == "%":
            pair = text[i + 1:i + 3]
            if len(pair) != 2 or pair[0] not in _HEX or pair[1] not in _HEX:
                raise ValueError(f"bad percent escape at {i}")
            raw.append(int(pair, 16))
            i += 3
        elif ch == "+" and kind == "form":
            raw.append(0x20)
            i += 1
        else:
            raw.extend(ch.encode("utf-8"))
            i += 1
    try:
        return raw.decode("utf-8")
    except UnicodeDecodeError:
        raise ValueError("decoded bytes are not valid UTF-8") from None
```

## Full test suite (tests/test_solution.py)

```python
import pytest

from src.solution import decode_component, encode_component


def test_worked_examples():
    assert encode_component("a b/c?d", "query") == "a%20b/c?d"
    assert encode_component("a b/c?d", "form") == "a+b%2Fc%3Fd"
    assert encode_component("a b", "path") == "a%20b"
    assert decode_component("a+b%2Fc", "form") == "a b/c"


def test_path_keeps_sub_delims_colon_and_at():
    assert encode_component("a:b@c!d=e&f", "path") == "a:b@c!d=e&f"
    assert encode_component("a/b?c#d", "path") == "a%2Fb%3Fc%23d"


def test_unknown_kind_raises_value_error():
    with pytest.raises(ValueError):
        encode_component("x", "fragment")
    with pytest.raises(ValueError):
        decode_component("x", "fragment")


def test_query_encodes_ampersand_plus_equals_but_keeps_slash_and_question():
    assert encode_component("a&b+c=d", "query") == "a%26b%2Bc%3Dd"
    assert encode_component("/x?y", "query") == "/x?y"


def test_form_encodes_tilde_and_plus_is_space():
    assert encode_component("~", "form") == "%7E"
    assert encode_component("+", "form") == "%2B"
    assert decode_component("%2B+", "form") == "+ "


def test_bad_percent_escape_raises_value_error():
    for bad in ("%2", "%zz", "%", "abc%4"):
        with pytest.raises(ValueError):
            decode_component(bad, "path")


def test_unicode_round_trip_uppercase_hex():
    assert encode_component("é ñ", "path") == "%C3%A9%20%C3%B1"
    assert decode_component("%c3%a9", "path") == "é"


def test_invalid_utf8_after_decoding_raises_value_error():
    with pytest.raises(ValueError):
        decode_component("%FF%FE", "query")


def test_plus_is_literal_outside_form_decoding():
    assert decode_component("a+b", "path") == "a+b"
    assert decode_component("a+b", "query") == "a+b"


def test_non_str_input_raises_type_error():
    with pytest.raises(TypeError):
        encode_component(b"x", "path")
    with pytest.raises(TypeError):
        decode_component(None, "path")


def test_unreserved_characters_are_never_encoded():
    text = "AZaz09-._"
    for kind in ("path", "query", "form"):
        assert encode_component(text, kind) == text
    assert encode_component("~", "path") == "~"


def test_decode_is_permissive_for_literals():
    assert decode_component("a b/c?d#e", "path") == "a b/c?d#e"


def test_round_trip_for_all_kinds():
    text = "name=a b&c+d/é~"
    for kind in ("path", "query", "form"):
        assert decode_component(encode_component(text, kind), kind) == text
```
