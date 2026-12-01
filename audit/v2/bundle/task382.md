# task382: IPv4 Subnet Calculator

## Description

Implement parse_cidr(text: str) -> tuple[int, int], subnet_info(text: str) -> dict, contains(cidr: str, address: str) -> bool, split(cidr: str, new_prefix: int) -> list[str], and summarize(cidrs: list[str]) -> list[str] without using the ipaddress module. parse_cidr accepts 'a.b.c.d/n' where each octet is a decimal number 0 to 255 written without leading zeros (a single '0' is allowed) and n is a decimal number 0 to 32 written without leading zeros; it returns (network address as a 32-bit int, n). It raises ValueError when the '/' is missing, when an octet or n is malformed or out of range (each must be digits only, matched as a whole, so a trailing newline is malformed), or when any host bit is set (the address is not the first address of the block); a value that is not a str raises TypeError. subnet_info returns {'network', 'broadcast', 'netmask', 'first_host', 'last_host'} as dotted strings and 'host_count' as an int: for n at most 30 the hosts are network + 1 to broadcast - 1 and host_count is 2 ** (32 - n) - 2; for n equal to 31 first_host is the network, last_host is the broadcast, and host_count is 2; for n equal to 32 the network, broadcast, first_host, and last_host addresses are all equal, netmask is 255.255.255.255, and host_count is 1. contains returns whether the dotted address (without a prefix; ValueError when malformed) lies between the network and broadcast addresses of cidr inclusive. split returns the blocks of prefix length new_prefix that make up cidr, as 'a.b.c.d/new_prefix' strings in ascending order; new_prefix that is not an int or is a bool raises TypeError, and new_prefix below the prefix of cidr or above 32 raises ValueError; when it equals the prefix the list holds the single block. summarize parses every block, collapses exact duplicates, and repeatedly replaces two sibling blocks of the same prefix length (blocks that differ only in the lowest network bit of that prefix) with their parent block until no merge is possible, returning the blocks as strings sorted by network address and then prefix length; a block that lies inside another block is kept as is. Example: subnet_info('192.168.1.0/24')['broadcast'] == '192.168.1.255', split('10.0.0.0/30', 31) == ['10.0.0.0/31', '10.0.0.2/31'], and summarize(['10.0.0.0/25', '10.0.0.128/25']) == ['10.0.0.0/24'].

## Reference solution (src/solution.py)

```python
import re

_NUMBER = re.compile(r"0|[1-9][0-9]*")


def _parse_address(text: str) -> int:
    parts = text.split(".")
    if len(parts) != 4:
        raise ValueError(f"invalid IPv4 address: {text!r}")
    value = 0
    for part in parts:
        if not _NUMBER.fullmatch(part) or int(part) > 255:
            raise ValueError(f"invalid octet: {part!r}")
        value = (value << 8) | int(part)
    return value


def _dotted(value: int) -> str:
    return ".".join(str((value >> shift) & 0xFF) for shift in (24, 16, 8, 0))


def _mask(prefix: int) -> int:
    return (0xFFFFFFFF << (32 - prefix)) & 0xFFFFFFFF


def parse_cidr(text: str) -> tuple[int, int]:
    if not isinstance(text, str):
        raise TypeError("cidr must be a str")
    if "/" not in text:
        raise ValueError("missing prefix length")
    address, _, prefix_text = text.partition("/")
    if not _NUMBER.fullmatch(prefix_text) or int(prefix_text) > 32:
        raise ValueError(f"invalid prefix length: {prefix_text!r}")
    prefix = int(prefix_text)
    network = _parse_address(address)
    if network & ~_mask(prefix) & 0xFFFFFFFF:
        raise ValueError("host bits are set")
    return network, prefix


def subnet_info(text: str) -> dict:
    network, prefix = parse_cidr(text)
    broadcast = network | (~_mask(prefix) & 0xFFFFFFFF)
    if prefix >= 31:
        first, last, count = network, broadcast, 2 if prefix == 31 else 1
    else:
        first, last, count = network + 1, broadcast - 1, 2 ** (32 - prefix) - 2
    return {
        "network": _dotted(network),
        "broadcast": _dotted(broadcast),
        "netmask": _dotted(_mask(prefix)),
        "first_host": _dotted(first),
        "last_host": _dotted(last),
        "host_count": count,
    }


def contains(cidr: str, address: str) -> bool:
    network, prefix = parse_cidr(cidr)
    return (_parse_address(address) & _mask(prefix)) == network


def split(cidr: str, new_prefix: int) -> list[str]:
    if isinstance(new_prefix, bool) or not isinstance(new_prefix, int):
        raise TypeError("new_prefix must be an int")
    network, prefix = parse_cidr(cidr)
    if new_prefix < prefix or new_prefix > 32:
        raise ValueError("new_prefix must be between the prefix and 32")
    size = 1 << (32 - new_prefix)
    return [f"{_dotted(network + i * size)}/{new_prefix}" for i in range(1 << (new_prefix - prefix))]


def summarize(cidrs: list[str]) -> list[str]:
    blocks = {parse_cidr(c) for c in cidrs}
    merged = True
    while merged:
        merged = False
        for network, prefix in sorted(blocks):
            sibling = (network ^ (1 << (32 - prefix)), prefix) if prefix > 0 else None
            if sibling in blocks:
                blocks -= {(network, prefix), sibling}
                blocks.add((min(network, sibling[0]), prefix - 1))
                merged = True
                break
    return [f"{_dotted(n)}/{p}" for n, p in sorted(blocks)]
```

## Full test suite (tests/test_solution.py)

```python
import pytest

from src.solution import contains, parse_cidr, split, subnet_info, summarize


def test_example_from_description():
    assert subnet_info("192.168.1.0/24")["broadcast"] == "192.168.1.255"
    assert split("10.0.0.0/30", 31) == ["10.0.0.0/31", "10.0.0.2/31"]
    assert summarize(["10.0.0.0/25", "10.0.0.128/25"]) == ["10.0.0.0/24"]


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


def test_host_bits_and_malformed_octets_raise_value_error():
    for bad in ("10.0.0.1/24", "10.0.0.256/24", "10.0.0.01/24", "10.0.0/24", "10.0.0.0.0/24", "10.0.0.0/33", "10.0.0.0/08", "-1.0.0.0/8"):
        with pytest.raises(ValueError):
            parse_cidr(bad)


def test_slash_31_and_slash_32_host_rules():
    info31 = subnet_info("10.0.0.2/31")
    assert (info31["first_host"], info31["last_host"], info31["host_count"]) == ("10.0.0.2", "10.0.0.3", 2)
    info32 = subnet_info("10.0.0.7/32")
    assert info32["network"] == info32["broadcast"] == info32["first_host"] == info32["last_host"] == "10.0.0.7"
    assert info32["host_count"] == 1
    assert subnet_info("10.0.0.0/30")["host_count"] == 2


def test_missing_slash_and_wrong_type_raise():
    with pytest.raises(ValueError):
        parse_cidr("10.0.0.0")
    with pytest.raises(ValueError):
        parse_cidr("")
    with pytest.raises(TypeError):
        parse_cidr(None)
    with pytest.raises(ValueError):
        parse_cidr("10.0.0.0/")


def test_slash_zero_covers_everything():
    info = subnet_info("0.0.0.0/0")
    assert info["netmask"] == "0.0.0.0"
    assert info["broadcast"] == "255.255.255.255"
    assert info["host_count"] == 2 ** 32 - 2
    assert info["first_host"] == "0.0.0.1"
    assert contains("0.0.0.0/0", "203.0.113.9") is True
    assert parse_cidr("255.255.255.255/32") == (0xFFFFFFFF, 32)


def test_contains_at_the_block_boundaries():
    assert contains("10.0.0.0/24", "10.0.0.0") is True
    assert contains("10.0.0.0/24", "10.0.0.255") is True
    assert contains("10.0.0.0/24", "10.0.1.0") is False
    assert contains("10.0.0.0/24", "9.255.255.255") is False
    assert contains("10.0.0.8/29", "10.0.0.15") is True
    assert contains("10.0.0.8/29", "10.0.0.16") is False


def test_split_prefix_validation():
    with pytest.raises(ValueError):
        split("10.0.0.0/24", 23)
    with pytest.raises(ValueError):
        split("10.0.0.0/24", 33)
    with pytest.raises(TypeError):
        split("10.0.0.0/24", True)
    with pytest.raises(TypeError):
        split("10.0.0.0/24", "26")


def test_split_into_four_ascending_blocks():
    assert split("10.0.0.0/24", 26) == ["10.0.0.0/26", "10.0.0.64/26", "10.0.0.128/26", "10.0.0.192/26"]
    assert split("10.0.0.0/23", 24) == ["10.0.0.0/24", "10.0.1.0/24"]
    assert len(split("10.0.0.0/16", 24)) == 256


def test_split_to_same_prefix_and_slash_32():
    assert split("10.0.0.0/24", 24) == ["10.0.0.0/24"]
    assert split("10.0.0.5/32", 32) == ["10.0.0.5/32"]
    assert split("10.0.0.0/31", 32) == ["10.0.0.0/32", "10.0.0.1/32"]


def test_contains_with_malformed_address_raises_value_error():
    with pytest.raises(ValueError):
        contains("10.0.0.0/24", "10.0.0.1/32")
    with pytest.raises(ValueError):
        contains("10.0.0.0/24", "10.0.0")
    with pytest.raises(ValueError):
        contains("10.0.0.0/24", "10.0.0.256")


def test_summarize_merges_repeatedly_but_only_siblings():
    quarters = ["10.0.0.192/26", "10.0.0.0/26", "10.0.0.128/26", "10.0.0.64/26"]
    assert summarize(quarters) == ["10.0.0.0/24"]
    assert summarize(["10.0.0.128/25", "10.0.1.0/25"]) == ["10.0.0.128/25", "10.0.1.0/25"]
    assert summarize(["10.0.1.0/24", "10.0.2.0/24"]) == ["10.0.1.0/24", "10.0.2.0/24"]
    assert summarize(["10.0.2.0/24", "10.0.3.0/24"]) == ["10.0.2.0/23"]


def test_summarize_sorts_collapses_duplicates_and_keeps_contained_blocks():
    assert summarize(["10.0.1.0/24", "10.0.0.0/24", "10.0.1.0/24"]) == ["10.0.0.0/23"]
    assert summarize(["192.168.0.0/16", "10.0.0.0/8", "10.0.0.0/8"]) == ["10.0.0.0/8", "192.168.0.0/16"]
    assert summarize(["10.0.0.0/25", "10.0.0.0/24"]) == ["10.0.0.0/24", "10.0.0.0/25"]
    assert summarize([]) == []
    assert summarize(["0.0.0.0/1", "128.0.0.0/1"]) == ["0.0.0.0/0"]


def test_summarize_with_invalid_entry_raises():
    with pytest.raises(ValueError):
        summarize(["10.0.0.0/24", "10.0.0.1/24"])
    with pytest.raises(TypeError):
        summarize(["10.0.0.0/24", 5])


def test_prefix_length_33_is_rejected_everywhere():
    with pytest.raises(ValueError):
        parse_cidr("10.0.0.0/33")
    with pytest.raises(ValueError):
        split("10.0.0.0/24", 33)
    assert split("10.0.0.0/31", 32) == ["10.0.0.0/32", "10.0.0.1/32"]


def test_trailing_newline_in_octet_or_prefix_is_malformed():
    for bad in ("10.0.0.0/24\n", "10.0.0.0\n/24", "10.0.0\n.0/24"):
        with pytest.raises(ValueError):
            parse_cidr(bad)
    assert subnet_info("10.0.0.1/32")["netmask"] == "255.255.255.255"
```
