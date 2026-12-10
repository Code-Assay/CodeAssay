from src.solution import long_lines


def test_rule05_bare_carriage_return_splits_lines():
    r'''Rule 5: every boundary it recognizes splits a line - [...] "\r"'''
    assert long_lines("one\rtwo\rthree", limit=4) == [3]
    assert long_lines("x" * 50 + "\r" + "y" * 50) == []


def test_rule06_crlf_is_a_single_terminator():
    r'''Rule 6: and "\r\n" (each a single terminator)'''
    assert long_lines("ab\r\ncdefg", limit=3) == [2]
    assert long_lines("a\r\nb\r\n" + "c" * 80) == [3]


def test_rule07_form_feed_splits_lines():
    r'''Rule 7: plus form feed "\f"'''
    assert long_lines("ab\fcdefg", limit=3) == [2]
    assert long_lines("x" * 50 + "\f" + "y" * 50) == []
    assert long_lines("abc\x0c" + "x" * 80) == [2]


def test_rule08_vertical_tab_splits_lines():
    r'''Rule 8: vertical tab "\v"'''
    assert long_lines("ab\vcdefg", limit=3) == [2]
    assert long_lines("x" * 60 + "\v" + "y" * 60) == []


def test_rule09_other_unicode_line_boundaries_split_lines():
    """Rule 9: and the other Unicode line boundaries"""
    assert long_lines("ab cdefg", limit=3) == [2]
    assert long_lines("ab cdefg", limit=3) == [2]
    assert long_lines("ab\x85cdefg", limit=3) == [2]
