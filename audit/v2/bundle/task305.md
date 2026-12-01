# task305: Full Text Justification

## Description

Implement justify(words: list[str], width: int) -> list[str]. Words are packed greedily into lines: a line takes as many words as fit when separated by single spaces, and the next word starts a new line. Every line except the last is padded to exactly width characters by distributing the extra spaces over the gaps between its words so that no gap is more than one space wider than another and the wider gaps come first (leftmost); a line holding a single word gets that word followed by spaces. The last line joins its words with single spaces and is padded with spaces on the right to width. Errors raise ValueError: width < 1 (bool excluded), a word longer than width, an empty word, or a word that contains whitespace; a word that is not a str raises TypeError; an empty list returns []. Also implement unjustify(lines: list[str]) -> list[str] that splits every line on whitespace and returns the words in order. Example: justify(['This', 'is', 'an', 'example', 'of', 'text', 'justification.'], 16) == ['This    is    an', 'example  of text', 'justification.  '] and justify(['a'], 3) == ['a  '].

## Reference solution (src/solution.py)

```python
def _check(words, width) -> None:
    if isinstance(width, bool) or not isinstance(width, int) or width < 1:
        raise ValueError("width must be an int >= 1")
    for word in words:
        if not isinstance(word, str):
            raise TypeError("words must be str")
        if not word or any(ch.isspace() for ch in word):
            raise ValueError(f"invalid word: {word!r}")
        if len(word) > width:
            raise ValueError(f"word longer than width: {word!r}")


def _pad_line(line_words: list, width: int) -> str:
    if len(line_words) == 1:
        return line_words[0].ljust(width)
    gaps = len(line_words) - 1
    spaces = width - sum(len(w) for w in line_words)
    base, extra = divmod(spaces, gaps)
    parts = []
    for i, word in enumerate(line_words[:-1]):
        parts.append(word + " " * (base + (1 if i < extra else 0)))
    parts.append(line_words[-1])
    return "".join(parts)


def justify(words: list, width: int) -> list:
    _check(words, width)
    lines = []
    current: list = []
    current_len = 0
    for word in words:
        needed = current_len + len(word) + (len(current) if current else 0)
        if current and needed > width:
            lines.append(_pad_line(current, width))
            current, current_len = [], 0
        current.append(word)
        current_len += len(word)
    if current:
        lines.append(" ".join(current).ljust(width))
    return lines


def unjustify(lines: list) -> list:
    words = []
    for line in lines:
        words.extend(line.split())
    return words
```

## Full test suite (tests/test_solution.py)

```python
import random

import pytest

from src.solution import justify, unjustify

WORDS = ["This", "is", "an", "example", "of", "text", "justification."]


def test_worked_examples():
    assert justify(WORDS, 16) == ["This    is    an", "example  of text", "justification.  "]
    assert justify(["a"], 3) == ["a  "]


def test_every_line_has_exact_width():
    for width in (16, 20, 30):
        assert all(len(line) == width for line in justify(WORDS, width))


def test_word_longer_than_width_raises_value_error():
    with pytest.raises(ValueError):
        justify(["toolong"], 3)


def test_last_line_is_left_aligned_with_single_spaces():
    lines = justify(["a", "b", "c"], 10)
    assert lines == ["a b c     "]


def test_empty_list_and_single_word_exact_fit():
    assert justify([], 5) == []
    assert justify(["hello"], 5) == ["hello"]


def test_invalid_width_and_words():
    with pytest.raises(ValueError):
        justify(["a"], 0)
    with pytest.raises(ValueError):
        justify(["a"], True)
    with pytest.raises(ValueError):
        justify([""], 5)
    with pytest.raises(ValueError):
        justify(["a b"], 5)
    with pytest.raises(TypeError):
        justify([1], 5)


def test_extra_spaces_go_to_leftmost_gaps():
    assert justify(["a", "b", "c", "d"], 9) == ["a b c d  "]
    assert justify(["a", "b", "c", "d", "e"], 9) == ["a b c d e"]
    assert justify(["a", "b", "c", "d", "e"], 8) == ["a  b c d", "e       "]


def test_greedy_packing_boundary():
    assert justify(["ab", "cd", "ef"], 5) == ["ab cd", "ef   "]
    assert justify(["ab", "cd", "ef"], 4) == ["ab  ", "cd  ", "ef  "]


def test_unjustify_round_trip():
    rng = random.Random(1)
    for _ in range(40):
        words = ["".join(rng.choice("xyz") for _ in range(rng.randint(1, 6))) for _ in range(rng.randint(0, 25))]
        width = rng.randint(6, 20)
        lines = justify(words, width)
        assert unjustify(lines) == words
        assert all(len(line) == width for line in lines)


def test_single_word_lines_are_left_aligned_and_padded():
    assert justify(["abcdef", "gh"], 6) == ["abcdef", "gh    "]


def test_gap_widths_differ_by_at_most_one():
    for line in justify(WORDS, 23)[:-1]:
        runs = []
        count = 0
        for ch in line:
            if ch == " ":
                count += 1
            elif count:
                runs.append(count)
                count = 0
        assert max(runs) - min(runs) <= 1


def test_unjustify_ignores_extra_whitespace():
    assert unjustify(["  a   b ", "", "c"]) == ["a", "b", "c"]


def test_width_one_is_valid_and_second_line_packs_to_exact_width():
    assert justify(["a"], 1) == ["a"]
    assert justify(["a", "b"], 1) == ["a", "b"]
    assert justify(["ab", "cd", "ef", "gh"], 5) == ["ab cd", "ef gh"]
```
