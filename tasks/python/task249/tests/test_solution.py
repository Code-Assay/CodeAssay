import pytest

from src.solution import expand_ipv6, normalize_ipv6


def test_worked_examples():
    assert normalize_ipv6("2001:0db8:0000:0000:0000:0000:0000:0001") == "2001:db8::1"
    assert normalize_ipv6("1:0:0:2:0:0:0:3") == "1:0:0:2::3"
    assert expand_ipv6("::ffff:192.0.2.1") == "0000:0000:0000:0000:0000:ffff:c000:0201"


def test_expand_uses_four_lowercase_digits():
    assert expand_ipv6("2001:DB8::1") == "2001:0db8:0000:0000:0000:0000:0000:0001"


def test_two_double_colons_raise_value_error():
    with pytest.raises(ValueError):
        normalize_ipv6("1::2::3")


def test_single_zero_group_is_not_compressed():
    assert normalize_ipv6("2001:db8:0:1:1:1:1:1") == "2001:db8:0:1:1:1:1:1"


def test_first_of_equal_runs_is_compressed():
    assert normalize_ipv6("1:0:0:2:0:0:3:4") == "1::2:0:0:3:4"


def test_wrong_group_count_raises_value_error():
    with pytest.raises(ValueError):
        expand_ipv6("1:2:3:4:5:6:7")
    with pytest.raises(ValueError):
        expand_ipv6("1:2:3:4:5:6:7:8:9")
    with pytest.raises(ValueError):
        expand_ipv6("1:2:3:4:5:6:7:8::")


def test_all_zero_and_loopback():
    assert normalize_ipv6("0:0:0:0:0:0:0:0") == "::"
    assert normalize_ipv6("::1") == "::1"
    assert normalize_ipv6("1::") == "1::"
    assert expand_ipv6("::") == "0000:0000:0000:0000:0000:0000:0000:0000"


def test_invalid_groups_raise_value_error():
    for bad in ("12345::1", "g::1", "1:::2", ":1:2:3:4:5:6:7", "1:2:3:4:5:6:7:"):
        with pytest.raises(ValueError):
            expand_ipv6(bad)


def test_embedded_ipv4_is_converted_and_not_preserved():
    assert normalize_ipv6("::ffff:192.0.2.128") == "::ffff:c000:280"
    assert normalize_ipv6("64:ff9b::192.0.2.33") == "64:ff9b::c000:221"


def test_zone_prefix_and_brackets_raise_value_error():
    for bad in ("fe80::1%eth0", "2001:db8::/32", "[::1]"):
        with pytest.raises(ValueError):
            normalize_ipv6(bad)


def test_longer_later_run_wins():
    assert normalize_ipv6("1:0:0:2:0:0:0:3") == "1:0:0:2::3"
    assert normalize_ipv6("0:0:1:0:0:0:0:1") == "0:0:1::1"


def test_bad_embedded_ipv4_raises_value_error():
    with pytest.raises(ValueError):
        expand_ipv6("::ffff:256.0.0.1")
    with pytest.raises(ValueError):
        expand_ipv6("::1.2.3.4:5")


def test_non_str_raises_type_error():
    with pytest.raises(TypeError):
        normalize_ipv6(None)


def test_embedded_255_and_seven_groups_with_double_colon():
    assert normalize_ipv6("::ffff:255.255.255.255") == "::ffff:ffff:ffff"
    assert expand_ipv6("1:2:3:4:5:6:7::") == "0001:0002:0003:0004:0005:0006:0007:0000"
    assert normalize_ipv6("::1:2:3:4:5:6:7") == "0:1:2:3:4:5:6:7"


def test_embedded_ipv4_before_double_colon_raises_value_error():
    with pytest.raises(ValueError):
        expand_ipv6("192.0.2.1::")
    with pytest.raises(ValueError):
        normalize_ipv6("::ffff:192.0.2.1::")


def test_trailing_newline_in_a_group_raises_value_error():
    with pytest.raises(ValueError):
        expand_ipv6("1:2:3:4:5:6:7:8\n")
    with pytest.raises(ValueError):
        normalize_ipv6("::1\n")
