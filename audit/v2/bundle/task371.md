# task371: Permission Bitmask

## Description

Implement the module constant PERMISSIONS = {'read': 1, 'write': 2, 'delete': 4, 'admin': 8} and the functions encode(names: list[str]) -> int, decode(mask: int) -> list[str], has(mask: int, name: str) -> bool, grant(mask: int, name: str) -> int, revoke(mask: int, name: str) -> int, implies(mask: int) -> int, and parse(text: str) -> int. encode ORs the bits of the names (a name outside PERMISSIONS raises ValueError; repeated names are fine; an empty list gives 0). Every function that takes a mask requires an int that is not a bool, is not negative, and has no bit outside the defined ones (ValueError otherwise); decode returns the names whose bit is set in ascending bit order. has, grant, and revoke validate the name like encode. implies returns the mask with every permission added when the admin bit is set and the mask unchanged otherwise. parse accepts 'none' (0), 'all' (every bit), or a comma-separated list of names with optional surrounding spaces, case-insensitive, with an empty item or an unknown name raising ValueError. Example: encode(['read', 'write']) == 3, decode(3) == ['read', 'write'], implies(8) == 15, implies(3) == 3, parse('read, delete') == 5, parse('ALL') == 15, revoke(7, 'write') == 5.

## Reference solution (src/solution.py)

```python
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
```

## Full test suite (tests/test_solution.py)

```python
import pytest

from src.solution import PERMISSIONS, decode, encode, grant, has, implies, parse, revoke


def test_worked_examples():
    assert encode(["read", "write"]) == 3
    assert decode(3) == ["read", "write"]
    assert implies(8) == 15
    assert implies(3) == 3
    assert parse("read, delete") == 5
    assert parse("ALL") == 15
    assert revoke(7, "write") == 5


def test_constant_and_round_trip_of_every_mask():
    assert PERMISSIONS == {"read": 1, "write": 2, "delete": 4, "admin": 8}
    for mask in range(16):
        assert encode(decode(mask)) == mask


def test_unknown_names_raise_value_error():
    with pytest.raises(ValueError):
        encode(["execute"])
    with pytest.raises(ValueError):
        has(1, "Read")
    with pytest.raises(ValueError):
        grant(0, "")


def test_empty_encode_and_decode_zero():
    assert encode([]) == 0
    assert decode(0) == []
    assert parse("none") == 0 and parse(" NONE ") == 0


def test_repeated_names_and_grant_revoke_idempotence():
    assert encode(["read", "read", "admin"]) == 9
    assert grant(1, "read") == 1
    assert revoke(2, "read") == 2


def test_invalid_masks_raise_value_error():
    for bad in (-1, 16, 32, True, 1.0, "3"):
        with pytest.raises(ValueError):
            decode(bad)
        with pytest.raises(ValueError):
            implies(bad)


def test_has_and_decode_order():
    assert has(6, "write") is True and has(6, "read") is False
    assert decode(15) == ["read", "write", "delete", "admin"]
    assert decode(10) == ["write", "admin"]


def test_parse_errors():
    for bad in ("read,,write", "read, ", "", "execute", "all,read"):
        with pytest.raises(ValueError):
            parse(bad)
    with pytest.raises(TypeError):
        parse(None)


def test_implies_adds_everything_only_with_admin():
    assert implies(9) == 15
    assert implies(7) == 7
    assert implies(0) == 0


def test_parse_is_case_insensitive_and_trims():
    assert parse("  Read ,WRITE") == 3
    assert parse("Admin") == 8


def test_grant_and_revoke_do_not_touch_other_bits():
    assert grant(5, "write") == 7
    assert revoke(15, "admin") == 7
    assert revoke(0, "delete") == 0


def test_every_mask_taking_function_rejects_invalid_masks_and_revoke_rejects_unknown_names():
    for bad in (-1, 16, True, 1.0, "3"):
        with pytest.raises(ValueError):
            has(bad, "read")
        with pytest.raises(ValueError):
            grant(bad, "read")
        with pytest.raises(ValueError):
            revoke(bad, "read")
    with pytest.raises(ValueError):
        revoke(7, "owner")
```
