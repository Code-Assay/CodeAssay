from src.solution import to_morse


def test_rule05_words_are_separated_by_slash_between_spaces():
    '''Rule 5: and words by " / "'''
    assert to_morse("GO NOW") == "--. --- / -. --- .--"
    assert to_morse("A B C") == ".- / -... / -.-."


def test_rule06_tab_and_newline_separate_words():
    """Rule 6: (splitting on whitespace)"""
    assert to_morse("AB\tCD") == ".- -... / -.-. -.."
    assert to_morse("X\nY") == "-..- / -.--"


def test_rule08_worked_example():
    '''Rule 8: Example: to_morse("SOS") -> "... --- ..."'''
    assert to_morse("SOS") == "... --- ..."
