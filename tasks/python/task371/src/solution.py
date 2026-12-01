PERMISSIONS = {"read": 1, "write": 2, "delete": 4, "admin": 8}
_ALL = sum(PERMISSIONS.values())


def _bit(name: str) -> int:
    if name not in PERMISSIONS:
        raise ValueError(f"unknown permission: {name!r}")
    return PERMISSIONS[name]


def _check_mask(mask: int) -> int:
    if isinstance(mask, bool) or not isinstance(mask, int) or mask < 0 or mask & ~_ALL:
        raise ValueError(f"invalid mask: {mask!r}")
    return mask


def encode(names: list) -> int:
    mask = 0
    for name in names:
        mask |= _bit(name)
    return mask


def decode(mask: int) -> list:
    mask = _check_mask(mask)
    return [name for name, bit in sorted(PERMISSIONS.items(), key=lambda kv: kv[1]) if mask & bit]


def has(mask: int, name: str) -> bool:
    return bool(_check_mask(mask) & _bit(name))


def grant(mask: int, name: str) -> int:
    return _check_mask(mask) | _bit(name)


def revoke(mask: int, name: str) -> int:
    return _check_mask(mask) & ~_bit(name)


def implies(mask: int) -> int:
    mask = _check_mask(mask)
    return _ALL if mask & PERMISSIONS["admin"] else mask


def parse(text: str) -> int:
    if not isinstance(text, str):
        raise TypeError("text must be a str")
    lowered = text.strip().lower()
    if lowered == "none":
        return 0
    if lowered == "all":
        return _ALL
    names = [item.strip() for item in lowered.split(",")]
    if any(not name for name in names):
        raise ValueError("empty permission name")
    return encode(names)
