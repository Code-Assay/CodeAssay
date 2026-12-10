import pytest

from src.solution import compare, parse_semver, sort_versions


def test_rule02_part_that_is_negative_or_no_number_raises_value_error():
    """Rule 2: each part is a non-negative integer [...] Anything else [...] raises ValueError"""
    for bad in ("-1.2.3", "1.-2.3", "1.b.3", "1.2.3a"):
        with pytest.raises(ValueError):
            parse_semver(bad)


def test_rule09_numeric_identifiers_are_int_and_the_others_str():
    """Rule 9: numeric ones converted to int and the others kept as str"""
    assert parse_semver("2.1.0-rc.12") == (2, 1, 0, ("rc", 12), "")
    assert parse_semver("0.3.0-7") == (0, 3, 0, (7,), "")
    assert parse_semver("4.5.6-10.b.0.x9") == (4, 5, 6, (10, "b", 0, "x9"), "")


def test_rule12_trailing_newline_or_other_outer_whitespace_raises_value_error():
    """Rule 12: leading or trailing whitespace (a trailing newline included) [...] raises ValueError"""
    for bad in ("2.0.0\n", "1.0.0-rc.1\n", "1.0.0+b7\n", "2.0.0 ", "\t2.0.0", "2.0.0\r\n"):
        with pytest.raises(ValueError):
            parse_semver(bad)


def test_rule14_digits_of_other_scripts_raise_value_error():
    """Rule 14: or digits outside ASCII 0-9, raises ValueError"""
    for bad in ("１.2.3", "1.2.१", "1.2.3-７", "1.2.3-rc.٩", "1.2.3+٥"):
        with pytest.raises(ValueError):
            parse_semver(bad)


def test_rule15_value_that_is_not_a_str_raises_type_error():
    """Rule 15: non-str input raises TypeError"""
    for bad in (None, 1.5, b"1.2.3", ["1.2.3"], (1, 2, 3)):
        with pytest.raises(TypeError):
            parse_semver(bad)


def test_rule16_list_with_one_invalid_version_raises_value_error():
    """Rule 16: sort_versions validates every element with parse_semver first, so a list holding one invalid version raises ValueError too"""
    for bad in (["1.2"], ["01.0.0"], ["x"], ["1.0.0", "2.0"], ["3.0", "1.0.0", "2.0.0"]):
        with pytest.raises(ValueError):
            sort_versions(bad)


def test_rule19_parts_of_several_digits_compare_as_numbers():
    """Rule 19: major, minor, patch numerically"""
    assert compare("1.2.10", "1.2.9") == 1
    assert compare("1.20.0", "1.3.0") == 1
    assert compare("9.0.0", "12.0.0") == -1
    assert sort_versions(["1.100.0", "1.20.0", "1.3.0"]) == ["1.3.0", "1.20.0", "1.100.0"]


def test_rule27_result_is_another_list_than_the_argument():
    """Rule 27: sort_versions returns a new list"""
    versions = ["2.0.0", "1.0.0", "1.5.0"]
    result = sort_versions(versions)
    assert isinstance(result, list)
    assert result is not versions
    already = ["0.1.0", "0.2.0"]
    assert sort_versions(already) is not already


def test_rule29_versions_of_equal_precedence_keep_input_order():
    """Rule 29: keeping input order for equal precedence"""
    versions = ["2.0.0+x", "1.0.0+z", "2.0.0+a", "1.0.0+b", "2.0.0"]
    assert sort_versions(versions) == ["1.0.0+z", "1.0.0+b", "2.0.0+x", "2.0.0+a", "2.0.0"]
    same = ["1.0.0-rc.1+2", "1.0.0-rc.1+1", "1.0.0-rc.1"]
    assert sort_versions(same) == ["1.0.0-rc.1+2", "1.0.0-rc.1+1", "1.0.0-rc.1"]
