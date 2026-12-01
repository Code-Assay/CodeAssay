import pytest

from src.solution import TextBuffer


def test_worked_example():
    b = TextBuffer()
    b.insert(0, "ab")
    b.insert(2, "c")
    assert b.text == "abc"
    assert b.undo() is True
    assert b.text == ""
    assert b.redo() is True
    assert b.text == "abc"


def test_undo_and_redo_on_empty_stacks_return_false():
    b = TextBuffer()
    assert b.undo() is False
    assert b.redo() is False
    assert b.text == ""


def test_deletes_never_merge():
    b = TextBuffer()
    b.insert(0, "abc")
    b.delete(0, 1)
    b.delete(0, 1)
    assert b.text == "c"
    assert b.undo() is True
    assert b.text == "bc"
    assert b.undo() is True
    assert b.text == "abc"
    b.insert(3, "d")
    assert b.text == "abcd"
    assert b.undo() is True
    assert b.text == ""


def test_new_edit_after_undo_clears_redo():
    b = TextBuffer()
    b.insert(0, "a")
    b.delete(0, 1)
    assert b.undo() is True
    assert b.text == "a"
    b.insert(1, "z")
    assert b.text == "az"
    assert b.redo() is False
    assert b.text == "az"


def test_negative_length_raises_value_error():
    b = TextBuffer()
    b.insert(0, "abc")
    with pytest.raises(ValueError):
        b.delete(1, -1)
    assert b.text == "abc"


def test_undo_redo_chain_is_consistent():
    b = TextBuffer()
    b.insert(0, "hello")
    b.delete(0, 1)
    b.insert(0, "J")
    assert b.text == "Jello"
    assert b.undo() and b.undo() and b.undo()
    assert b.text == ""
    assert b.undo() is False
    assert b.redo() and b.redo()
    assert b.text == "ello"
    assert b.redo() is True
    assert b.text == "Jello"
    assert b.redo() is False
