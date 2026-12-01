# task313: English Number Words to Integer

## Description

Implement words_to_int(text: str) -> int that parses English cardinal number words into an int for values from 0 up to 999,999,999,999 in magnitude. Matching is case-insensitive; whitespace runs and hyphens separate words; the words 'and' are ignored; a leading 'minus' or 'negative' makes the result negative. Recognized words: zero, one through nineteen, the tens twenty through ninety, hundred, thousand, million, billion. The text is read as groups: a group is a value below 1000 built from units, tens (optionally followed by a unit), and an optional 'hundred' that multiplies the preceding unit (a bare 'hundred' means 100); each group is followed by at most one scale word thousand, million, or billion, which multiplies the group (a bare scale word means one times that scale); scale words must appear in strictly decreasing order of magnitude and each at most once, and the final group may have no scale word. 'hundred' may follow only a unit word one through nine and never a tens word. Any unknown word, empty text, a repeated or misordered scale word, a second 'hundred' inside a group, a unit or tens word that cannot follow the previous word (for example 'five three' or 'twenty ten'), or 'zero' combined with any other number word raises ValueError. Non-str input raises TypeError. Example: words_to_int('two thousand and twenty-four') == 2024, words_to_int('minus three hundred million five') == -300000005, words_to_int('one hundred thousand') == 100000, words_to_int('Zero') == 0.

## Reference solution (src/solution.py)

```python
UNITS = {w: i for i, w in enumerate(["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine",
                                     "ten", "eleven", "twelve", "thirteen", "fourteen", "fifteen", "sixteen",
                                     "seventeen", "eighteen", "nineteen"])}
TENS = {w: 10 * (i + 2) for i, w in enumerate(["twenty", "thirty", "forty", "fifty", "sixty", "seventy", "eighty", "ninety"])}
SCALES = {"thousand": 1_000, "million": 1_000_000, "billion": 1_000_000_000}


def words_to_int(text: str) -> int:
    if not isinstance(text, str):
        raise TypeError("text must be a str")
    words = [w for w in text.lower().replace("-", " ").split() if w != "and"]
    if not words:
        raise ValueError("empty text")
    negative = False
    if words[0] in ("minus", "negative"):
        negative = True
        words = words[1:]
        if not words:
            raise ValueError("sign without a number")
    if "zero" in words:
        if words != ["zero"]:
            raise ValueError("zero cannot be combined with other words")
        return 0
    total = 0
    group = 0          # value of the current group below 1000
    last = None        # kind of the previous word within the group: unit, tens, hundred
    last_scale = None  # magnitude of the last scale word
    for word in words:
        if word in UNITS:
            value = UNITS[word]
            if last == "unit" or (last == "tens" and value >= 10):
                raise ValueError(f"unexpected number word {word!r}")
            group += value
            last = "unit"
        elif word in TENS:
            if last in ("unit", "tens"):
                raise ValueError(f"unexpected tens word {word!r}")
            group += TENS[word]
            last = "tens"
        elif word == "hundred":
            if last == "hundred" or last == "tens" or group >= 100 or (last == "unit" and group >= 10):
                raise ValueError("misplaced 'hundred'")
            group = (group or 1) * 100
            last = "hundred"
        elif word in SCALES:
            scale = SCALES[word]
            if last_scale is not None and scale >= last_scale:
                raise ValueError(f"misordered or repeated scale word {word!r}")
            total += (group or 1) * scale
            group, last, last_scale = 0, None, scale
        else:
            raise ValueError(f"unknown word {word!r}")
    total += group
    return -total if negative else total
```

## Full test suite (tests/test_solution.py)

```python
import pytest

from src.solution import words_to_int


def test_worked_examples():
    assert words_to_int("two thousand and twenty-four") == 2024
    assert words_to_int("minus three hundred million five") == -300000005
    assert words_to_int("one hundred thousand") == 100000
    assert words_to_int("Zero") == 0


def test_units_tens_and_teens():
    assert words_to_int("seven") == 7
    assert words_to_int("nineteen") == 19
    assert words_to_int("ninety") == 90
    assert words_to_int("forty two") == 42


def test_unknown_word_and_empty_raise_value_error():
    with pytest.raises(ValueError):
        words_to_int("fourty two")
    with pytest.raises(ValueError):
        words_to_int("")
    with pytest.raises(ValueError):
        words_to_int("and")


def test_hundreds_and_bare_scale_words():
    assert words_to_int("hundred") == 100
    assert words_to_int("thousand") == 1000
    assert words_to_int("nine hundred ninety nine") == 999
    assert words_to_int("billion") == 1000000000


def test_full_range_maximum():
    text = "nine hundred ninety nine billion nine hundred ninety nine million nine hundred ninety nine thousand nine hundred ninety nine"
    assert words_to_int(text) == 999999999999


def test_misordered_and_repeated_scales_raise():
    with pytest.raises(ValueError):
        words_to_int("one thousand two million")
    with pytest.raises(ValueError):
        words_to_int("one million two million")
    with pytest.raises(ValueError):
        words_to_int("one hundred hundred")


def test_negative_forms_and_case():
    assert words_to_int("Negative Twelve") == -12
    assert words_to_int("MINUS one thousand") == -1000
    with pytest.raises(ValueError):
        words_to_int("minus")


def test_invalid_word_sequences_raise():
    for bad in ("five three", "twenty ten", "twenty thirty", "ten hundred", "twenty hundred", "zero five", "five zero"):
        with pytest.raises(ValueError):
            words_to_int(bad)


def test_and_is_ignored_and_hyphens_split():
    assert words_to_int("one hundred and one") == 101
    assert words_to_int("three-hundred-and-twenty-one") == 321


def test_non_str_raises_type_error():
    with pytest.raises(TypeError):
        words_to_int(42)


def test_million_without_lower_groups_and_with_trailing_group():
    assert words_to_int("two million") == 2000000
    assert words_to_int("two million five") == 2000005
    assert words_to_int("two million five hundred") == 2000500


def test_whitespace_runs_and_tabs():
    assert words_to_int("  one \t hundred\n two ") == 102
```
