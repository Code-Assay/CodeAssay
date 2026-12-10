from src.solution import title_case


def test_rule06_single_uppercase_letter_is_not_an_acronym():
    """Rule 6: and that has at least two letters"""
    assert title_case("plan A today") == "Plan a Today"
    assert title_case("vitamin C tablets", frozenset({"c"})) == "Vitamin c Tablets"


def test_rule07_other_words_are_lowercased_before_capitalizing():
    """Rule 7: Otherwise the word is lowercased"""
    assert title_case("gREEN aPPLE pIE") == "Green Apple Pie"
    assert title_case("McDonald farm") == "Mcdonald Farm"


def test_rule11_small_words_are_compared_lowercased():
    """Rule 11: (compared lowercased)"""
    assert title_case("War And Peace") == "War and Peace"
    assert title_case("jack Of all trades") == "Jack of All Trades"
    assert title_case("one Per customer", frozenset({"per"})) == "One per Customer"


def test_rule13_small_word_as_last_word_is_capitalized():
    """Rule 13: unless it is [...] the last word"""
    assert title_case("what is it for") == "What Is It For"
    assert title_case("something to look at") == "Something to Look At"


def test_rule17_small_first_part_of_the_first_word_is_capitalized():
    """Rule 17: except the first part of the first word"""
    assert title_case("in-flight meals") == "In-Flight Meals"
    assert title_case("on-and-off switch") == "On-and-Off Switch"


def test_rule18_small_last_part_of_the_last_word_is_capitalized():
    """Rule 18: and the last part of the last word"""
    assert title_case("time to check-in") == "Time to Check-In"
    assert title_case("what a turn-on") == "What a Turn-On"
