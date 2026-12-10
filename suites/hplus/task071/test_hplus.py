from src.solution import classify_ip


def test_rule06_address_with_prefix_length_is_not_valid():
    """Rule 6: no CIDR"""
    for text in ("10.0.0.0/8", "8.8.8.8/32", "2001:db8::/32"):
        assert classify_ip(text)["valid"] is False


def test_rule07_address_with_port_is_not_valid():
    """Rule 7: no port"""
    for text in ("8.8.8.8:53", "192.168.1.1:8080", "[::1]:443"):
        assert classify_ip(text)["valid"] is False


def test_rule08_invalid_input_gives_the_stated_dict():
    '''Rule 8: Invalid input -> {"valid": False, "version": None, "private": False, "loopback": False}'''
    for text in ("256.1.1.1", "not an ip", "1.2.3.4.5"):
        assert classify_ip(text) == {"valid": False, "version": None, "private": False, "loopback": False}


def test_rule09_special_purpose_ranges_that_are_not_named_are_private():
    """Rule 9: private: True if the address is in a reserved / not-globally-routable range as defined by the IANA special-purpose address registries (this matches Python's ipaddress.is_private)"""
    # TEST-NET-2, TEST-NET-3 and the reserved block 240.0.0.0/4
    for text in ("198.51.100.7", "203.0.113.9", "240.0.0.1"):
        assert classify_ip(text)["private"] is True


def test_rule10_addresses_of_10_0_0_0_8_are_private():
    """Rule 10: For IPv4 this includes 10.0.0.0/8"""
    for text in ("10.0.0.0", "10.1.2.3", "10.255.255.255"):
        assert classify_ip(text)["private"] is True


def test_rule12_addresses_of_192_168_0_0_16_are_private():
    """Rule 12: For IPv4 this includes [...] 192.168.0.0/16"""
    for text in ("192.168.0.0", "192.168.200.7", "192.168.255.255"):
        assert classify_ip(text)["private"] is True


def test_rule13_loopback_addresses_are_private():
    """Rule 13: For IPv4 this includes [...] 127.0.0.0/8 (loopback)"""
    for text in ("127.0.0.1", "127.42.0.9"):
        assert classify_ip(text)["private"] is True


def test_rule14_link_local_addresses_are_private():
    """Rule 14: For IPv4 this includes [...] 169.254.0.0/16 (link-local)"""
    for text in ("169.254.0.1", "169.254.169.254"):
        assert classify_ip(text)["private"] is True


def test_rule17_cgnat_addresses_are_not_private():
    """Rule 17: Note 100.64.0.0/10 (CGNAT) is NOT counted as private"""
    for text in ("100.64.0.0", "100.100.50.1", "100.127.255.255"):
        assert classify_ip(text)["private"] is False


def test_rule18_ipv6_loopback_is_private():
    """Rule 18: For IPv6 it includes ::1"""
    assert classify_ip("::1")["private"] is True


def test_rule19_unique_local_addresses_are_private():
    """Rule 19: For IPv6 it includes [...] fc00::/7"""
    for text in ("fc00::1", "fd12:3456:789a::1", "fdff:ffff:ffff:ffff:ffff:ffff:ffff:ffff"):
        assert classify_ip(text)["private"] is True


def test_rule24_worked_example():
    '''Rule 24: Example: classify_ip("192.168.1.1") -> {"valid": True, "version": 4, "private": True, "loopback": False}'''
    assert classify_ip("192.168.1.1") == {"valid": True, "version": 4, "private": True, "loopback": False}
