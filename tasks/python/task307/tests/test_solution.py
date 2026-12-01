import pytest

from src.solution import compare, parse_semver, satisfies, sort_versions


def test_worked_examples():
    assert compare("1.0.0-alpha", "1.0.0") == -1
    assert compare("1.0.0-alpha.1", "1.0.0-alpha.beta") == -1
    assert compare("1.0.0-beta.11", "1.0.0-rc.1") == -1
    assert compare("1.0.0+build.7", "1.0.0") == 0
    assert sort_versions(["1.0.0", "1.0.0-rc.1", "0.9.9"]) == ["0.9.9", "1.0.0-rc.1", "1.0.0"]


def test_parse_fields():
    assert parse_semver("1.2.3") == (1, 2, 3, (), "")
    assert parse_semver("1.2.3-alpha.1.x-y+exp.sha.5114f85") == (1, 2, 3, ("alpha", 1, "x-y"), "exp.sha.5114f85")


def test_invalid_versions_raise_value_error():
    for bad in ("1.2", "01.2.3", "1.2.3-", "1.2.3-a..b", "v1.2.3", " 1.2.3", "1.2.3-01", "1.2.3+", "1.2.3-é"):
        with pytest.raises(ValueError):
            parse_semver(bad)


def test_numeric_fields_compare_numerically_not_lexically():
    assert compare("1.10.0", "1.9.0") == 1
    assert compare("2.0.0", "10.0.0") == -1
    assert compare("1.0.10", "1.0.9") == 1


def test_spec_precedence_chain():
    chain = ["1.0.0-alpha", "1.0.0-alpha.1", "1.0.0-alpha.beta", "1.0.0-beta", "1.0.0-beta.2",
             "1.0.0-beta.11", "1.0.0-rc.1", "1.0.0"]
    for earlier, later in zip(chain, chain[1:]):
        assert compare(earlier, later) == -1
        assert compare(later, earlier) == 1
    assert sort_versions(list(reversed(chain))) == chain


def test_non_str_raises_type_error():
    with pytest.raises(TypeError):
        parse_semver(123)
    with pytest.raises(TypeError):
        compare("1.0.0", None)


def test_prerelease_shorter_list_is_lower_and_numeric_below_alpha():
    assert compare("1.0.0-a", "1.0.0-a.1") == -1
    assert compare("1.0.0-1", "1.0.0-a") == -1
    assert compare("1.0.0-a", "1.0.0-B") == 1


def test_build_metadata_ignored_and_sort_is_stable():
    assert compare("1.0.0+a", "1.0.0+b") == 0
    assert sort_versions(["1.0.0+b", "1.0.0+a", "0.1.0"]) == ["0.1.0", "1.0.0+b", "1.0.0+a"]


def test_satisfies():
    assert satisfies("1.2.3", "1.2.3") is True
    assert satisfies("1.2.4", "1.2.3") is True
    assert satisfies("1.2.3-rc.1", "1.2.3") is False
    assert satisfies("2.0.0-alpha", "1.9.9") is True


def test_zero_versions_and_leading_zero_rules():
    assert parse_semver("0.0.0") == (0, 0, 0, (), "")
    assert parse_semver("1.0.0-0.3.7") == (1, 0, 0, (0, 3, 7), "")
    assert parse_semver("1.0.0-x.7.z.92") == (1, 0, 0, ("x", 7, "z", 92), "")


def test_alphanumeric_identifier_with_leading_zero_is_allowed():
    assert parse_semver("1.0.0-0a") == (1, 0, 0, ("0a",), "")
    assert parse_semver("1.0.0+001") == (1, 0, 0, (), "001")


def test_sort_returns_new_list():
    versions = ["1.0.0", "0.1.0"]
    result = sort_versions(versions)
    assert result == ["0.1.0", "1.0.0"]
    assert versions == ["1.0.0", "0.1.0"]


def test_equal_prerelease_versions_compare_as_zero():
    assert compare("1.0.0-rc.1", "1.0.0-rc.1") == 0
    assert compare("1.0.0-alpha.beta", "1.0.0-alpha.beta+build") == 0
    assert satisfies("1.0.0-rc.1", "1.0.0-rc.1") is True


def test_trailing_newline_unicode_digits_and_invalid_singleton_are_rejected():
    for bad in ("1.2.3\n", "1.2.\u0663", "1.2.3-\u0663"):
        with pytest.raises(ValueError):
            parse_semver(bad)
    with pytest.raises(ValueError):
        sort_versions(["invalid"])
    with pytest.raises(ValueError):
        sort_versions(["1.0.0", "1.2.3\n"])
