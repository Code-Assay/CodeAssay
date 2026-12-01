import pytest

from src.solution import PERMISSIONS, decode, encode, grant, has, implies, parse, revoke


def test_constant_and_round_trip_of_every_mask():
    assert PERMISSIONS == {"read": 1, "write": 2, "delete": 4, "admin": 8}
    for mask in range(16):
        assert encode(decode(mask)) == mask


def test_empty_encode_and_decode_zero():
    assert encode([]) == 0
    assert decode(0) == []
    assert parse("none") == 0 and parse(" NONE ") == 0


def test_invalid_masks_raise_value_error():
    for bad in (-1, 16, 32, True, 1.0, "3"):
        with pytest.raises(ValueError):
            decode(bad)
        with pytest.raises(ValueError):
            implies(bad)


def test_parse_errors():
    for bad in ("read,,write", "read, ", "", "execute", "all,read"):
        with pytest.raises(ValueError):
            parse(bad)
    with pytest.raises(TypeError):
        parse(None)


def test_parse_is_case_insensitive_and_trims():
    assert parse("  Read ,WRITE") == 3
    assert parse("Admin") == 8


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
