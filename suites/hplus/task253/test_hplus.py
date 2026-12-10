import pytest

from src.solution import split_domain, validate_hostname


def test_rule06_input_that_is_not_a_str_raises_type_error():
    """Rule 6: the input must be a str (TypeError otherwise)"""
    for bad in (None, 42, 3.5, b"example.com", ["example.com"]):
        with pytest.raises(TypeError):
            validate_hostname(bad)


def test_rule07_length_is_counted_without_the_trailing_dot():
    """Rule 7: after removing one trailing dot"""
    name = ".".join(["b" * 63, "c" * 63, "d" * 63, "e" * 61])
    assert len(name) == 253
    assert validate_hostname(name + ".") == name
    other = ".".join(["x" * 50] * 4 + ["y" * 49])
    assert len(other) == 253
    assert validate_hostname(other + ".") == other


def test_rule09_leading_dot_is_invalid():
    """Rule 9: an empty label (leading [...] is invalid"""
    for bad in (".example.org", ".intranet", ".www.example.org."):
        with pytest.raises(ValueError):
            validate_hostname(bad)


def test_rule10_doubled_dot_is_invalid():
    """Rule 10: doubled"""
    for bad in ("example..org", "www..example.org", "a.b..c.d."):
        with pytest.raises(ValueError):
            validate_hostname(bad)


def test_rule11_name_that_is_only_a_dot_is_invalid():
    """Rule 11: or only a dot"""
    with pytest.raises(ValueError):
        validate_hostname(".")


def test_rule12_label_longer_than_63_characters_is_invalid():
    """Rule 12: each label is 1 to 63 characters"""
    longest = "www." + "b" * 63 + ".org"
    assert validate_hostname(longest) == longest
    for bad in ("www." + "b" * 64 + ".org", "example." + "c" * 64, "d" * 70):
        with pytest.raises(ValueError):
            validate_hostname(bad)


def test_rule15_label_that_ends_with_a_hyphen_is_invalid():
    """Rule 15: or end with a hyphen"""
    for bad in ("host-.example.org", "www.example-.org", "example.org-", "a-"):
        with pytest.raises(ValueError):
            validate_hostname(bad)


def test_rule17_non_ascii_character_is_rejected():
    """Rule 17: any non-ASCII character is rejected"""
    munich = "münchen.de"
    cyrillic = "пример.com"
    chinese_last_label = "example.中国"
    arabic_digit = "host٣.example.org"
    for bad in (munich, cyrillic, chinese_last_label, arabic_digit):
        with pytest.raises(ValueError):
            validate_hostname(bad)


def test_rule22_split_domain_refuses_an_invalid_name():
    """Rule 22: split_domain validates the name"""
    for bad in ("bad-.example.org", "www..example.org", "exa_mple.co.uk", "10.20.30.40", "www.example.org.."):
        with pytest.raises(ValueError):
            split_domain(bad)


def test_rule27_split_domain_of_a_single_label_raises_value_error():
    """Rule 27: a name with a single label raises ValueError"""
    for name in ("intranet", "Router.", "x1"):
        with pytest.raises(ValueError):
            split_domain(name)
