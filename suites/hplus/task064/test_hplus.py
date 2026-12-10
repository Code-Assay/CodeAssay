import pytest
from src.solution import sign


def test_rule05_empty_message_raises_value_error():
    """Rule 5: Raises ValueError if [...] message is empty"""
    with pytest.raises(ValueError):
        sign(b"another key", b"")
    with pytest.raises(ValueError):
        sign(b"\x00\x01", b"")


def test_rule06_worked_example():
    '''Rule 6: Example: sign(b"secret", b"data") -> "1b2c16b75bd2a870c114153ccda5bcfca63314bc722fa160d690de133ccbb9db"'''
    assert sign(b"secret", b"data") == "1b2c16b75bd2a870c114153ccda5bcfca63314bc722fa160d690de133ccbb9db"
