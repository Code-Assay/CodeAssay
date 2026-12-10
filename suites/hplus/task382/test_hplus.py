import pytest

from src.solution import parse_cidr, split, subnet_info, summarize


def test_rule03_octet_with_a_leading_zero_is_refused():
    """Rule 3: 0 to 255 written without leading zeros (a single '0' is allowed)"""
    for bad in ("010.0.0.0/8", "10.00.0.0/16", "192.168.01.0/24", "172.16.0.00/30"):
        with pytest.raises(ValueError):
            parse_cidr(bad)
    assert parse_cidr("0.0.0.0/0") == (0, 0)


def test_rule06_parse_cidr_returns_network_int_and_prefix():
    """Rule 6: it returns (network address as a 32-bit int, n)"""
    assert parse_cidr("172.16.4.0/22") == (0xAC100400, 22)
    assert parse_cidr("10.200.0.0/13") == ((10 << 24) | (200 << 16), 13)
    assert parse_cidr("203.0.113.77/32") == (0xCB00714D, 32)
    assert parse_cidr("0.0.0.0/0") == (0, 0)


def test_rule09_trailing_newline_in_octet_or_prefix_is_malformed():
    """Rule 9: matched as a whole, so a trailing newline is malformed"""
    for bad in ("172.16.0.0/12\n", "172.16.0.0\n/12", "172\n.16.0.0/12", "192.0.0.0/2\n"):
        with pytest.raises(ValueError):
            parse_cidr(bad)


def test_rule11_value_that_is_not_a_str_raises_type_error():
    """Rule 11: a value that is not a str raises TypeError"""
    for bad in (["10.0.0.0/8"], ("10.0.0.0", 8), {"10.0.0.0/8"}, 167772160, b"10.0.0.0/8"):
        with pytest.raises(TypeError):
            parse_cidr(bad)


def test_rule12_subnet_info_network_entry():
    """Rule 12: subnet_info returns {'network'"""
    assert subnet_info("172.16.4.0/22")["network"] == "172.16.4.0"
    assert subnet_info("10.200.0.0/13")["network"] == "10.200.0.0"
    assert subnet_info("198.51.100.64/26")["network"] == "198.51.100.64"


def test_rule14_subnet_info_netmask_entry():
    """Rule 14: 'netmask'"""
    assert subnet_info("172.16.4.0/22")["netmask"] == "255.255.252.0"
    assert subnet_info("10.128.0.0/9")["netmask"] == "255.128.0.0"
    assert subnet_info("198.51.100.64/26")["netmask"] == "255.255.255.192"
    assert subnet_info("198.51.100.65/32")["netmask"] == "255.255.255.255"


def test_rule16_hosts_of_a_block_up_to_slash_30():
    """Rule 16: for n at most 30 the hosts are network + 1 to broadcast - 1"""
    info = subnet_info("172.16.4.0/22")
    assert (info["first_host"], info["last_host"]) == ("172.16.4.1", "172.16.7.254")
    info = subnet_info("10.0.0.0/8")
    assert (info["first_host"], info["last_host"]) == ("10.0.0.1", "10.255.255.254")
    info = subnet_info("198.51.100.64/30")
    assert (info["first_host"], info["last_host"]) == ("198.51.100.65", "198.51.100.66")


def test_rule17_host_count_of_a_block_up_to_slash_30():
    """Rule 17: host_count is 2 ** (32 - n) - 2"""
    assert subnet_info("172.16.4.0/22")["host_count"] == 1022
    assert subnet_info("10.0.0.0/8")["host_count"] == 16777214
    assert subnet_info("198.51.100.64/29")["host_count"] == 6


def test_rule18_hosts_of_a_slash_31():
    """Rule 18: for n equal to 31 first_host is the network, last_host is the broadcast"""
    info = subnet_info("198.51.100.10/31")
    assert (info["first_host"], info["last_host"]) == ("198.51.100.10", "198.51.100.11")
    info = subnet_info("172.16.255.254/31")
    assert (info["first_host"], info["last_host"]) == ("172.16.255.254", "172.16.255.255")


def test_rule19_host_count_of_a_slash_31():
    """Rule 19: for n equal to 31 [...] and host_count is 2"""
    assert subnet_info("198.51.100.10/31")["host_count"] == 2
    assert subnet_info("172.16.255.254/31")["host_count"] == 2


def test_rule20_addresses_of_a_slash_32_are_all_equal():
    """Rule 20: for n equal to 32 the network, broadcast, first_host, and last_host addresses are all equal"""
    for address in ("198.51.100.65", "172.16.0.0", "9.255.255.255"):
        info = subnet_info(address + "/32")
        assert info["network"] == info["broadcast"] == info["first_host"] == info["last_host"] == address


def test_rule21_host_count_of_a_slash_32():
    """Rule 21: for n equal to 32 [...] and host_count is 1"""
    assert subnet_info("198.51.100.65/32")["host_count"] == 1
    assert subnet_info("172.16.0.0/32")["host_count"] == 1


def test_rule28_new_prefix_that_is_not_an_int_raises_type_error():
    """Rule 28: new_prefix that is not an int [...] raises TypeError"""
    for bad in (26.0, "27", 25.5, None):
        with pytest.raises(TypeError):
            split("172.16.4.0/22", bad)


def test_rule29_new_prefix_that_is_a_bool_raises_type_error():
    """Rule 29: or is a bool raises TypeError"""
    with pytest.raises(TypeError):
        split("0.0.0.0/0", True)
    with pytest.raises(TypeError):
        split("0.0.0.0/0", False)
    with pytest.raises(TypeError):
        split("128.0.0.0/1", True)


def test_rule31_new_prefix_equal_to_the_prefix_gives_the_single_block():
    """Rule 31: when it equals the prefix the list holds the single block"""
    assert split("172.16.0.0/12", 12) == ["172.16.0.0/12"]
    assert split("198.51.100.64/26", 26) == ["198.51.100.64/26"]
    assert split("0.0.0.0/0", 0) == ["0.0.0.0/0"]


def test_rule32_summarize_refuses_a_block_that_does_not_parse():
    """Rule 32: summarize parses every block"""
    host_bit_set = ["192.168.0.0/24", "192.168.1.5/24"]
    no_slash = ["172.16.0.0", "10.0.0.0/8"]
    prefix_out_of_range = ["172.16.0.0/12", "10.0.0.0/8", "172.16.0.0/33"]
    for cidrs in (host_bit_set, no_slash, prefix_out_of_range):
        with pytest.raises(ValueError):
            summarize(cidrs)
    with pytest.raises(TypeError):
        summarize(["10.0.0.0/8", None])


def test_rule35_neighbours_with_different_parents_are_not_merged():
    """Rule 35: (blocks that differ only in the lowest network bit of that prefix)"""
    assert summarize(["10.0.5.0/24", "10.0.6.0/24"]) == ["10.0.5.0/24", "10.0.6.0/24"]
    assert summarize(["198.51.100.64/26", "198.51.100.128/26"]) == ["198.51.100.64/26", "198.51.100.128/26"]
    assert summarize(["127.0.0.0/8", "128.0.0.0/8"]) == ["127.0.0.0/8", "128.0.0.0/8"]


def test_rule36_merging_goes_on_until_nothing_merges():
    """Rule 36: repeatedly [...] until no merge is possible"""
    eighths = [f"198.51.100.{start}/27" for start in (96, 0, 224, 64, 160, 32, 192, 128)]
    assert summarize(eighths) == ["198.51.100.0/24"]
    assert summarize(["10.1.0.0/23", "10.1.2.0/24", "10.1.3.0/24"]) == ["10.1.0.0/22"]
    assert summarize(["172.16.0.0/16", "172.17.0.0/17", "172.17.128.0/18", "172.17.192.0/18"]) == ["172.16.0.0/15"]
