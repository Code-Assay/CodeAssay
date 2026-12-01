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
