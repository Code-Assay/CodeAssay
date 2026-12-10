import pytest

from src.solution import PERMISSIONS, decode, encode, grant, has, implies, parse, revoke


def test_rule01_permissions_constant_has_the_stated_value():
    """Rule 1: the module constant PERMISSIONS = {'read': 1, 'write': 2, 'delete': 4, 'admin': 8}"""
    assert PERMISSIONS == {"read": 1, "write": 2, "delete": 4, "admin": 8}


def test_rule09_encode_of_an_empty_list_is_zero():
    """Rule 9: an empty list gives 0"""
    assert encode([]) == 0


def test_rule10_mask_that_is_not_an_int_raises_value_error():
    """Rule 10: Every function that takes a mask requires an int [...] (ValueError otherwise)"""
    for bad in (2.0, "5", None, [1]):
        with pytest.raises(ValueError):
            decode(bad)
        with pytest.raises(ValueError):
            has(bad, "write")
        with pytest.raises(ValueError):
            grant(bad, "delete")
        with pytest.raises(ValueError):
            revoke(bad, "admin")
        with pytest.raises(ValueError):
            implies(bad)


def test_rule11_bool_mask_raises_value_error():
    """Rule 11: that is not a bool"""
    for bad in (False, True):
        with pytest.raises(ValueError):
            decode(bad)
        with pytest.raises(ValueError):
            has(bad, "write")
        with pytest.raises(ValueError):
            grant(bad, "delete")
        with pytest.raises(ValueError):
            revoke(bad, "admin")
        with pytest.raises(ValueError):
            implies(bad)


def test_rule12_negative_mask_raises_value_error():
    """Rule 12: is not negative"""
    for bad in (-2, -8, -17):
        with pytest.raises(ValueError):
            decode(bad)
        with pytest.raises(ValueError):
            has(bad, "write")
        with pytest.raises(ValueError):
            grant(bad, "delete")
        with pytest.raises(ValueError):
            revoke(bad, "admin")
        with pytest.raises(ValueError):
            implies(bad)


def test_rule13_mask_with_an_undefined_bit_raises_value_error():
    """Rule 13: has no bit outside the defined ones"""
    for bad in (17, 48, 256):
        with pytest.raises(ValueError):
            decode(bad)
        with pytest.raises(ValueError):
            has(bad, "write")
        with pytest.raises(ValueError):
            grant(bad, "delete")
        with pytest.raises(ValueError):
            revoke(bad, "admin")
        with pytest.raises(ValueError):
            implies(bad)


def test_rule19_parse_none_is_zero():
    """Rule 19: parse accepts 'none' (0)"""
    assert parse("none") == 0


def test_rule24_parse_empty_item_raises_value_error():
    """Rule 24: with an empty item [...] raising ValueError"""
    for text in ("read,,delete", ",admin", "write, ,read", "delete,"):
        with pytest.raises(ValueError):
            parse(text)


def test_rule25_parse_unknown_name_raises_value_error():
    """Rule 25: or an unknown name raising ValueError"""
    for text in ("execute", "read,owner", "writes", "delete, admins"):
        with pytest.raises(ValueError):
            parse(text)
