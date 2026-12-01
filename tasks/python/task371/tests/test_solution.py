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
