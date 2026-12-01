import pytest

from src.solution import compare, parse_semver, satisfies, sort_versions


def test_parse_fields():
    assert parse_semver("1.2.3") == (1, 2, 3, (), "")
    assert parse_semver("1.2.3-alpha.1.x-y+exp.sha.5114f85") == (1, 2, 3, ("alpha", 1, "x-y"), "exp.sha.5114f85")


def test_numeric_fields_compare_numerically_not_lexically():
    assert compare("1.10.0", "1.9.0") == 1
    assert compare("2.0.0", "10.0.0") == -1
    assert compare("1.0.10", "1.0.9") == 1


def test_non_str_raises_type_error():
    with pytest.raises(TypeError):
        parse_semver(123)
    with pytest.raises(TypeError):
        compare("1.0.0", None)


def test_build_metadata_ignored_and_sort_is_stable():
    assert compare("1.0.0+a", "1.0.0+b") == 0
    assert sort_versions(["1.0.0+b", "1.0.0+a", "0.1.0"]) == ["0.1.0", "1.0.0+b", "1.0.0+a"]


def test_zero_versions_and_leading_zero_rules():
    assert parse_semver("0.0.0") == (0, 0, 0, (), "")
    assert parse_semver("1.0.0-0.3.7") == (1, 0, 0, (0, 3, 7), "")
    assert parse_semver("1.0.0-x.7.z.92") == (1, 0, 0, ("x", 7, "z", 92), "")


def test_sort_returns_new_list():
    versions = ["1.0.0", "0.1.0"]
    result = sort_versions(versions)
    assert result == ["0.1.0", "1.0.0"]
    assert versions == ["1.0.0", "0.1.0"]


def test_trailing_newline_unicode_digits_and_invalid_singleton_are_rejected():
    for bad in ("1.2.3\n", "1.2.\u0663", "1.2.3-\u0663"):
        with pytest.raises(ValueError):
            parse_semver(bad)
    with pytest.raises(ValueError):
        sort_versions(["invalid"])
    with pytest.raises(ValueError):
        sort_versions(["1.0.0", "1.2.3\n"])
