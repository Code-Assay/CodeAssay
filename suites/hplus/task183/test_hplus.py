import pytest

from src.solution import LegacyUser, UserAdapter, adapt_all


def test_rule02_legacy_user_accepts_any_strings():
    """Rule 2: its constructor performs no validation"""
    LegacyUser("", "")
    LegacyUser("Cher", "-1")
    LegacyUser("a, b, c", "4.5")


def test_rule09_adapter_can_be_built_over_malformed_data():
    """Rule 9: (not in __init__)"""
    UserAdapter(LegacyUser("Madonna", "30"))
    UserAdapter(LegacyUser("Curie, Marie", "n/a"))
    UserAdapter(LegacyUser("", ""))


def test_rule10_name_needs_exactly_one_separator():
    '''Rule 10: .full must contain exactly one ", " separator [...] otherwise the name methods raise ValueError'''
    with pytest.raises(ValueError):
        UserAdapter(LegacyUser("Mononym", "5")).last_name()
    with pytest.raises(ValueError):
        UserAdapter(LegacyUser("Smith,Jane", "5")).display_name()
    with pytest.raises(ValueError):
        UserAdapter(LegacyUser("Ng, An, Jr", "5")).first_name()


def test_rule11_empty_last_name_raises():
    """Rule 11: a non-empty last name [...] otherwise the name methods raise ValueError"""
    with pytest.raises(ValueError):
        UserAdapter(LegacyUser(", Ada", "3")).first_name()
    with pytest.raises(ValueError):
        UserAdapter(LegacyUser("   , Ada", "3")).display_name()


def test_rule12_empty_first_name_raises():
    """Rule 12: a non-empty first name [...] otherwise the name methods raise ValueError"""
    with pytest.raises(ValueError):
        UserAdapter(LegacyUser("Lovelace, ", "3")).last_name()
    with pytest.raises(ValueError):
        UserAdapter(LegacyUser("Lovelace,    ", "3")).display_name()


def test_rule13_whitespace_around_each_part_is_stripped():
    """Rule 13: after stripping surrounding whitespace from each part"""
    u = UserAdapter(LegacyUser("  Hopper ,   Grace  ", "1"))
    assert u.first_name() == "Grace"
    assert u.last_name() == "Hopper"
    assert u.display_name() == "Grace Hopper"
    v = UserAdapter(LegacyUser("Turing, \tAlan\n", "1"))
    assert v.first_name() == "Alan"


def test_rule14_age_with_a_character_that_is_no_digit_raises():
    """Rule 14: .age_str must consist only of decimal digits [...] otherwise age() raises ValueError"""
    with pytest.raises(ValueError):
        UserAdapter(LegacyUser("A, B", "+7")).age()
    with pytest.raises(ValueError):
        UserAdapter(LegacyUser("A, B", "1_0")).age()
    with pytest.raises(ValueError):
        UserAdapter(LegacyUser("A, B", "12.0")).age()


def test_rule17_adapt_all_returns_a_list():
    """Rule 17: adapt_all(legacy_users: list) -> list"""
    assert isinstance(adapt_all([LegacyUser("Kay, Alan", "80")]), list)
    assert isinstance(adapt_all([]), list)


def test_rule18_adapt_all_wraps_each_element():
    """Rule 18: returns a list of UserAdapter wrapping each element"""
    adapters = adapt_all([LegacyUser("Kay, Alan", "80"), LegacyUser("Liskov, Barbara", "81")])
    assert len(adapters) == 2
    assert all(isinstance(a, UserAdapter) for a in adapters)
    assert sorted(a.last_name() for a in adapters) == ["Kay", "Liskov"]
    assert len(adapt_all([])) == 0


def test_rule19_adapt_all_keeps_the_order_of_the_input():
    """Rule 19: in order"""
    users = [LegacyUser("Moss, Mia", "3"), LegacyUser("Able, Ann", "1"), LegacyUser("Zorn, Zed", "2")]
    adapters = adapt_all(users)
    assert [a.first_name() for a in adapters] == ["Mia", "Ann", "Zed"]
    assert [a.age() for a in adapters] == [3, 1, 2]
