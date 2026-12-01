# task253: Hostname Validator

## Description

Implement validate_hostname(name: str) -> str, is_subdomain_of(name: str, parent: str) -> bool, and split_domain(name: str) -> tuple[str, str]. validate_hostname applies the RFC 1123 rules and returns the name lowercased with at most one trailing dot removed, or raises ValueError with a reason: the input must be a str (TypeError otherwise); after removing one trailing dot the total length must be 1 to 253 characters; labels are separated by single dots, so an empty label (leading, doubled, or only a dot) is invalid; each label is 1 to 63 characters consisting only of ASCII letters, digits, and hyphens and does not start or end with a hyphen; the last label must contain at least one letter, so a dotted decimal IPv4 address is rejected; any non-ASCII character is rejected. is_subdomain_of validates both arguments and returns True when the name equals the parent or ends with '.' followed by the parent. split_domain validates the name and returns (host_part, registrable_suffix) where the suffix is the last two labels joined by a dot and host_part is everything before them, or '' when the name has exactly two labels; a name with a single label raises ValueError. Example: validate_hostname('Example.COM.') == 'example.com'; validate_hostname('-bad.com') raises ValueError; is_subdomain_of('a.b.example.com', 'EXAMPLE.com') is True; split_domain('www.example.co') == ('www', 'example.co').

## Reference solution (src/solution.py)

```python
import re

_LABEL = re.compile(r"^[A-Za-z0-9]([A-Za-z0-9-]{0,61}[A-Za-z0-9])?$")


def validate_hostname(name: str) -> str:
    if not isinstance(name, str):
        raise TypeError("hostname must be a str")
    if not name.isascii():
        raise ValueError("hostname contains non-ASCII characters")
    if name.endswith("."):
        name = name[:-1]
    if not 1 <= len(name) <= 253:
        raise ValueError("hostname length must be 1 to 253 characters")
    labels = name.split(".")
    for label in labels:
        if not _LABEL.fullmatch(label):
            raise ValueError(f"invalid label: {label!r}")
    if not any(ch.isalpha() for ch in labels[-1]):
        raise ValueError("last label must contain a letter")
    return name.lower()


def is_subdomain_of(name: str, parent: str) -> bool:
    child = validate_hostname(name)
    parent = validate_hostname(parent)
    return child == parent or child.endswith("." + parent)


def split_domain(name: str) -> tuple[str, str]:
    host = validate_hostname(name)
    labels = host.split(".")
    if len(labels) < 2:
        raise ValueError("a single label has no registrable suffix")
    return ".".join(labels[:-2]), ".".join(labels[-2:])
```

## Full test suite (tests/test_solution.py)

```python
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
```
