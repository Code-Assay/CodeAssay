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


def test_non_adjacent_inserts_do_not_merge():
    b = TextBuffer()
    b.insert(0, "ab")
    b.insert(0, "x")
    assert b.text == "xab"
    assert b.undo() is True
    assert b.text == "ab"
    assert b.undo() is True
    assert b.text == ""


def test_undo_and_redo_on_empty_stacks_return_false():
    b = TextBuffer()
    assert b.undo() is False
    assert b.redo() is False
    assert b.text == ""


def test_position_out_of_range_raises_index_error():
    b = TextBuffer()
    with pytest.raises(IndexError):
        b.insert(1, "a")
    with pytest.raises(IndexError):
        b.insert(-1, "a")
    b.insert(0, "abc")
    with pytest.raises(IndexError):
        b.insert(4, "d")
    with pytest.raises(IndexError):
        b.delete(4, 0)
    assert b.text == "abc"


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


def test_delete_past_end_raises_index_error():
    b = TextBuffer()
    b.insert(0, "abc")
    with pytest.raises(IndexError):
        b.delete(0, 4)
    with pytest.raises(IndexError):
        b.delete(3, 1)
    with pytest.raises(IndexError):
        b.delete(2, 2)
    assert b.text == "abc"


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


def test_type_errors_for_text_and_positions():
    b = TextBuffer()
    with pytest.raises(TypeError):
        b.insert(0, 5)
    with pytest.raises(TypeError):
        b.insert("0", "a")
    with pytest.raises(TypeError):
        b.insert(True, "a")
    with pytest.raises(TypeError):
        b.delete(0, False)
    with pytest.raises(TypeError):
        b.delete(0.0, 0)
    assert b.text == ""


def test_negative_length_raises_value_error():
    b = TextBuffer()
    b.insert(0, "abc")
    with pytest.raises(ValueError):
        b.delete(1, -1)
    assert b.text == "abc"


def test_merge_boundary_one_before_end_does_not_merge():
    b = TextBuffer()
    b.insert(0, "ab")
    b.insert(2, "c")
    b.insert(3, "d")
    assert b.text == "abcd"
    assert b.undo() is True
    assert b.text == ""
    b.insert(0, "ab")
    b.insert(1, "c")
    assert b.text == "acb"
    assert b.undo() is True
    assert b.text == "ab"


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


def test_delete_to_exact_end_and_empty_edits_record_nothing():
    b = TextBuffer()
    b.insert(0, "abc")
    b.delete(1, 2)
    assert b.text == "a"
    b.insert(1, "")
    b.delete(0, 0)
    assert b.text == "a"
    assert b.undo() is True
    assert b.text == "abc"
    b.insert(0, "")
    assert b.redo() is True
    assert b.text == "a"
