from src.solution import normalize_case


def test_rule01_uppercase_text_becomes_lowercase():
    """Rule 1: lowercases the whole text [...] Everything else becomes lowercase"""
    assert normalize_case("tHe QUICK bRoWn fox") == "The quick brown fox"
    assert normalize_case("GOOD MORNING. SEE YOU SOON.") == "Good morning. See you soon."


def test_rule04_sentence_starts_after_exclamation_mark():
    """Rule 4: !"""
    assert normalize_case("stop! wait here.") == "Stop! Wait here."
    assert normalize_case("wow!that works") == "Wow!That works"


def test_rule05_sentence_starts_after_question_mark():
    """Rule 5: or ?"""
    assert normalize_case("ready? go now.") == "Ready? Go now."
    assert normalize_case("why?because") == "Why?Because"


def test_rule07_quote_before_the_first_letter_of_a_sentence():
    """Rule 7: quotes"""
    assert normalize_case("'tis late. 'twas early.") == "'Tis late. 'Twas early."
    assert normalize_case('it ended. "now what" came next.') == 'It ended. "Now what" came next.'


def test_rule08_other_characters_before_the_first_letter_of_a_sentence():
    """Rule 8: or other non-letter characters (which are left unchanged and preserved in place)"""
    assert normalize_case("42 is the answer. 7 is not.") == "42 Is the answer. 7 Is not."
    assert normalize_case("(note) see below. [edit] done.") == "(Note) see below. [Edit] done."
    assert normalize_case("first line.\nsecond line.") == "First line.\nSecond line."


def test_rule09_worked_example():
    """Rule 9: Example: normalize_case("hello world. HOW ARE YOU?") -> "Hello world. How are you?\""""
    assert normalize_case("hello world. HOW ARE YOU?") == "Hello world. How are you?"
