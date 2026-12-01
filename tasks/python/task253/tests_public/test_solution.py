import pytest

from src.solution import is_subdomain_of, split_domain, validate_hostname


def test_single_label_hostname_is_valid():
    assert validate_hostname("localhost") == "localhost"


def test_label_length_boundaries():
    assert validate_hostname("a" * 63 + ".com") == "a" * 63 + ".com"
    with pytest.raises(ValueError):
        validate_hostname("a" * 64 + ".com")


def test_empty_labels_and_bad_characters_raise_value_error():
    for bad in ("", ".", "a..b.com", ".a.com", "a_b.com", "a b.com", "exaémple.com"):
        with pytest.raises(ValueError):
            validate_hostname(bad)


def test_hyphen_at_label_ends_is_rejected_but_inside_is_fine():
    assert validate_hostname("my-host.example.com") == "my-host.example.com"
    with pytest.raises(ValueError):
        validate_hostname("my-.example.com")
    with pytest.raises(ValueError):
        validate_hostname("host.-example.com")


def test_split_domain_single_label_raises_value_error():
    with pytest.raises(ValueError):
        split_domain("localhost")


def test_non_str_raises_type_error():
    with pytest.raises(TypeError):
        validate_hostname(123)


def test_single_character_hostname_is_valid():
    assert validate_hostname("a") == "a"
    assert validate_hostname("A.") == "a"
