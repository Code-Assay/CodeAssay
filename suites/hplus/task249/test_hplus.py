import pytest

from src.solution import expand_ipv6, normalize_ipv6


def test_rule01_both_functions_return_a_str():
    """Rule 01: expand_ipv6(text: str) -> str and normalize_ipv6(text: str) -> str"""
    assert isinstance(expand_ipv6("fe80::2"), str)
    assert isinstance(normalize_ipv6("fe80:0:0:0:0:0:0:2"), str)


def test_rule03_double_colon_with_eight_written_groups_raises_value_error():
    """Rule 03: one or more"""
    with pytest.raises(ValueError):
        expand_ipv6("1:2:3:4::5:6:7:8")
    with pytest.raises(ValueError):
        normalize_ipv6("::1:2:3:4:5:6:7:8")


def test_rule16_single_zero_groups_stay_written():
    """Rule 16: and a run of a single zero group never compressed"""
    assert normalize_ipv6("1:2:3:0:5:6:7:8") == "1:2:3:0:5:6:7:8"
    assert normalize_ipv6("1:0:2:0:3:0:4:0") == "1:0:2:0:3:0:4:0"
    assert normalize_ipv6("a:b:c:d:e:f:1:0") == "a:b:c:d:e:f:1:0"


def test_rule19_group_of_five_hex_digits_raises_value_error():
    """Rule 19: a group with more than four hexadecimal digits"""
    with pytest.raises(ValueError):
        expand_ipv6("1:2:3:4:5:6:7:00008")
    with pytest.raises(ValueError):
        normalize_ipv6("abcde::")


def test_rule20_group_with_other_characters_raises_value_error():
    """Rule 20: or with non-hexadecimal characters"""
    for bad in ("::+1", "::0x1", "1:2:3:4:5:6:7: 8", "::1_0"):
        with pytest.raises(ValueError):
            expand_ipv6(bad)


def test_rule21_empty_group_beside_a_double_colon_raises_value_error():
    """Rule 21: an empty group other than those forming '::'"""
    for bad in ("1:2:3::4:", ":1:2::3", "::7:"):
        with pytest.raises(ValueError):
            expand_ipv6(bad)


def test_rule22_three_ten_and_nine_groups_raise_value_error():
    """Rule 22: a total group count other than eight after expansion"""
    with pytest.raises(ValueError):
        expand_ipv6("1:2:3")
    with pytest.raises(ValueError):
        expand_ipv6("1:2:3:4:5:6:7:8:9:a")
    with pytest.raises(ValueError):
        normalize_ipv6("1:2:3:4:5:6:7:1.2.3.4")


def test_rule23_zone_suffix_raises_value_error():
    """Rule 23: a zone suffix after '%'"""
    with pytest.raises(ValueError):
        normalize_ipv6("fe80::2%1")
    with pytest.raises(ValueError):
        expand_ipv6("1:2:3:4:5:6:7:8%eth1")


def test_rule24_prefix_raises_value_error():
    """Rule 24: a prefix after '/'"""
    with pytest.raises(ValueError):
        normalize_ipv6("::/0")
    with pytest.raises(ValueError):
        expand_ipv6("1:2:3:4:5:6:7:8/128")


def test_rule25_square_brackets_raise_value_error():
    """Rule 25: or square brackets"""
    with pytest.raises(ValueError):
        normalize_ipv6("[2001:db8::1]")
    with pytest.raises(ValueError):
        expand_ipv6("[1:2:3:4:5:6:7:8]")


def test_rule26_list_tuple_int_and_bytes_raise_type_error():
    """Rule 26: Input that is not a str raises TypeError"""
    for bad in (["::1"], ("::1",), 1, b"::1"):
        with pytest.raises(TypeError):
            expand_ipv6(bad)
    with pytest.raises(TypeError):
        normalize_ipv6(["1::"])
