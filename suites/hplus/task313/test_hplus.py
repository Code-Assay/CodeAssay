import pytest

from src.solution import words_to_int


def test_rule02_result_is_an_int():
    """Rule 2: into an int"""
    assert isinstance(words_to_int("eight"), int)
    assert isinstance(words_to_int("negative forty"), int)
    assert isinstance(words_to_int("two billion"), int)


def test_rule04_runs_of_whitespace_between_words():
    """Rule 4: whitespace runs [...] separate words"""
    assert words_to_int("forty   two") == 42
    assert words_to_int("six\t\thundred \n eleven") == 611


def test_rule10_each_word_from_one_through_nineteen():
    """Rule 10: one through nineteen"""
    words = ("one two three four five six seven eight nine ten eleven twelve thirteen "
             "fourteen fifteen sixteen seventeen eighteen nineteen").split(" ")
    for value, word in enumerate(words, start=1):
        assert words_to_int(word) == value


def test_rule14_bare_hundred_means_one_hundred():
    """Rule 14: (a bare 'hundred' means 100)"""
    assert words_to_int("hundred") == 100
    assert words_to_int("hundred thousand") == 100000
    assert words_to_int("hundred and one") == 101


def test_rule18_bare_scale_word_means_one_times_the_scale():
    """Rule 18: (a bare scale word means one times that scale)"""
    assert words_to_int("million") == 1000000
    assert words_to_int("thousand six") == 1006


def test_rule19_misordered_scale_word_raises_value_error():
    """Rule 19: scale words must appear in strictly decreasing order of magnitude [...] misordered scale word [...] raises ValueError"""
    with pytest.raises(ValueError):
        words_to_int("four thousand one million")
    with pytest.raises(ValueError):
        words_to_int("six million three billion")


def test_rule20_repeated_scale_word_raises_value_error():
    """Rule 20: and each at most once [...] a repeated [...] scale word [...] raises ValueError"""
    with pytest.raises(ValueError):
        words_to_int("three thousand nine thousand")
    with pytest.raises(ValueError):
        words_to_int("one billion one billion")


def test_rule21_hundred_after_a_word_from_ten_to_nineteen_is_rejected():
    """Rule 21: 'hundred' may follow only a unit word one through nine"""
    with pytest.raises(Exception):
        words_to_int("eleven hundred")
    with pytest.raises(Exception):
        words_to_int("nineteen hundred")


def test_rule22_hundred_after_a_tens_word_is_rejected():
    """Rule 22: and never a tens word"""
    with pytest.raises(Exception):
        words_to_int("thirty hundred")
    with pytest.raises(Exception):
        words_to_int("ninety hundred")


def test_rule25_second_hundred_in_a_group_raises_value_error():
    """Rule 25: a second 'hundred' inside a group [...] raises ValueError"""
    with pytest.raises(ValueError):
        words_to_int("three hundred hundred")
    with pytest.raises(ValueError):
        words_to_int("four hundred seven hundred")


def test_rule26_unit_word_that_cannot_follow_raises_value_error():
    """Rule 26: a unit [...] word that cannot follow the previous word (for example 'five three' or 'twenty ten') [...] raises ValueError"""
    for text in ("seven two", "eleven four", "sixty ten", "forty twelve"):
        with pytest.raises(ValueError):
            words_to_int(text)


def test_rule27_tens_word_that_cannot_follow_raises_value_error():
    """Rule 27: tens word that cannot follow the previous word [...] raises ValueError"""
    for text in ("sixty forty", "three fifty"):
        with pytest.raises(ValueError):
            words_to_int(text)


def test_rule28_zero_with_another_number_word_raises_value_error():
    """Rule 28: or 'zero' combined with any other number word raises ValueError"""
    for text in ("twenty zero", "zero hundred", "zero thousand", "one thousand zero"):
        with pytest.raises(ValueError):
            words_to_int(text)


def test_rule29_non_str_input_raises_type_error():
    """Rule 29: Non-str input raises TypeError"""
    for value in (7, None, 3.5, ["one"]):
        with pytest.raises(TypeError):
            words_to_int(value)
