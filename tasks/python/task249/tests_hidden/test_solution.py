import pytest

from src.solution import expand_ipv6, normalize_ipv6


def test_worked_examples():
    assert normalize_ipv6("2001:0db8:0000:0000:0000:0000:0000:0001") == "2001:db8::1"
    assert normalize_ipv6("1:0:0:2:0:0:0:3") == "1:0:0:2::3"
    assert expand_ipv6("::ffff:192.0.2.1") == "0000:0000:0000:0000:0000:ffff:c000:0201"


def test_two_double_colons_raise_value_error():
    with pytest.raises(ValueError):
        normalize_ipv6("1::2::3")


def test_first_of_equal_runs_is_compressed():
    assert normalize_ipv6("1:0:0:2:0:0:3:4") == "1::2:0:0:3:4"


def test_all_zero_and_loopback():
    assert normalize_ipv6("0:0:0:0:0:0:0:0") == "::"
    assert normalize_ipv6("::1") == "::1"
    assert normalize_ipv6("1::") == "1::"
    assert expand_ipv6("::") == "0000:0000:0000:0000:0000:0000:0000:0000"


def test_embedded_ipv4_is_converted_and_not_preserved():
    assert normalize_ipv6("::ffff:192.0.2.128") == "::ffff:c000:280"
    assert normalize_ipv6("64:ff9b::192.0.2.33") == "64:ff9b::c000:221"


def test_longer_later_run_wins():
    assert normalize_ipv6("1:0:0:2:0:0:0:3") == "1:0:0:2::3"
    assert normalize_ipv6("0:0:1:0:0:0:0:1") == "0:0:1::1"


def test_non_str_raises_type_error():
    with pytest.raises(TypeError):
        normalize_ipv6(None)


def test_embedded_ipv4_before_double_colon_raises_value_error():
    with pytest.raises(ValueError):
        expand_ipv6("192.0.2.1::")
    with pytest.raises(ValueError):
        normalize_ipv6("::ffff:192.0.2.1::")
