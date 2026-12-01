import pytest

from src.solution import expand_ipv6, normalize_ipv6


def test_expand_uses_four_lowercase_digits():
    assert expand_ipv6("2001:DB8::1") == "2001:0db8:0000:0000:0000:0000:0000:0001"


def test_single_zero_group_is_not_compressed():
    assert normalize_ipv6("2001:db8:0:1:1:1:1:1") == "2001:db8:0:1:1:1:1:1"


def test_wrong_group_count_raises_value_error():
    with pytest.raises(ValueError):
        expand_ipv6("1:2:3:4:5:6:7")
    with pytest.raises(ValueError):
        expand_ipv6("1:2:3:4:5:6:7:8:9")
    with pytest.raises(ValueError):
        expand_ipv6("1:2:3:4:5:6:7:8::")


def test_invalid_groups_raise_value_error():
    for bad in ("12345::1", "g::1", "1:::2", ":1:2:3:4:5:6:7", "1:2:3:4:5:6:7:"):
        with pytest.raises(ValueError):
            expand_ipv6(bad)


def test_zone_prefix_and_brackets_raise_value_error():
    for bad in ("fe80::1%eth0", "2001:db8::/32", "[::1]"):
        with pytest.raises(ValueError):
            normalize_ipv6(bad)


def test_bad_embedded_ipv4_raises_value_error():
    with pytest.raises(ValueError):
        expand_ipv6("::ffff:256.0.0.1")
    with pytest.raises(ValueError):
        expand_ipv6("::1.2.3.4:5")


def test_embedded_255_and_seven_groups_with_double_colon():
    assert normalize_ipv6("::ffff:255.255.255.255") == "::ffff:ffff:ffff"
    assert expand_ipv6("1:2:3:4:5:6:7::") == "0001:0002:0003:0004:0005:0006:0007:0000"
    assert normalize_ipv6("::1:2:3:4:5:6:7") == "0:1:2:3:4:5:6:7"


def test_trailing_newline_in_a_group_raises_value_error():
    with pytest.raises(ValueError):
        expand_ipv6("1:2:3:4:5:6:7:8\n")
    with pytest.raises(ValueError):
        normalize_ipv6("::1\n")
