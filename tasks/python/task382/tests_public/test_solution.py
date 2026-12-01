import pytest

from src.solution import contains, parse_cidr, split, subnet_info, summarize


def test_subnet_info_for_a_slash_24():
    assert subnet_info("192.168.1.0/24") == {
        "network": "192.168.1.0",
        "broadcast": "192.168.1.255",
        "netmask": "255.255.255.0",
        "first_host": "192.168.1.1",
        "last_host": "192.168.1.254",
        "host_count": 254,
    }
    assert parse_cidr("192.168.1.0/24") == (0xC0A80100, 24)


def test_slash_31_and_slash_32_host_rules():
    info31 = subnet_info("10.0.0.2/31")
    assert (info31["first_host"], info31["last_host"], info31["host_count"]) == ("10.0.0.2", "10.0.0.3", 2)
    info32 = subnet_info("10.0.0.7/32")
    assert info32["network"] == info32["broadcast"] == info32["first_host"] == info32["last_host"] == "10.0.0.7"
    assert info32["host_count"] == 1
    assert subnet_info("10.0.0.0/30")["host_count"] == 2


def test_slash_zero_covers_everything():
    info = subnet_info("0.0.0.0/0")
    assert info["netmask"] == "0.0.0.0"
    assert info["broadcast"] == "255.255.255.255"
    assert info["host_count"] == 2 ** 32 - 2
    assert info["first_host"] == "0.0.0.1"
    assert contains("0.0.0.0/0", "203.0.113.9") is True
    assert parse_cidr("255.255.255.255/32") == (0xFFFFFFFF, 32)


def test_split_prefix_validation():
    with pytest.raises(ValueError):
        split("10.0.0.0/24", 23)
    with pytest.raises(ValueError):
        split("10.0.0.0/24", 33)
    with pytest.raises(TypeError):
        split("10.0.0.0/24", True)
    with pytest.raises(TypeError):
        split("10.0.0.0/24", "26")


def test_split_to_same_prefix_and_slash_32():
    assert split("10.0.0.0/24", 24) == ["10.0.0.0/24"]
    assert split("10.0.0.5/32", 32) == ["10.0.0.5/32"]
    assert split("10.0.0.0/31", 32) == ["10.0.0.0/32", "10.0.0.1/32"]


def test_summarize_merges_repeatedly_but_only_siblings():
    quarters = ["10.0.0.192/26", "10.0.0.0/26", "10.0.0.128/26", "10.0.0.64/26"]
    assert summarize(quarters) == ["10.0.0.0/24"]
    assert summarize(["10.0.0.128/25", "10.0.1.0/25"]) == ["10.0.0.128/25", "10.0.1.0/25"]
    assert summarize(["10.0.1.0/24", "10.0.2.0/24"]) == ["10.0.1.0/24", "10.0.2.0/24"]
    assert summarize(["10.0.2.0/24", "10.0.3.0/24"]) == ["10.0.2.0/23"]


def test_summarize_with_invalid_entry_raises():
    with pytest.raises(ValueError):
        summarize(["10.0.0.0/24", "10.0.0.1/24"])
    with pytest.raises(TypeError):
        summarize(["10.0.0.0/24", 5])


def test_trailing_newline_in_octet_or_prefix_is_malformed():
    for bad in ("10.0.0.0/24\n", "10.0.0.0\n/24", "10.0.0\n.0/24"):
        with pytest.raises(ValueError):
            parse_cidr(bad)
    assert subnet_info("10.0.0.1/32")["netmask"] == "255.255.255.255"
