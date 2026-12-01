# task304: Soundex Encoder

## Description

Implement soundex(name: str) -> str and same_sound(a: str, b: str) -> bool following American Soundex. Only ASCII letters are considered; every other character is ignored. The code starts with the first letter, uppercased. The remaining letters are mapped to digits: B F P V to 1, C G J K Q S X Z to 2, D T to 3, L to 4, M N to 5, R to 6, and the vowels A E I O U plus Y H W have no digit. Walk the letters after the first and append a letter's digit unless it equals the digit most recently appended, where two letters with the same digit separated only by H or W are treated as adjacent (the second is dropped) while two letters with the same digit separated by a vowel or Y are both kept; the first letter's own digit counts as the most recently appended digit at the start, so a second letter with the same digit as the first is dropped. Stop after three digits; pad with zeros to a total length of four. A name with no ASCII letters raises ValueError; non-str input raises TypeError. same_sound returns True when both codes are equal. Example: soundex('Robert') == 'R163', soundex('Rupert') == 'R163', soundex('Rubin') == 'R150', soundex('Ashcraft') == 'A261', soundex('Tymczak') == 'T522', soundex('Pfister') == 'P236', soundex('Honeyman') == 'H555'.

## Reference solution (src/solution.py)

```python
_CODES = {}
for _letters, _digit in (("BFPV", "1"), ("CGJKQSXZ", "2"), ("DT", "3"), ("L", "4"), ("MN", "5"), ("R", "6")):
    for _ch in _letters:
        _CODES[_ch] = _digit
_SEPARATORS = set("HW")


def soundex(name: str) -> str:
    if not isinstance(name, str):
        raise TypeError("name must be a str")
    letters = [ch.upper() for ch in name if ch.isascii() and ch.isalpha()]
    if not letters:
        raise ValueError("name has no ASCII letters")
    code = letters[0]
    last_digit = _CODES.get(letters[0])
    for ch in letters[1:]:
        digit = _CODES.get(ch)
        if digit is None:
            if ch not in _SEPARATORS:
                last_digit = None
            continue
        if digit != last_digit:
            code += digit
            if len(code) == 4:
                break
        last_digit = digit
    return (code + "000")[:4]


def same_sound(a: str, b: str) -> bool:
    return soundex(a) == soundex(b)
```

## Full test suite (tests/test_solution.py)

```python
import pytest

from src.solution import same_sound, soundex


def test_worked_examples():
    assert soundex("Robert") == "R163"
    assert soundex("Rupert") == "R163"
    assert soundex("Rubin") == "R150"
    assert soundex("Ashcraft") == "A261"
    assert soundex("Tymczak") == "T522"
    assert soundex("Pfister") == "P236"
    assert soundex("Honeyman") == "H555"


def test_lowercase_and_padding():
    assert soundex("lee") == "L000"
    assert soundex("a") == "A000"


def test_no_letters_raises_value_error():
    with pytest.raises(ValueError):
        soundex("123")
    with pytest.raises(ValueError):
        soundex("")


def test_first_letter_digit_collapses_with_following_same_digit():
    assert soundex("Pfister") == "P236"
    assert soundex("Bbaker") == "B260"


def test_vowel_between_same_digits_keeps_both():
    assert soundex("Tymczak") == "T522"
    assert soundex("Sasa") == "S200"
    assert soundex("Lalala") == "L440"


def test_non_str_raises_type_error():
    with pytest.raises(TypeError):
        soundex(None)


def test_h_and_w_do_not_separate_same_digits():
    assert soundex("Ashcraft") == "A261"
    assert soundex("Ashcroft") == "A261"


def test_non_ascii_and_punctuation_ignored():
    assert soundex("O'Brien") == "O165"
    assert soundex("Müller") == "M460"
    assert soundex("de la Cruz") == "D426"


def test_truncated_to_four_characters():
    assert len(soundex("Washington")) == 4
    assert soundex("Washington") == "W252"


def test_same_sound():
    assert same_sound("Robert", "Rupert") is True
    assert same_sound("Robert", "Rubin") is False


def test_same_sound_propagates_errors():
    with pytest.raises(ValueError):
        same_sound("Robert", "!!!")
```
