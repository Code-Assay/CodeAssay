import pytest

from src.solution import TextBuffer


def test_rule03_insert_returns_none():
    """Rule 3: insert(self, pos: int, text: str) -> None"""
    b = TextBuffer()
    assert b.insert(0, "xy") is None
    assert b.insert(2, "z") is None


def test_rule05_delete_returns_none():
    """Rule 5: delete(self, pos: int, length: int) -> None"""
    b = TextBuffer()
    b.insert(0, "abc")
    assert b.delete(1, 1) is None


def test_rule07_non_int_pos_or_length_raises_type_error():
    """Rule 7: pos and length must be int [...] (TypeError)"""
    b = TextBuffer()
    b.insert(0, "abc")
    with pytest.raises(TypeError):
        b.insert(1.0, "x")
    with pytest.raises(TypeError):
        b.delete("1", 1)
    with pytest.raises(TypeError):
        b.delete(0, 0.0)
    with pytest.raises(TypeError):
        b.delete(0, None)


def test_rule08_bool_pos_or_length_raises_type_error():
    """Rule 8: and not bool (TypeError)"""
    b = TextBuffer()
    b.insert(0, "abc")
    with pytest.raises(TypeError):
        b.insert(True, "x")
    with pytest.raises(TypeError):
        b.delete(False, 1)
    with pytest.raises(TypeError):
        b.delete(1, True)


def test_rule09_text_that_is_not_str_raises_type_error():
    """Rule 9: text must be str (TypeError)"""
    b = TextBuffer()
    with pytest.raises(TypeError):
        b.insert(0, b"ab")
    with pytest.raises(TypeError):
        b.insert(0, None)
    with pytest.raises(TypeError):
        b.insert(0, ["a"])


def test_rule10_pos_outside_the_text_raises_index_error():
    """Rule 10: pos must satisfy 0 <= pos <= len(self.text), else IndexError"""
    b = TextBuffer()
    b.insert(0, "hello")
    with pytest.raises(IndexError):
        b.insert(6, "x")
    with pytest.raises(IndexError):
        b.insert(-2, "x")
    with pytest.raises(IndexError):
        b.delete(-1, 1)


def test_rule12_delete_that_ends_past_the_text_raises_index_error():
    """Rule 12: pos + length must be <= len(self.text), else IndexError"""
    b = TextBuffer()
    b.insert(0, "hello")
    with pytest.raises(IndexError):
        b.delete(3, 3)
    with pytest.raises(IndexError):
        b.delete(0, 6)
    with pytest.raises(IndexError):
        b.delete(5, 1)


def test_rule13_empty_insert_records_no_command():
    """Rule 13: Inserting an empty string [...] changes nothing and records no command"""
    b = TextBuffer()
    b.insert(0, "")
    assert b.text == ""
    assert b.undo() is False
    b.insert(0, "abc")
    b.delete(0, 1)
    b.insert(2, "")
    assert b.text == "bc"
    assert b.undo() is True
    assert b.text == "abc"


def test_rule14_delete_of_length_zero_records_no_command():
    """Rule 14: or deleting with length 0 changes nothing and records no command"""
    b = TextBuffer()
    b.delete(0, 0)
    assert b.undo() is False
    b.insert(0, "abc")
    b.delete(3, 0)
    b.delete(1, 0)
    assert b.text == "abc"
    assert b.undo() is True
    assert b.text == ""
    assert b.undo() is False


def test_rule17_insert_after_delete_is_a_command_of_its_own():
    """Rule 17: when the command on top of the undo stack is an insert command [...] an insert never merges into a delete"""
    b = TextBuffer()
    b.insert(0, "abc")
    b.delete(0, 1)
    b.insert(1, "X")
    assert b.text == "bXc"
    assert b.undo() is True
    assert b.text == "bc"
    assert b.undo() is True
    assert b.text == "abc"
    c = TextBuffer()
    c.insert(0, "abcdef")
    c.delete(2, 2)
    c.insert(2, "xy")
    assert c.text == "abxyef"
    assert c.undo() is True
    assert c.text == "abef"


def test_rule18_insert_at_another_pos_does_not_merge():
    """Rule 18: the new insert has pos equal to that command's position plus the length of its text"""
    b = TextBuffer()
    b.insert(0, "hello")
    b.insert(2, "XY")
    assert b.text == "heXYllo"
    assert b.undo() is True
    assert b.text == "hello"
    assert b.undo() is True
    assert b.text == ""
    c = TextBuffer()
    c.insert(0, "wxyz")
    c.insert(0, "ab")
    c.insert(4, "Q")
    assert c.text == "abwxQyz"
    assert c.undo() is True
    assert c.text == "abwxyz"
    assert c.undo() is True
    assert c.text == "wxyz"
