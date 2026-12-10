import pytest

from src.solution import cidr_contains


def test_rule02_cidr_without_slash_raises():
    """Rule 2: cidr must have exactly one '/' [...] Raise ValueError on any malformed cidr or ip: [...] missing [...] '/'"""
    with pytest.raises(ValueError):
        cidr_contains("10.0.0.5", "10.0.0.5")
    with pytest.raises(ValueError):
        cidr_contains("172.16.0.0", "172.16.3.4")


def test_rule03_cidr_with_two_slashes_raises():
    """Rule 3: Raise ValueError on any malformed cidr or ip: [...] extra '/'"""
    with pytest.raises(ValueError):
        cidr_contains("10.0.0.0/8/8", "10.0.0.1")
    with pytest.raises(ValueError):
        cidr_contains("172.16.0.0/12/", "172.16.0.1")


def test_rule04_octet_that_is_not_a_number_raises():
    """Rule 4: each dotted-decimal octet must be an integer [...] Raise ValueError on any malformed cidr or ip"""
    with pytest.raises(ValueError):
        cidr_contains("10.x.0.0/8", "10.0.0.1")
    with pytest.raises(ValueError):
        cidr_contains("10.0.0.0/8", "a.b.c.d")
    with pytest.raises(ValueError):
        cidr_contains("10.0.0.0/8", "10.0..1")


def test_rule05_octet_above_255_raises():
    """Rule 5: 0-255 [...] Raise ValueError on any malformed cidr or ip: [...] octet out of range"""
    with pytest.raises(ValueError):
        cidr_contains("172.16.0.999/12", "172.16.0.1")
    with pytest.raises(ValueError):
        cidr_contains("10.0.0.0/8", "10.0.0.256")
    with pytest.raises(ValueError):
        cidr_contains("10.0.0.0/8", "256.0.0.1")


def test_rule06_octet_with_leading_zero_raises():
    """Rule 6: written with no leading zeros (so '0' is valid but '00' and '007' are not) [...] Raise ValueError on any malformed cidr or ip: [...] leading-zero octet"""
    with pytest.raises(ValueError):
        cidr_contains("10.00.0.0/8", "10.0.0.1")
    with pytest.raises(ValueError):
        cidr_contains("10.0.0.0/8", "10.0.0.007")


def test_rule07_prefix_that_is_not_an_integer_raises():
    """Rule 7: the prefix length must be an integer [...] Raise ValueError on any malformed cidr or ip: [...] non-integer prefix"""
    with pytest.raises(ValueError):
        cidr_contains("10.0.0.0/abc", "10.0.0.1")
    with pytest.raises(ValueError):
        cidr_contains("10.0.0.0/1e1", "10.0.0.1")
    with pytest.raises(ValueError):
        cidr_contains("10.0.0.0/8.0", "10.0.0.1")


def test_rule10_host_bits_of_the_network_part_are_ignored():
    """Rule 10: Host bits set in the network part are ignored"""
    assert cidr_contains("10.1.2.3/8", "10.200.0.1")
    assert cidr_contains("172.16.5.9/16", "172.16.250.250")


def test_rule11_prefix_zero_matches_every_address():
    """Rule 11: prefix 0 gives mask 0 so everything matches"""
    assert cidr_contains("0.0.0.0/0", "203.0.113.77")
    assert cidr_contains("0.0.0.0/0", "255.255.255.255")
    assert cidr_contains("0.0.0.0/0", "0.0.0.1")
