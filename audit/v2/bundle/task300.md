# task300: Shell-Style Word Splitter

## Description

Implement split_words(text: str) -> list[str] that splits a command line the way a POSIX shell does, without any expansion and without using the shlex module. Words are separated by runs of spaces, tabs, and newlines. A single-quoted segment keeps every character literally until the next single quote. A double-quoted segment keeps every character except that a backslash followed by a double quote or a backslash yields that one character; any other backslash inside double quotes is kept literally together with the following character. Outside quotes a backslash makes the next character literal, so a backslash followed by a space joins the two words around it. Quoted and unquoted pieces that touch form one word, and an empty quoted pair yields an empty word. A '#' that begins a word (at the start of the text or after separating whitespace) starts a comment that runs to the end of that line; a '#' inside a word or inside quotes is ordinary text. An unterminated quote raises ValueError, and so does a backslash at the very end of the text. Non-str input raises TypeError; empty or whitespace-only text returns []. Example: split_words('a "b c" d\\ e ' + chr(39) + 'f\\g' + chr(39) + ' # comment') == ['a', 'b c', 'd e', 'f\\g'] where the fourth word keeps its backslash because it was single-quoted.

## Reference solution (src/solution.py)

```python
WHITESPACE = " \t\n"


def split_words(text: str) -> list:
    if not isinstance(text, str):
        raise TypeError("text must be a str")
    words: list = []
    buf: list = []
    in_word = False
    i = 0
    n = len(text)
    while i < n:
        ch = text[i]
        if ch in WHITESPACE:
            if in_word:
                words.append("".join(buf))
                buf, in_word = [], False
            i += 1
        elif ch == "#" and not in_word:
            while i < n and text[i] != "\n":
                i += 1
        elif ch == "'":
            end = text.find("'", i + 1)
            if end < 0:
                raise ValueError("unterminated single quote")
            buf.append(text[i + 1:end])
            in_word = True
            i = end + 1
        elif ch == '"':
            i += 1
            in_word = True
            while True:
                if i >= n:
                    raise ValueError("unterminated double quote")
                c = text[i]
                if c == "\\" and i + 1 < n and text[i + 1] in '"\\':
                    buf.append(text[i + 1])
                    i += 2
                elif c == '"':
                    i += 1
                    break
                else:
                    buf.append(c)
                    i += 1
        elif ch == "\\":
            if i + 1 >= n:
                raise ValueError("trailing backslash")
            buf.append(text[i + 1])
            in_word = True
            i += 2
        else:
            buf.append(ch)
            in_word = True
            i += 1
    if in_word:
        words.append("".join(buf))
    return words
```

## Full test suite (tests/test_solution.py)

```python
import pytest

from src.solution import split_words


def test_worked_example():
    text = 'a "b c" d\\ e ' + "'f\\g'" + " # comment"
    assert split_words(text) == ["a", "b c", "d e", "f\\g"]


def test_plain_whitespace_splitting():
    assert split_words("one  two\tthree\nfour") == ["one", "two", "three", "four"]


def test_unterminated_quotes_raise_value_error():
    with pytest.raises(ValueError):
        split_words("a 'b")
    with pytest.raises(ValueError):
        split_words('a "b')


def test_empty_quotes_and_adjacent_pieces_join():
    assert split_words("'' \"\" a'b'c\"d\"e") == ["", "", "abcde"]


def test_single_quotes_are_fully_literal():
    assert split_words("'a \"b\" \\ c'") == ['a "b" \\ c']


def test_trailing_backslash_raises_value_error():
    with pytest.raises(ValueError):
        split_words("abc\\")


def test_double_quote_escapes():
    assert split_words('"a\\"b" "c\\\\d" "e\\nf"') == ['a"b', "c\\d", "e\\nf"]


def test_comment_rules():
    assert split_words("a # b c") == ["a"]
    assert split_words("a#b") == ["a#b"]
    assert split_words("'#x' \"#y\"") == ["#x", "#y"]
    assert split_words("# only\nafter") == ["after"]


def test_empty_and_whitespace_only():
    assert split_words("") == []
    assert split_words("   \n\t ") == []


def test_non_str_raises_type_error():
    with pytest.raises(TypeError):
        split_words(b"a b")


def test_backslash_outside_quotes_escapes_any_character():
    assert split_words("a\\'b c\\#d \\\\e") == ["a'b", "c#d", "\\e"]


def test_newline_inside_quotes_is_kept():
    assert split_words("'a\nb' \"c\nd\"") == ["a\nb", "c\nd"]


def test_comment_skip_backslash_word_edges_and_quote_ending_in_backslash():
    assert split_words("# a\nb") == ["b"]
    assert split_words("a\\b") == ["ab"]
    assert split_words("\\a b") == ["a", "b"]
    with pytest.raises(ValueError):
        split_words('"abc\\')
    with pytest.raises(ValueError):
        split_words('"a\\"')
```
