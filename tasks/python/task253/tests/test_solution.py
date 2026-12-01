import pytest

from src.solution import is_subdomain_of, split_domain, validate_hostname


def test_worked_examples():
    assert validate_hostname("Example.COM.") == "example.com"
    with pytest.raises(ValueError):
        validate_hostname("-bad.com")
    assert is_subdomain_of("a.b.example.com", "EXAMPLE.com") is True
    assert split_domain("www.example.co") == ("www", "example.co")


def test_single_label_hostname_is_valid():
    assert validate_hostname("localhost") == "localhost"


def test_ipv4_literal_is_rejected():
    with pytest.raises(ValueError):
        validate_hostname("192.168.0.1")


def test_label_length_boundaries():
    assert validate_hostname("a" * 63 + ".com") == "a" * 63 + ".com"
    with pytest.raises(ValueError):
        validate_hostname("a" * 64 + ".com")


def test_total_length_boundaries():
    label = "a" * 63
    ok = ".".join([label, label, label, "a" * 61])  # 63*3 + 3 dots + 61 = 253
    assert len(ok) == 253
    assert validate_hostname(ok) == ok
    with pytest.raises(ValueError):
        validate_hostname(ok + "a")


def test_empty_labels_and_bad_characters_raise_value_error():
    for bad in ("", ".", "a..b.com", ".a.com", "a_b.com", "a b.com", "exaémple.com"):
        with pytest.raises(ValueError):
            validate_hostname(bad)


def test_only_one_trailing_dot_is_removed():
    assert validate_hostname("a.com.") == "a.com"
    with pytest.raises(ValueError):
        validate_hostname("a.com..")


def test_hyphen_at_label_ends_is_rejected_but_inside_is_fine():
    assert validate_hostname("my-host.example.com") == "my-host.example.com"
    with pytest.raises(ValueError):
        validate_hostname("my-.example.com")
    with pytest.raises(ValueError):
        validate_hostname("host.-example.com")


def test_is_subdomain_of_requires_label_boundary():
    assert is_subdomain_of("example.com", "example.com") is True
    assert is_subdomain_of("badexample.com", "example.com") is False
    assert is_subdomain_of("example.com", "a.example.com") is False


def test_split_domain_single_label_raises_value_error():
    with pytest.raises(ValueError):
        split_domain("localhost")


def test_split_domain_two_labels_gives_empty_host_part():
    assert split_domain("Example.COM") == ("", "example.com")
    assert split_domain("a.b.c.d") == ("a.b", "c.d")


def test_non_str_raises_type_error():
    with pytest.raises(TypeError):
        validate_hostname(123)


def test_last_label_with_digits_and_a_letter_is_valid():
    assert validate_hostname("host.x1") == "host.x1"
    with pytest.raises(ValueError):
        validate_hostname("host.123")


def test_single_character_hostname_is_valid():
    assert validate_hostname("a") == "a"
    assert validate_hostname("A.") == "a"


def test_trailing_newline_in_a_label_is_rejected():
    with pytest.raises(ValueError):
        validate_hostname("example.com\n")
    with pytest.raises(ValueError):
        validate_hostname("example\n.com")
    with pytest.raises(ValueError):
        is_subdomain_of("a.example.com\n", "example.com")
