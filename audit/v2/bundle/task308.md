# task308: Bracket-Aware Split

## Description

Implement split_outside(text: str, sep: str = ',', brackets: str = '()[]{}', quotes: str = '"' + chr(39)) -> list[str] and depth_profile(text: str, brackets: str = '()[]{}') -> list[int]. brackets is a string whose characters are read in pairs, each pair being an opening character followed by its closing character; quotes lists the quote characters. split_outside splits text at every occurrence of sep that is at bracket depth zero and not inside a quoted segment; a quoted segment starts at a quote character and ends at the next unescaped occurrence of the same character, and inside it a backslash makes the next character literal. Brackets inside quotes are not counted. The parts are stripped of surrounding whitespace, and an empty text returns a list holding one empty string. Errors raise ValueError: a closing bracket that does not match the innermost open bracket or that appears at depth zero, an open bracket left unclosed at the end, an unterminated quote, an empty sep, a sep that is a bracket or quote character, a brackets string of odd length, or a character that appears in both brackets and quotes. depth_profile returns the nesting depth after each character of text, ignoring quotes (every character counts, brackets inside quotes still count), and raises ValueError for the same bracket errors. Example: split_outside('f(a, b), "c, d", [e, {f, g}]') == ['f(a, b)', '"c, d"', '[e, {f, g}]'] and depth_profile('a(b)') == [0, 1, 1, 0].

## Reference solution (src/solution.py)

```python
def _pairs(brackets: str) -> tuple:
    if len(brackets) % 2:
        raise ValueError("brackets must have an even length")
    opening = {brackets[i]: brackets[i + 1] for i in range(0, len(brackets), 2)}
    closing = set(brackets[1::2])
    return opening, closing


def depth_profile(text: str, brackets: str = "()[]{}") -> list:
    opening, closing = _pairs(brackets)
    stack: list = []
    profile = []
    for ch in text:
        if ch in opening:
            stack.append(opening[ch])
        elif ch in closing:
            if not stack or stack[-1] != ch:
                raise ValueError(f"unexpected closing bracket {ch!r}")
            stack.pop()
        profile.append(len(stack))
    if stack:
        raise ValueError("unclosed bracket")
    return profile


def split_outside(text: str, sep: str = ",", brackets: str = "()[]{}", quotes: str = "\"'") -> list:
    opening, closing = _pairs(brackets)
    if not sep:
        raise ValueError("sep must not be empty")
    if any(ch in brackets or ch in quotes for ch in sep):
        raise ValueError("sep must not be a bracket or quote character")
    if set(brackets) & set(quotes):
        raise ValueError("a character cannot be both a bracket and a quote")
    parts = []
    buf: list = []
    stack: list = []
    quote = None
    i = 0
    n = len(text)
    while i < n:
        ch = text[i]
        if quote:
            if ch == "\\" and i + 1 < n:
                buf.append(text[i:i + 2])
                i += 2
                continue
            if ch == quote:
                quote = None
            buf.append(ch)
        elif ch in quotes:
            quote = ch
            buf.append(ch)
        elif ch in opening:
            stack.append(opening[ch])
            buf.append(ch)
        elif ch in closing:
            if not stack or stack[-1] != ch:
                raise ValueError(f"unexpected closing bracket {ch!r}")
            stack.pop()
            buf.append(ch)
        elif not stack and text.startswith(sep, i):
            parts.append("".join(buf).strip())
            buf = []
            i += len(sep)
            continue
        else:
            buf.append(ch)
        i += 1
    if quote:
        raise ValueError("unterminated quote")
    if stack:
        raise ValueError("unclosed bracket")
    parts.append("".join(buf).strip())
    return parts
```

## Full test suite (tests/test_solution.py)

```python
import pytest

from src.solution import depth_profile, split_outside


def test_worked_examples():
    assert split_outside('f(a, b), "c, d", [e, {f, g}]') == ["f(a, b)", '"c, d"', "[e, {f, g}]"]
    assert depth_profile("a(b)") == [0, 1, 1, 0]


def test_plain_split_and_stripping():
    assert split_outside(" a , b ,c ") == ["a", "b", "c"]


def test_mismatched_and_unclosed_brackets_raise():
    with pytest.raises(ValueError):
        split_outside("(a]")
    with pytest.raises(ValueError):
        split_outside("a)")
    with pytest.raises(ValueError):
        split_outside("(a")
    with pytest.raises(ValueError):
        depth_profile("[a)")


def test_empty_text_and_empty_parts():
    assert split_outside("") == [""]
    assert split_outside(",") == ["", ""]
    assert split_outside("a,,b") == ["a", "", "b"]


def test_quotes_hide_separators_and_brackets():
    assert split_outside("'(,', \"),\"") == ["'(,'", '"),"']
    assert split_outside("'a\\'b,c', d") == ["'a\\'b,c'", "d"]


def test_invalid_arguments_raise():
    with pytest.raises(ValueError):
        split_outside("a", sep="")
    with pytest.raises(ValueError):
        split_outside("a", sep="(")
    with pytest.raises(ValueError):
        split_outside("a", brackets="(")
    with pytest.raises(ValueError):
        split_outside("a", brackets="''", quotes="'")


def test_multi_character_separator():
    assert split_outside("a::b(c::d)::e", sep="::") == ["a", "b(c::d)", "e"]


def test_unterminated_quote_raises():
    with pytest.raises(ValueError):
        split_outside("'abc")


def test_custom_brackets_and_quotes():
    assert split_outside("<a,b>,c", brackets="<>") == ["<a,b>", "c"]
    assert split_outside("`a,b`,c", quotes="`") == ["`a,b`", "c"]


def test_depth_profile_ignores_quotes_and_counts_every_character():
    assert depth_profile("'(a)'") == [0, 1, 1, 0, 0]
    with pytest.raises(ValueError):
        depth_profile("'(a'")
    assert depth_profile("{[()]}") == [1, 2, 3, 2, 1, 0]
    assert depth_profile("") == []


def test_nested_separators_kept_inside():
    assert split_outside("f(g(a, b), c), h") == ["f(g(a, b), c)", "h"]


def test_separator_adjacent_to_brackets():
    assert split_outside("(a),(b)") == ["(a)", "(b)"]


def test_escaped_quote_at_end_leaves_quote_unterminated():
    with pytest.raises(ValueError):
        split_outside("'a\\'")
    with pytest.raises(ValueError):
        split_outside('a, "b\\"')
```
