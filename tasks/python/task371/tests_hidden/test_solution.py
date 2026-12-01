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


def test_unknown_names_raise_value_error():
    with pytest.raises(ValueError):
        encode(["execute"])
    with pytest.raises(ValueError):
        has(1, "Read")
    with pytest.raises(ValueError):
        grant(0, "")


def test_repeated_names_and_grant_revoke_idempotence():
    assert encode(["read", "read", "admin"]) == 9
    assert grant(1, "read") == 1
    assert revoke(2, "read") == 2


def test_has_and_decode_order():
    assert has(6, "write") is True and has(6, "read") is False
    assert decode(15) == ["read", "write", "delete", "admin"]
    assert decode(10) == ["write", "admin"]


def test_implies_adds_everything_only_with_admin():
    assert implies(9) == 15
    assert implies(7) == 7
    assert implies(0) == 0


def test_grant_and_revoke_do_not_touch_other_bits():
    assert grant(5, "write") == 7
    assert revoke(15, "admin") == 7
    assert revoke(0, "delete") == 0
