import random

import pytest

from src.solution import justify, unjustify

WORDS = ["This", "is", "an", "example", "of", "text", "justification."]


def test_worked_examples():
    assert justify(WORDS, 16) == ["This    is    an", "example  of text", "justification.  "]
    assert justify(["a"], 3) == ["a  "]


def test_word_longer_than_width_raises_value_error():
    with pytest.raises(ValueError):
        justify(["toolong"], 3)


def test_empty_list_and_single_word_exact_fit():
    assert justify([], 5) == []
    assert justify(["hello"], 5) == ["hello"]


def test_extra_spaces_go_to_leftmost_gaps():
    assert justify(["a", "b", "c", "d"], 9) == ["a b c d  "]
    assert justify(["a", "b", "c", "d", "e"], 9) == ["a b c d e"]
    assert justify(["a", "b", "c", "d", "e"], 8) == ["a  b c d", "e       "]


def test_unjustify_round_trip():
    rng = random.Random(1)
    for _ in range(40):
        words = ["".join(rng.choice("xyz") for _ in range(rng.randint(1, 6))) for _ in range(rng.randint(0, 25))]
        width = rng.randint(6, 20)
        lines = justify(words, width)
        assert unjustify(lines) == words
        assert all(len(line) == width for line in lines)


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


def test_width_one_is_valid_and_second_line_packs_to_exact_width():
    assert justify(["a"], 1) == ["a"]
    assert justify(["a", "b"], 1) == ["a", "b"]
    assert justify(["ab", "cd", "ef", "gh"], 5) == ["ab cd", "ef gh"]
