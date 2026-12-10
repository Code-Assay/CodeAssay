from src.solution import caesar


def test_rule02_shift_is_taken_mod_26():
    """Rule 2: (mod 26)"""
    assert caesar("yak", 5) == "dfp"
    assert caesar("XYZ", 4) == "BCD"
    assert caesar("abc", 53) == "bcd"
    assert caesar("abc", -27) == "zab"
