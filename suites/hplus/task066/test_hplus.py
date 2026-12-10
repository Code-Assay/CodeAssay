import pytest
from src.solution import xor_cipher


def test_rule03_empty_key_raises_value_error():
    """Rule 3: Raises ValueError if key is empty"""
    with pytest.raises(ValueError):
        xor_cipher(b"\x01\x02\x03", b"")
    with pytest.raises(ValueError):
        xor_cipher(b"", b"")


def test_rule04_worked_example():
    r'''Rule 4: Example: xor_cipher(b"hello", b"ab") -> b"\x09\x07\x0d\x0e\x0e"'''
    assert xor_cipher(b"hello", b"ab") == b"\x09\x07\x0d\x0e\x0e"
