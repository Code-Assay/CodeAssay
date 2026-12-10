from src.solution import word_freq


def test_rule02_digits_form_words():
    """Rule 2: A word is a maximal run of Unicode letters and digits"""
    assert word_freq("7 days 7 nights 2024") == {"7": 2, "days": 1, "nights": 1, "2024": 1}
    assert word_freq("room 42b room 42") == {"room": 2, "42b": 1, "42": 1}


def test_rule04_punctuation_separates_words():
    """Rule 4: every other character ([...] punctuation [...]) is a separator and is not part of a word"""
    assert word_freq("yes; no? yes: maybe.") == {"yes": 2, "no": 1, "maybe": 1}
    assert word_freq("(alpha)[beta]{alpha}") == {"alpha": 2, "beta": 1}
    assert word_freq("up/down,up") == {"up": 2, "down": 1}


def test_rule06_hyphen_separates_words():
    """Rule 6: every other character ([...] hyphens [...]) is a separator and is not part of a word"""
    assert word_freq("well-known well-made") == {"well": 2, "known": 1, "made": 1}
    assert word_freq("re-use") == {"re": 1, "use": 1}


def test_rule10_empty_string_returns_empty_dict():
    """Rule 10: the empty string returns an empty dict"""
    assert word_freq("") == {}


def test_rule11_worked_example():
    '''Rule 11: Example: word_freq("Hello world hello") -> {"hello": 2, "world": 1}'''
    assert word_freq("Hello world hello") == {"hello": 2, "world": 1}
