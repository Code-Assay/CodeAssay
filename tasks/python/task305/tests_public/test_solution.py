import random

import pytest

from src.solution import justify, unjustify

WORDS = ["This", "is", "an", "example", "of", "text", "justification."]


def test_every_line_has_exact_width():
    for width in (16, 20, 30):
        assert all(len(line) == width for line in justify(WORDS, width))


def test_last_line_is_left_aligned_with_single_spaces():
    lines = justify(["a", "b", "c"], 10)
    assert lines == ["a b c     "]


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


def test_greedy_packing_boundary():
    assert justify(["ab", "cd", "ef"], 5) == ["ab cd", "ef   "]
    assert justify(["ab", "cd", "ef"], 4) == ["ab  ", "cd  ", "ef  "]


def test_single_word_lines_are_left_aligned_and_padded():
    assert justify(["abcdef", "gh"], 6) == ["abcdef", "gh    "]


def test_unjustify_ignores_extra_whitespace():
    assert unjustify(["  a   b ", "", "c"]) == ["a", "b", "c"]
