from src.solution import find_markers


def test_rule05_markers_are_matched_case_sensitively():
    """Rule 5: matched case-sensitively"""
    assert find_markers("x = 1  # fixme later\n") == []
    assert find_markers("# Todo: tidy up\n") == []
    assert find_markers("y = 2  # todo first, FIXME second\n") == [(1, "FIXME")]


def test_rule06_marker_is_matched_as_plain_substring():
    """Rule 6: as a plain substring of the comment"""
    assert find_markers("x = 1  # three TODOs left\n") == [(1, "TODO")]
    assert find_markers("# see the FIXMEs below\n") == [(1, "FIXME")]
    assert find_markers("y = 2  # preTODOpost\n") == [(1, "TODO")]


def test_rule08_string_with_hash_is_not_a_comment():
    """Rule 8: (even a string that itself contains a '#')"""
    assert find_markers('s = "a # TODO b"\n') == []
    assert find_markers("print('# FIXME inside a string')\n") == []
    assert find_markers('msg = "# TODO"  # FIXME real\n') == [(1, "FIXME")]


def test_rule10_one_result_for_a_line_with_a_repeated_marker():
    """Rule 10: at most one result is produced per line"""
    assert find_markers("x = 1  # TODO first, TODO second\n") == [(1, "TODO")]
    assert find_markers("# FIXME FIXME FIXME\n") == [(1, "FIXME")]


def test_rule11_results_are_ordered_by_line_number():
    """Rule 11: and results are ordered by line number"""
    source = "# FIXME top\nvalue = 3\nother = 4  # TODO middle\n\n# FIXME bottom\n"
    assert find_markers(source) == [(1, "FIXME"), (3, "TODO"), (5, "FIXME")]


def test_rule13_comment_before_an_unclosed_string_is_reported():
    """Rule 13: If the source cannot be fully tokenized (e.g. an unclosed [...] string) the comments tokenized before the failure are still reported"""
    assert find_markers("a = 1  # FIXME keep this\nb = 'no end\n") == [(1, "FIXME")]
    assert find_markers('# TODO header\nc = """never closed\n') == [(1, "TODO")]


def test_rule14_no_raw_text_fallback_after_a_tokenize_failure():
    """Rule 14: and nothing else is - there is no raw text fallback"""
    assert find_markers('s = "see # FIXME here"\nvalues = (1,\n') == []
    assert find_markers('a = 1  # TODO real\ns = "not # FIXME"\nt = [\n') == [(1, "TODO")]


def test_rule15_worked_example():
    """Rule 15: Example: 'x = 1  # TODO fix' on line 1 -> [(1, 'TODO')]."""
    assert find_markers("x = 1  # TODO fix") == [(1, "TODO")]
