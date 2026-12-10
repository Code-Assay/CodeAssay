from src.solution import slugify


def test_rule04_punctuation_between_letters_becomes_a_hyphen():
    """Rule 4: replace every run of characters that are not [a-z0-9] ([...] punctuation [...]) with a single hyphen"""
    assert slugify("rock&roll") == "rock-roll"
    assert slugify("a.b,c") == "a-b-c"
    assert slugify("v1.2") == "v1-2"


def test_rule05_underscore_becomes_a_hyphen():
    """Rule 5: replace every run of characters that are not [a-z0-9] ([...] underscores [...]) with a single hyphen"""
    assert slugify("max_value") == "max-value"
    assert slugify("x_1 y_2") == "x-1-y-2"


def test_rule06_run_gives_a_single_hyphen():
    """Rule 6: every run of [...] with a single hyphen"""
    assert slugify("one   two") == "one-two"
    assert slugify("left, right") == "left-right"
    assert slugify("x -- y") == "x-y"


def test_rule08_non_latin_script_is_dropped():
    """Rule 8: Characters that have no ASCII representation (non-Latin scripts [...]) are dropped"""
    assert slugify("мир") == ""
    assert slugify("αβγ") == ""
    assert slugify("мир world 7") == "world-7"


def test_rule09_emoji_is_dropped():
    """Rule 9: Characters that have no ASCII representation ([...] emoji) are dropped"""
    assert slugify("\U0001F389") == ""
    assert slugify("party \U0001F389 time") == "party-time"
    assert slugify("launch \U0001F680") == "launch"
